import repair_roster7 as r
import repair_link11 as link
from pathlib import Path
import sys
R10='e7fedb8b92c3134dab7427bfe9772c584c250854f2a70852129d8f57432cd91e'
def latest(files):
    out={}
    for k in ('3F','40'):
        if k=='40':
            n='PL40_DAT.BIN'
            out[n]=link.repair_dat(files[n],k)
            assert sum(a!=b for a,b in zip(files[n],out[n]))==4
        for v in 'ABCDEF':
            name=f'S_PL{k}{v}.BIN'
            before=files[name]
            after=link.repair(before,v,k)
            assert {i for i,(a,b)in enumerate(zip(before,after))if a!=b} <= set(range(0x320,0x48e))|set(range(0x352c,0x3530))
            out[name]=after
    return out
