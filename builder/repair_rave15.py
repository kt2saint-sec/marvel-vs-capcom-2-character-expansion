"""Grounded ninth hit into Rock's finisher and last punch into Joe's tornado.
Input is the private R14 build. No command, damage, hitbox, launch or guard
flags change. Preserve every pose and all active frames.
"""
from hashlib import sha256
import struct

def _checked(raw, digest):
    if sha256(raw).hexdigest() != digest:
        raise ValueError('R14 data required')
    return bytearray(raw)

def _dword(raw, at):
    return struct.unpack_from('<I',raw,at)[0]

def _stream(raw, root, group, seq):
    table = root + _dword(raw,root+0x100+4*group)
    return root + _dword(raw,table+4*seq)

def _reaction(out, expected, signature):
    # 8C05646x copies metadata byte 3 to +231, then 8C058498 chooses the
    # grounded hurt sequence. +6 is not the grounded reaction timer.
    at = _dword(out,32) + 68*28
    if at+3 != expected or out[at:at+28] != bytes.fromhex(signature):
        raise ValueError('Unexpected attack 68')
    out[at+3] = 0x30   # heavy grounded reaction, group 13/2 or 13/8

def repair_rock(dat):
    out = _checked(dat,'307906b98b155e8b1802590b166cd14daacc302241961010364421462488f2d5')
    _reaction(out,0x13b073,'04001010000a20001804700004050014200000000000000000000000')
    return bytes(out)

def repair_animation(snkcpu):
    out = _checked(snkcpu,'3a48e4ca54418cbea60c4b8038a6c03b9d3c04b52f7074b440c69b806033be3e')
    at = _stream(out,0,18,67)
    if at != 0x9ac4 or out[at+80] != 69 or out[_stream(out,0,18,77)+80] != 68:
        raise ValueError('Unexpected Rave layout')
    # Hit 9 to selector 9 takes 2-3 unpaused updates. Allow another 16
    # for the four windup poses before attack 69, within the 24-tick reaction.
    for p in range(at,at+80,20):
        if out[p] or out[p+2] != 7:
            raise ValueError('Unexpected Rave windup')
        out[p+2] = 4
    return bytes(out)

def repair_joe(dat):
    out = _checked(dat,'93f1f73b52f2cd1a254eb54b6da0108dbe7b02c12d25c706edfc5093ee40a9d8')
    _reaction(out,0xdba33,'02001010000614001a048003040b020a2d2e04010000001e00060000')
    # Hurricane Tiger's final punch (also fourth/eighth) has a heavy
    # reaction. Reduce just two idle pose durations before emit 8. This
    # brings the first collider from 33 to 20 updates after the last punch.
    at = _stream(out,_dword(out,20),14,42)
    if at != 0xcf528 or any(out[at+i*20] for i in range(7)):
        raise ValueError('Unexpected Hurricane Tiger layout')
    for p,ticks in ((at+82,12),(at+102,7)):
        if out[p] != ticks:
            raise ValueError('Unexpected Tiger windup')
        out[p] = 3
    return bytes(out)
