import repair_roster7 as r
import repair_screw13 as screw
from pathlib import Path
import sys
R12='84b079dd5e57526e8b110786179c6cf800dadffbdbf5b02ca9091673840b2003'
def latest(files):
    out={}
    for v in 'ABCDEF':
        name=f'S_PL40{v}.BIN'
        before=files[name]
        after=screw.repair(before,v)
        assert {i for i,(a,b)in enumerate(zip(before,after))if a!=b} == {0x578a}
        out[name]=after
    return out
