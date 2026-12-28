"""Shorten four non-attacking startup poses in Kyo's light rekka follow-up."""
import repair_roster7 as r
import repair_rekka16 as rekka
from pathlib import Path
import sys
R15='db1d35fdfa65168ef1bdb7ecce1954b90cb3d868d9d5da5390329d7bab305c37'
def latest(files):
    n='PL3C_DAT.BIN'
    before=files[n]
    after=rekka.repair(before)
    assert len(before)==len(after)
    positions={i for i,(a,b)in enumerate(zip(before,after))if a!=b}
    print(n,'changes',[(hex(i),before[i],after[i])for i in sorted(positions)],flush=True)
    assert positions=={0x135086+i*20 for i in range(4)}
    for i in positions:assert (before[i],after[i])==(4,2)
    for invalid in (before[:-1],after):
        try:rekka.repair(invalid)
        except ValueError:pass
        else:raise AssertionError('Wrong revision accepted')
    return {n:after}
