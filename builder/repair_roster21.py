"""Iori, damage, and secondary palette selection changes."""
import repair_roster7 as r
import guest_colors21 as color
import repair_power as power
from pathlib import Path
import sys
R20='fa248ec20a35f0bda58723caf7f5ea9dd69c4236e2b2dc1b7b7dae6e61cdfff6'
def latest(files):
    out=power.changes(files)
    assert set(out)<={f'PL{k}_DAT.BIN' for k in r.FIGHTERS}
    changed=color.changes(files)
    assert set(changed)=={'1ST_READ.BIN'}
    parent=files['1ST_READ.BIN'];raw=changed['1ST_READ.BIN']
    assert len(parent)==len(raw) and raw!=parent and raw[:color.SITE]==parent[:color.SITE] and raw[color.SITE+20:]==parent[color.SITE+20:]
    return out|changed
