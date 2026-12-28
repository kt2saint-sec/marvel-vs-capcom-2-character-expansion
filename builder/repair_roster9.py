import repair_roster7 as r
import repair_gamma9
from pathlib import Path
import sys
R8='f69a959a06a267fd9fcc166254b866c51eafe8507a26633127b151f1d63adad0'
def latest(files):
    name='PL3C_DAT.BIN'
    before=files[name]
    after=repair_gamma9.repair(before)
    assert {i for i,(a,b)in enumerate(zip(before,after))if a!=b} <= set(range(0x128c44,0x128c58))|{0x128c8a,0x128c8b}
    for invalid in (before[:-1],after):
        try:repair_gamma9.repair(invalid)
        except ValueError:pass
        else:raise AssertionError('Invalid DAT accepted')
    return {name:after}
