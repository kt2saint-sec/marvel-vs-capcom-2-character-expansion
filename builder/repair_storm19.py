"""Bind Geese's retained Raging Storm art to his existing attack child.

The original PL16_TBL.BIN render-only overlay at +63A8 shows cells 49..54,
one visit each, looping from 54 to 51. Its +63DC fade uses 55..64 twice
each. The prior GFX2 file already contains these cells and their palettes.
The attack and release still use the original animation and combat data.
"""
import struct
from hashlib import sha256
import terry_program as tp

LEASE=0x8C3BEE00
TARGETS=(0x8C045748,0x8C034E8C,0x8C034DEE)
REGION=0x58C0

def code():
    a=tp._SH4Block(LEASE-tp.ORIGINAL_LENGTH)
    w=a.word
    def kind():
        w(0xe020); w(0x00ec); w(0x8803)
    a.begin('active')
    kind()
    a.if_false('enqueue')
    # Active core keeps its native hidden hurt/attack descriptor. Draw
    # sprite 49 from its first LOAD, then cycle 50..54,51..54 via +144.
    a.field(0x144);w(0x00ee);w(0x7001)
    w(0x8837);a.if_false('index')
    w(0xe033)
    a.label('index')
    w(0x6203);a.field(0x144);w(0x0e26)
    a.label('enqueue')
    a.literal('enqueue',TARGETS[0],3);w(0x432b);w(9)
    a.pool()
    for name,target in zip(('load','advance'),TARGETS[1:]):
        a.begin(name)
        a.literal('native',target,3)
        kind();a.if_true('fade')
        w(0x432b);w(9)
        a.pool()
    a.begin('fade')
    # Preserve original LOAD/ADV, registers, pause, resource cleanup and free
    # timing. +23 is the subtype byte, always zero for core3 until release.
    # It is private here. +24, the native display layer, stays untouched.
    w(0x4f22);w(0x430b);w(9);w(0x4f26)
    w(0x2f06)
    w(0xe023);w(0x00ec);w(0x600c)
    w(0xe214);w(0x3022);a.if_true('hide')
    w(0x6203);w(0x7201);w(0x4001);w(0x7037);w(0x6103)
    w(0xe023);w(0x0e24)
    a.branch('draw')
    a.label('hide');w(0xe1ff)
    a.label('draw')
    a.field(0x144);w(0x0e16)
    w(11);w(0x60f6)
    a.pool()
    return a.finish()

def repair_boot(raw):
    body,labels=code()
    at=LEASE-0x8c010000
    if len(raw)!=0x3b0000 or len(body)>0x100 or any(raw[at:at+0x100]):
        raise ValueError('Occupied Geese effect lease')
    return raw[:at]+body+raw[at+len(body):]

def repair_program(raw):
    if (len(raw)!=0x8000 or sha256(raw[0x56d0:0x58d0]).hexdigest()!=
        '35e284242065906e70b715234895e1c153eb31d4e4ea365a89fb4bb2d44a0968'
        or struct.unpack_from('<3I',raw,REGION)!=TARGETS):
        raise ValueError('Unexpected Geese child path')
    body,labels=code()
    patch=struct.pack('<3I',*(LEASE+labels[k] for k in ('active','load','advance')))
    return raw[:REGION]+patch+raw[REGION+12:]

def repair_dat(raw):
    if (len(raw)!=0x143360 or sha256(raw[0x40:0x110a40]).hexdigest()!=
        '4c97fa97f657f360c3f13637bf1efd98065b9c2e53d5cf0824d718de3948b735'):
        raise ValueError('Unexpected graphics')
    def u(at):return struct.unpack_from('<I',raw,at)[0]
    base=u(20)
    cell=base+u(base+u(base+0x100+4*21)+4*15)
    if cell!=0x12d344 or raw[cell:cell+20]!=bytes.fromhex('64000180ffffffff800000000000000000003001'):
        raise ValueError('Unexpected Geese core')
    return raw[:cell+4]+struct.pack('<I',49)+raw[cell+8:]
