"""Jump presentation and safe return branches."""
import repair_roster7 as r
import repair_jump19 as jump
from pathlib import Path
import sys
import repair_storm19 as storm
R18='dde258f3e81270d49d1ebf8700b524173b09885462945c8ee752283b685e5b86'
def latest(files):
    out=jump.changes(files)
    def update(name,fn,start,limit):
        original=out.get(name,files[name])
        edited=fn(original)
        assert len(edited)==len(original) and edited!=original
        assert edited[:start]==original[:start] and edited[limit:]==original[limit:]
        out[name]=edited
    update('1ST_READ.BIN',storm.repair_boot,0x3aee00,0x3aee98)
    for v in 'ABCDEF':
        update(f'S_PL3F{v}.BIN',storm.repair_program,0x58c0,0x58cc)
    update('PL3F_DAT.BIN',storm.repair_dat,0x12d348,0x12d34c)
    return out
