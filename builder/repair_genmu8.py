"""Close the lower side of the crescent at launch. PL44_DAT v10 only."""
import hashlib
import struct

PREIMAGE='3a98ffe7aa44d9da6b04a8ac571a1e4391b261cccffd19b9feb5574b804cb4a2'
OFFSET=0xf21a4
BEFORE=struct.pack('<4h',-55,23,30,70)
AFTER=struct.pack('<4h',-23,55,30,70)

def repair(raw):
    if hashlib.sha256(raw).hexdigest()!=PREIMAGE:
        raise ValueError('Genmu requires untouched v10 PL44_DAT.BIN')
    tables=struct.unpack_from('<16I',raw)
    references=[(i,j) for i in range((tables[7]-tables[6])//16)
                for j,n in enumerate(struct.unpack_from('<8H',raw,tables[6]+16*i)) if (n&8191)==914]
    if references!=[(366,1)] or tables[7]+914*8!=OFFSET or raw[OFFSET:OFFSET+8]!=BEFORE:
        raise ValueError('Genmu lower shape is shared or changed')
    # Native x is mirrored at authoring time. Preserve far edge +78 local,
    # lower y interval [-40,+100] and all upper geometry. Extend the near
    # edge of this one rectangle from +32 to -32 within the crescent's
    # horizontal silhouette. 96 forward launch now starts at 64, not 128.
    return raw[:OFFSET]+AFTER+raw[OFFSET+len(AFTER):]
