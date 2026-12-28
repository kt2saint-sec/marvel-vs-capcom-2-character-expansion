"""Enable all six custom colors inside the mod's added menu membership helper.
No save edits, stock paths use the original lower or upper membership logic.
"""
import struct
SITE=0x35b868
OLD=bytes.fromhex('17900235018b48a0090013900235018b16a00900')
def patch(b):
 if b[SITE:SITE+20]!=OLD or b[0x35b8fa:0x35b900].hex()!='01e0022a02a0':
    raise ValueError('Unexpected menu palette helper')
 code=struct.pack('<10H',
    0xe045,0x3502,0x8949, # >= 45 -> no membership, as before
    0xe03b,0x3502,0x8b03, # <3B -> ordinary native low mask helper
    0x6053,0x8842,0x8916, # 42 -> original high mask helper
    0x8b3e) # other guests -> original TRUE scratch result
 return b[:SITE]+code+b[SITE+len(code):]
def changes(files):
 return {'1ST_READ.BIN':patch(files['1ST_READ.BIN'])}
