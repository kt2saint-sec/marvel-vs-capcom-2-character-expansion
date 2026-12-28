"""Scoped activation and pose timing updates for two confirmed combo gaps."""
import repair_roster7 as r
import repair_rave15 as rave
from pathlib import Path
import sys
R14='ac9f6f46671e5f041214a85c0adddfc0a80b3525aebedb0fbbad737ae137fd2f'
def latest(files):
    out={}
    for n,repair in (('PL3E_DAT.BIN',rave.repair_rock),('SNKCPU.BIN',rave.repair_animation),('PL40_DAT.BIN',rave.repair_joe)):
        before=files[n]
        after=repair(before)
        assert len(before)==len(after)
        positions={i for i,(a,b)in enumerate(zip(before,after))if a!=b}
        print(n,'changes',[(hex(i),before[i],after[i])for i in sorted(positions)],flush=True)
        if n=='PL3E_DAT.BIN':assert positions=={0x13b073}
        if n=='SNKCPU.BIN':assert positions=={0x9ac6+i*20 for i in range(4)}
        if n=='PL40_DAT.BIN':assert positions=={0xdba33,0xcf528+82,0xcf528+102}
        for invalid in (before[:-1],after):
            try:repair(invalid)
            except ValueError:pass
            else:raise AssertionError('Wrong revision accepted')
        out[n]=after
    return out
