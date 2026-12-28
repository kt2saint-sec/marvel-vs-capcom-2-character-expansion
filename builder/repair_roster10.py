import repair_roster7 as r
import repair_snap10
from pathlib import Path
import sys
R9='bcdbf64a382400745b1eda5a62d322e72c6138b8c2d00f0c741c7584001ae8a2'
def latest(files):
    out={}
    with (r.HERE/'roster-v10r6'/r.TRACK).open('rb') as f:
        track=r.DataTrack(f,45000,f.seek(0,2))
        dat=files['PL3E_DAT.BIN']
        for v in 'ABCDEF':
            name=f'S_PL3E{v}.BIN'
            original=r.read_file(track,name+';1')[1]
            after=repair_snap10.repair(original,v,'3E',dat)
            before=files[name]
            assert {i for i,(a,b)in enumerate(zip(before,after))if a!=b} <= set(range(0xcc,0x200))
            out[name]=after
    return out
