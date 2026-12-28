"""Layer narrowly guarded changes onto a verified private build, no in-place writes."""
import sys,json,struct,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent
import rebuild_v10r6 as prev
import repair_snap8 as snap
from rebuild_v10r6 import entry,FIGHTERS
from rebuild_v10r6 import read_file,DataTrack,plan_files,digest,TRACK,META,sha
R6=prev.FINAL_TRACK
SNAP=('3C','3D','3E')
def snap_change(files):
    out={}
    allowed=set(range(0x1c,0xc6))|set(range(0xcc,0x200))|set(range(0x320,0x48e))|set(range(0x3510,0x3514))|set(range(0x352c,0x3530))
    for f in SNAP:
        name=f'PL{f}_DAT.BIN'
        data=files[name]
        fixed=snap.repair_dat(data,f)
        if f=='3C':
            at=struct.unpack_from('<I',data,32)[0]+72*28
            assert at==0x13d100+72*28 and data[at:at+28]==bytes(28),hex(at)
            assert fixed[:at]==data[:at] and fixed[at+28:]==data[at+28:]
            assert fixed[at:at+28]==snap.native.SNAP_METADATA
            out[name]=fixed
        else:assert data==fixed
        for v in 'ABCDEF':
            name=f'S_PL{f}{v}.BIN'
            raw=files[name]
            new=snap.repair(raw,v,f,data)
            assert len(raw)==len(new)
            assert {i for i,(x,y) in enumerate(zip(raw,new)) if x!=y} <= allowed
            a,b=entry(raw,v),entry(new,v)
            assert [i for i,(x,y) in enumerate(zip(a,b)) if x!=y]==[1,8]
            assert b[1]&0x7fff==0x1c and b[8]&0x7fff==0xcc
            for bad in (new,raw[:-1]):
                try:snap.repair(bad,v,f,data)
                except ValueError:pass
                else:raise AssertionError('Wrong revision accepted')
            out[name]=new
    return out
def plan(src,parent,patch):
    for name,pin in META['output_files'].items():
        expected=parent if name==TRACK else pin['sha256']
        assert digest(src/name)==expected,name
    with (src/TRACK).open('rb') as stream:
        track=DataTrack(stream,45000,stream.seek(0,2))
        names=['1ST_READ.BIN','SNKCPU.BIN']
        for f in FIGHTERS:
            names.extend([f'PL{f}_DAT.BIN',*(f'S_PL{f}{v}.BIN' for v in 'ABCDEF')])
        records={n:read_file(track,n+';1')for n in names}
        original={n:records[n][1] for n in records}
        out=patch(original)
        changes=[]
        for n,data in out.items():
            rec,raw=records[n]
            assert len(data)==len(raw) and data!=raw
            changes.append(dict(name=n+';1',extent=rec.extent,original=raw,replacement=data))
            print(n,sha(data))
        edits,reports=plan_files(track,changes)
    sectors=len(edits);count=sum(len(e['user_patch_offsets']) for e in edits)
    assert count==sum(len(q['changed_payload_offsets']) for q in reports)
    print('planned',len(changes),'files',sectors,'sectors',count,'bytes')
    return (changes,edits,reports,sectors,count),original|out
def apply(src,dst,parent,batch,expected):
    if dst.exists() or dst.is_symlink():raise ValueError('Fresh target required')
    prev.META=json.loads(json.dumps(META))
    prev.META['output_files'][TRACK]['sha256']=parent
    prev.DataTrack=DataTrack;prev.read_file=read_file
    from disc_sectors import verify_mode1
    prev.verify_mode1=verify_mode1
    prev.save(src,dst,*batch)
    with (dst/TRACK).open('rb') as stream:
        image=DataTrack(stream,45000,stream.seek(0,2))
        for name,raw in expected.items():
            actual=read_file(image,name+';1')[1]
            assert actual==raw
            if name.startswith('S_PL'):entry(actual,name[6])
    print('Verified boot, 9 DATs and all 54 module entries twice')
