"""Reposition and animate captured opponent on Iori's Ya Otome hits.

Apply to the owner's grip grid and grip selectors, without changing the
collision window, position of ordinary throws, paired release or control flow.
"""
import struct
from read_present import seq,anim,u32
def yaori(dat):
    d=bytearray(dat)
    # Negative x in the grip table is forward, resolved relative to facing.
    # Victim pose numbers 0..7 = high/low flinch, 2 and 6 = deep recoil.
    grips=[
        (-45,0,4),(-50,2,2),(-48,0,6),(-48,2,1),(-52,3,3),
        (-45,0,5),(-50,0,7),(-42,0,1),(-41,1,5),(-38,3,2),
        (-50,3,3),(-46,0,6),(-47,1,5),(-42,0,7),(-36,0,6),
        (-31,1,5),(-32,5,1),(-31,8,2),(-34,10,3)]
    base=u32(d,12)
    for m in range(59):
        for j,(x,y,pose) in enumerate(grips):
            off=base+1024*m+8*(32+j)
            assert d[off:off+8]==bytes(8)
            struct.pack_into('<hhBBbB',d,off,x,y,pose,1,1,0)
    a=anim(dat)
    st,rr=seq(a,17,46)
    assert len(rr)==45 and seq(a,17,44)[0]==st
    assert [(n,t[0])for n,t in enumerate(rr)if t[0]]==list(zip([2,5,10,16,26,32,40],range(33,40)))
    def setgrips(st,rows,changes):
        for i,t in enumerate(rows):
            assert t[16]==0
            if i in changes:j=changes[i]
            d[u32(d,20)+st+20*i+16]=32+j
    setgrips(st,rr,{0:0,2:1,3:0,5:2,8:5,10:3,13:0,16:4,19:3,21:5,26:6,28:0,32:1,34:3,36:0,40:6,42:5})
    st,rr=seq(a,17,52)
    assert len(rr)==40 and all(u32(rr[t],4)==646 for t in (13,16,19,22))
    setgrips(st,rr,{0:8,1:7,2:8,3:9,4:10,5:7,6:8,7:7,8:9,9:8,10:9,11:8,12:7,13:13,14:11,15:12,16:13,17:11,18:12,19:13,20:11,21:12,22:13,23:11,24:12,25:14,26:15,27:16,28:17,29:18})
    return bytes(d)
def terry(dat):
    # Existing Terry group 16 held sprites were all his idle guard.
    a=anim(dat);d=bytearray(dat)
    for s in range(9):
        st,rr=seq(a,16,s)
        assert len(rr)==1 and u32(rr[0],4)==159
        struct.pack_into('<I',d,u32(d,20)+st+4,561+s)
    return bytes(d)
def changes(files):
    return {k:fn(files[k])for k,fn in [('PL3D_DAT.BIN',yaori),('PL3B_DAT.BIN',terry)]}
if __name__=='__main__':
    import repair_roster7 as r
    from pathlib import Path
    parent='6baff8e2cea787053d99cd3e7e1112364ec625f4687f9e238742ce099fc653da'
    src=Path('roster-v10r19')
    batch,expected=r.plan(src,parent,changes)
    r.apply(src,Path('roster-v10rya'),parent,batch,expected)
