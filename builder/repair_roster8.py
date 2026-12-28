import repair_roster7 as r
from pathlib import Path
import repair_snap8
import repair_genmu8
import repair_cosmetics as c
import sys
def latest(files):
    first=r.snap
    r.snap=repair_snap8
    try:out=r.snap_change(files)
    finally:r.snap=first
    for name,v in [('1ST_READ.BIN','boot'),*(('S_PL3B'+v+'.BIN',v)for v in 'ABCDEF')]:
        before=files[name]
        after=c.correct(before,v)
        assert {i for i,(a,b)in enumerate(zip(before,after))if a!=b}=={i+j for i in (c.BOOT_SITES if v=='boot'else c.MODULE_SITES)for j in (0,1)}
        for invalid in (before[:-1],after):
            try:c.correct(invalid,v)
            except ValueError:pass
            else:raise AssertionError('Wrong revision accepted')
        out[name]=after
    name='PL44_DAT.BIN'
    before=files[name]
    after=repair_genmu8.repair(before)
    assert {i for i,(a,b)in enumerate(zip(before,after))if a!=b}=={0xf21a4,0xf21a6}
    out[name]=after
    return out
