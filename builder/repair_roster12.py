from presentation import *
import repair_taunts12 as taunts
from iso_relocate import plan_relocations
from iso_patch import IsoIndex
from build_five_fighters import _reservations,build_terry
import sys,json
R11='836b13096427c386b36d5b3e08183b3f83d6701c8d261d914920d1b64bbd0fef'
def resources(disc):
    names=['1ST_READ.BIN','SNKCPU.BIN']
    for f in r.FIGHTERS:names.extend([f'PL{f}_DAT.BIN',*(f'S_PL{f}{v}.BIN' for v in 'ABCDEF')])
    return {n:r.read_file(disc,n+';1') for n in names}
def load(src):
    with (src/r.TRACK).open('rb') as f:
        disc=r.DataTrack(f,45000,f.seek(0,2))
        return {n:raw for n,(rec,raw)in resources(disc).items()}
def change(files):
    updated=taunts.changes(files)
    updated.update(present(files|updated))
    return updated
def relocate(src,parent,fn):
    for name,pin in r.META['output_files'].items():
        expected=parent if name==r.TRACK else pin['sha256']
        assert r.digest(src/name)==expected,name
    meta=[t for i in json.loads((root/'manifests/dreamcast-verification.json').read_text())['discs']
          if 'mvc2-usa'in i['gdi']for t in i['tracks']if t['number']==3][0]
    path=root/meta['path']
    assert r.digest(path)==meta['sha256']=='1e064abb9fe0646f62e6b0bf0e102df9155d9e25f62bccc1832f1a5beb85a862'
    with (src/r.TRACK).open('rb')as f,path.open('rb')as g:
        disc=r.DataTrack(f,45000,f.seek(0,2));stock=r.DataTrack(g,45000,g.seek(0,2))
        records=resources(disc);original={n:raw for n,(rec,raw)in records.items()}
        out=fn(original)
        slots=_reservations(disc,stock,[(n,(len(raw)+2047)//2048)for n,raw in sorted(out.items())])
        requests=[]
        for n,raw in sorted(out.items()):
            rec,old=records[n];start,count=slots[n]
            assert old!=raw
            requests.append(dict(name=n+';1',extent=rec.extent,original=old,replacement=raw,target_lba=start,
                target_sectors=count,target_raw_sha256=build_terry.span_digest(disc,start,count)))
            print(n,len(raw),start,count,r.sha(raw),flush=True)
        edits,reports=plan_relocations(disc,requests,expected_track_sha256=parent)
        sectors=len(edits);count=sum(len(e['user_patch_offsets'])for e in edits)
        assert len(requests)==len(reports)
    return (requests,edits,reports,sectors,count),original|out
def build(src,dst,parent=R11,fn=change):
    if dst.exists()or dst.is_symlink():raise ValueError('Fresh target required')
    batch,expected=relocate(src,parent,fn)
    r.apply(src,dst,parent,batch,expected)
    with (src/r.TRACK).open('rb') as f,(dst/r.TRACK).open('rb') as g:
        def unchanged(f):
            skip={'/'+q['name']for q in batch[0]}
            index=IsoIndex(r.DataTrack(f,45000,f.seek(0,2)))
            return [(i.path,i.extent,i.size,i.flags)for i in index.records if i.path not in skip]
        assert unchanged(f)==unchanged(g)
    print('PASS',r.digest(dst/r.TRACK))
