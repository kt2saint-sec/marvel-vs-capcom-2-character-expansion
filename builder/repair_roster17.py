"""Kyo and Zero ground throw eligibility, isolated R16 input only."""
import repair_roster7 as r
import repair_air17 as air
import repair_throw17 as capture
from pathlib import Path
import sys,struct
R16='2add077cedf954c163d0a6a08cfcbea3f46e433320f632c150e8bbce750905de'
def latest(files):
    boot=files['1ST_READ.BIN']
    fixed=air.repair(boot)
    out={'1ST_READ.BIN':fixed}
    allowed=set()
    for site,block,pattern in air.SITES:
        allowed.update(range(site,site+12))
        allowed.update(range(block,block+len(air.gate(site,block))))
    actual={i for i,(a,b) in enumerate(zip(boot,fixed)) if a!=b}
    assert actual and actual<=allowed and len(boot)==len(fixed)
    print('air gate boot bytes',len(actual),'IDs',air.TARGETS,flush=True)

    for k,idx,changes in [('3C',652,{0x13cd60:(243,242),0x13cd62:(14,15)}),('44',4,{0xf065e:(15,20)})]:
        n='PL'+k+'_DAT.BIN'
        before=files[n]
        h=struct.unpack_from('<16I',before)
        uses=[j for pos in range(h[6],h[7],16)for j,i in enumerate(struct.unpack_from('<8H',before,pos)) if i&8191==idx]
        assert uses==([] if k=='3C' else [6]*98)
        assert h[7]+idx*8==(0x13cd60 if k=='3C' else 0xf065c)
        after=capture.repair(before,k)
        assert len(before)==len(after)
        positions={i:(a,b) for i,(a,b)in enumerate(zip(before,after))if a!=b}
        print(n,'changes',[(hex(i),*v)for i,v in positions.items()],'ordinary pattern references',len(uses),flush=True)
        assert positions==changes
        for invalid in (before[:-1],after):
            try:capture.repair(invalid,k)
            except ValueError:pass
            else:raise AssertionError('Wrong revision accepted')
        out[n]=after
    return out
