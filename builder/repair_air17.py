"""Deny only the eight requested characters at both native dash recognizers.
The original state dispatcher, jump and flight tables, command callbacks,
Terry and non-guest behavior remain in place.
"""
from hashlib import sha256
import struct
PIN='fade4189c71d803780433b9af9ba102897d5ad3753217dda9c5b7af107299611'
TARGETS=(60,61,62,63,64,65,67,68)
BASE=0x8c010000
SITES=((0x43f6e,0x3aeb00,'e62fd62fc62f224ffc7f2f90'),(0x44184,0x3aeb80,'e62f224ffc7f6e90436eee03'))
def gate(offset,cave):
    # Entry r4=actor. ID is signed MOV.B, targets are all beneath 0x80.
    words=[0x8441]
    for k in TARGETS:
        words.extend((0x8800|k,0x8900))  # cmp/eq, bt reject
    if offset==0x43f6e:
        # Recognizer with direction history. Restore five prologue words.
        words.extend((0x2fe6,0x2fd6,0x2fc6,0x4f22,0x7ffc))
        field=len(words); words.append(0)  # PC relative MOV.W
        delay=9
    else:
        # Direct PP recognizer. Restore five words then the original
        # MOV.L @(R0,R14),R3 in the delay slot after jump address capture.
        words.extend((0x2fe6,0x4f22,0x7ffc))
        field=len(words); words.extend((0,0x6e43))
        delay=0x03ee
    jump=len(words);words.extend((0,0x432b,delay))
    reject=len(words);words.extend((0xe000,0x000b,9))
    for j in range(2,18,2):words[j]|=reject-j-2
    # Both native prologues originally load actor field 20C via a PC literal.
    words[field]=0x9000|(len(words)-field-2)
    words.append(0x20c)
    if len(words)%2:words.append(9)
    words[jump]=0xd300|((len(words)*2-((jump*2+4)&~3))//4)
    return struct.pack('<'+'H'*len(words)+'I',*words,BASE+offset+12)
def repair(boot):
    if sha256(boot).hexdigest()!=PIN:raise ValueError('r16 boot required')
    out=bytearray(boot)
    for offset,cave,original in SITES:
        if out[offset:offset+12].hex()!=original or any(out[cave:cave+128]):raise ValueError('Unexpected native dash or reserved area')
        code=gate(offset,cave)
        assert len(code)<=128
        out[cave:cave+len(code)]=code
        stub=struct.pack('<3H',0xd301,0x432b,9)
        if offset%4:stub+=struct.pack('<IH',BASE+cave,9)
        else:stub+=struct.pack('<HI',9,BASE+cave)
        out[offset:offset+12]=stub
    assert len(out)==len(boot)
    return bytes(out)
