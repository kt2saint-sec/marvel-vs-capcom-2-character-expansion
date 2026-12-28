"""Alternate body palettes for all nine guests, preserving first button and non-guest tables."""
import repair_roster7 as r
import alternate_palettes20 as palettes
from pathlib import Path
import sys,struct
R19='6baff8e2cea787053d99cd3e7e1112364ec625f4687f9e238742ce099fc653da'
def latest(files):
    result=palettes.changes(files)
    assert set(result)=={f'PL{k}_DAT.BIN' for k in r.FIGHTERS}
    for n,raw in result.items():
        original=files[n]
        start=struct.unpack_from('<I',original,8)[0]
        assert len(original)==len(raw) and original!=raw
        assert raw[:start+256]==original[:start+256] and raw[start+1536:]==original[start+1536:]
        assert len({raw[start+i*256:start+i*256+32] for i in range(6)})==6
    return result
