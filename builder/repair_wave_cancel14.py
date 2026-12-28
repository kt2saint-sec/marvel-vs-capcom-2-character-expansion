"""Enable standard native super admission on Power Wave's first startup cell."""
from hashlib import sha256
import struct

BASE = "cdea4e66f829aed6bf84b42e78e56ad14283090d3a0ae08205e7aeefa38a3280"

def repair(raw):
    if sha256(raw).hexdigest() != BASE:
        raise ValueError('Requires unmodified R12/R13 Terry DAT')
    out = bytearray(raw)
    def dword(at): return struct.unpack_from('<I',raw,at)[0]
    anim = dword(5*4)
    routes = anim + dword(anim+0x100+14*4)
    for seq, expected in ((2,1053056), (3,1053320), (4,1053584)):
        at = anim + dword(routes+4*seq)
        if at != expected or raw[at:at+20] != bytes.fromhex('00000200d701000080000000000000000000c400'):
            raise ValueError('Power Wave startup data mismatch')
        # Native cancel bit on the very first nonattacking two-tick cell.
        # Same native contract already used on 14/5..7 Burn Knuckle startup.
        if raw[anim+dword(routes+4*(seq+3))+10] != 0x80:
            raise ValueError('Burn Knuckle admission differs')
        out[at+10] = 0x80
    return bytes(out)
