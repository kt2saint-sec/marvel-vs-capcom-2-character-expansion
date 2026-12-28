"""Preserve Kyo's Gamma Tornado victim hold through the native victim scheduler."""
import struct
from hashlib import sha256
PIN='6cc03e26b1d7946db816ddd356ddf3d8d6e590ecaea5d1cb4255174ba93e990c'
def repair(dat):
    if sha256(dat).hexdigest()!=PIN:raise ValueError("Expected R7/R8 Kyo DAT")
    # Native 04A596 consumes owner's 1EA each held-victim visit. Refresh it
    # only after a successful pair maintenance, until Gamma has released.
    # Replace two long branches with short equivalents to make room.
    at=0x128c44
    expected=(0x8901,0xa007,9,0xd311,0x430b,0x64e3,0x2008,0x8b01,0xa020,9)
    if struct.unpack_from('<10H',dat,at)!=expected or struct.unpack_from('<H',dat,0x128c8a)!=(9,):
        raise ValueError("Kyo Gamma routine differs")
    out=bytearray(dat)
    struct.pack_into('<10H',out,at,
        0x8b08,0xd312,0x430b,0x64e3,0x2008,0x8923,0x901b,0xe201,0x0e24,0x0009)
    struct.pack_into('<H',out,0x128c8a,0x1ea)
    return bytes(out)
