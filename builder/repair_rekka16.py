"""Preserve all Kyo poses and cancel markers, reduce the light third windup.
In R15 the earliest legal second-to-third strike is 12 + 16 = 28 ticks
against a 24-tick grounded reaction. This reduces the interval to 20.
"""
from hashlib import sha256
import struct

BASE = '2f98aa9ea8bf4dcdf770ac353fac93277702f923dd65586ccff92925f38f6a04'

def repair(dat):
    if sha256(dat).hexdigest() != BASE:
        raise ValueError('R15 Kyo DAT required')
    def dword(p):
        return struct.unpack_from('<I',dat,p)[0]
    anim = dword(20)
    table = anim + dword(anim+0x100+14*4)
    start = anim + dword(table+36*4)
    if start != 0x135084 or any(anim + dword(table+4*s) != start for s in (37,38)):
        raise ValueError('Unexpected shared light rekka pose table')
    if dat[start+80] != 36 or dat[start+82] != 4:
        raise ValueError('Unexpected third strike')
    result = bytearray(dat)
    for i in range(4):
        at = start + i*20
        if (dat[at] or dat[at+2] != 4 or dword(at+4) != 843+i or dat[at+10] != 0x80):
            raise ValueError('Unexpected light rekka startup pose')
        result[at+2] = 2
    return bytes(result)
