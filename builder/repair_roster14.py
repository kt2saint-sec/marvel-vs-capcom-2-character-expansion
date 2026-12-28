import repair_roster7 as r
import repair_wave_cancel14 as wave
from pathlib import Path
import sys
R13='bfbaaa0d172616510dbf5989985ff268d5066aa6a672c440c5f7902bba1a7766'
def latest(files):
    n='PL3B_DAT.BIN'
    before=files[n]
    after=wave.repair(before)
    assert len(before)==len(after)
    assert {i for i,(a,b)in enumerate(zip(before,after))if a!=b} == {1053066,1053330,1053594}
    for i in (1053066,1053330,1053594):assert before[i]==0 and after[i]==128
    return {n:after}
