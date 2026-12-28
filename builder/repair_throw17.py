"""R16 standing throw reach corrections for the 80-unit guest push distance.

Kyo has a dedicated attack-side throw range. Zero's standing receiving
rectangle is used only in field 6 of 98 patterns. No change to the fixed
push widths, limb hurtboxes, attacks, command inputs, throw damage or art.
"""
from hashlib import sha256
import struct

PINS = {
    '3C': '0e3807a2b14daee832a5c2b5d6d93515f763b2945d8c212c13a2dedecadf89f2',
    '44': 'a8fe1511aa6156bc34b7355e1ac5798acd11a72d104396d7b490420ccd04d98a',
}

def repair(dat,k):
    if sha256(dat).hexdigest() != PINS.get(k):
        raise ValueError('Expected R16 Kyo or Zero DAT')
    h = struct.unpack_from('<16I',dat)
    if k == '3C':
        index, expected = 652, 0x13cd60
        before = (-13,14,-22,24)
        # Retain the shorter-than-stock Kyo throw range. Net increase of
        # two local units gives (29 + 20) * 5/3 = 81.67 world units.
        after = (-14,15,-22,24)
        users = []
    else:
        index, expected = 4, 0xf065c
        before = (0,15,-30,30)
        # Match the 20-unit standing receiving width used by Terry, Kyo,
        # Rock, Joe and Rugal, preserving Zero's distinct vertical size.
        after = (0,20,-30,30)
        users = [12]*98
    fields = [(i-h[6])%16 for i in range(h[6],h[7],2)
              if (struct.unpack_from('<H',dat,i)[0] & 8191) == index]
    at = h[7] + 8*index
    if fields != users or at != expected or struct.unpack_from('<4h',dat,at) != before:
        raise ValueError('Unexpected throw rectangle or pattern references')
    if struct.unpack_from('<2h',dat,h[7]+252*8)!=(0,24):
        raise ValueError('Unexpected native standing push width')
    out = bytearray(dat)
    struct.pack_into('<4h',out,at,*after)
    return bytes(out)
