"""Scoped Zero controls and hyper background on eight guests."""
import repair_roster7 as r
import repair_blue18 as blue
import zero_controls18 as controls
from pathlib import Path
import sys,struct
R17='7fa146c38d62855294c641f879602fde3f5a5281caadd0a707c8317d079ae65d'
def latest(files):
    boot=files['1ST_READ.BIN']
    assert r.sha(boot)=='5f0e968b226b3622cce2804c5e659ba371a97482c57d2ce60abe12cf23100c6f'
    fixed=blue.repair(boot)
    assert r.sha(fixed)=='63872f15fcde9ed5074286e8fc2664784811affb9f48ab15bcbeb2124717be25'
    out=controls.changes(files)
    assert set(out)=={f'S_PL44{v}.BIN' for v in 'ABCDEF'}
    allowed=set(range(0x6d80,0x6f80))
    for a in (0x40ca,0x5d14,0x5d50):allowed.update(range(a,a+12))
    for a in (0x44c6,0x5c58,0x4756,0x510a,0x5b3a,0x600c,0x6016,0x6846,0x6cda,*range(0x5fb2,0x6003,16)):allowed.update((a,a+1))
    for n,t in out.items():
        actual={i for i,(a,b) in enumerate(zip(files[n],t)) if a!=b}
        assert actual and actual<=allowed and len(t)==len(files[n]),(n,actual-allowed)
        print(n,'controls bytes',len(actual))
    out['1ST_READ.BIN']=fixed
    return out
