"""Retain live guest super backgrounds during native attack and capture phases.

Native 044D04 combines the six actors' +328 bytes and restores the normal
stage when all reach zero. Leave the +3F8/+3F9 DHC permission clock, attack
states, meter, and initial 050834 flash unchanged. Uses no writable storage.
"""
from hashlib import sha256
import struct
import terry_program as tp

BASE = 0x8C010000
SITE = 0x8C0479BE
LEASE = 0x8C3BEC00
LIMIT = 0x400
ACTIVE = {0x3C:(5,), 0x3D:(3,7), 0x3E:(6,7,8,9), 0x3F:(3,7,8),
          0x40:(3,4,8), 0x41:(4,5), 0x43:(39,41,44,45), 0x44:(32,33,34)}
PAIRED = {0x3D:(7,),0x43:(39,44,45)}

def emit():
    a = tp._SH4Block(LEASE-tp.ORIGINAL_LENGTH)
    w = a.word
    def get(field):
        a.field(field)
        w(0x00ec)
    def jump(addr,key):
        a.literal(key,addr,3)
        w(0x432b)
        w(0x0009)
    a.begin('timer')
    # R14 points to the player. R0, R2 and R3 are dead at 0479BE.
    # Don't touch startup, zero timers, recovery, interrupts or regular assists.
    get(0x328)
    w(0x8805)
    a.if_false('normal')
    a.field(0x420)
    w(0x00ed)
    w(0x4015)
    a.if_false('normal')
    get(0x255)
    for mode in (3,8):
        w(0x8800 | mode)
        a.if_true('normal')
    get(0x1d0)
    w(0x881d)
    a.if_true('active')
    w(0x881e)
    a.if_true('paired')
    a.branch('normal')
    for name, routes in [('paired',PAIRED),('active',ACTIVE)]:
        a.label(name)
        get(0x52c)
        for identity in routes:
            w(0x8800 | identity)
            a.if_true(name + str(identity))
        a.branch('normal')
        for identity,selectors in routes.items():
            a.label(name + str(identity))
            get(0x1e9)
            for selector in selectors:
                w(0x8800 | selector)
                a.if_true('hold')
            a.branch('normal')
    a.label('hold')
    # Match the 5-tick stock Ryu timer floor. Hold only an already-live
    # timer, never start a flash or write the companion owner/level byte.
    w(0xe205)
    jump(0x8C0479D8,'continue')
    a.label('normal')
    # Reproduce the original first five instructions. The two destinations
    # are the stock decrement and the timer-zero skip. Their first live use
    # of r3 is original counter value and new mov.w respectively.
    a.field(0x328)
    w(0x02ec)
    w(0x2228)
    a.if_true('skip')
    a.literal('decrement',0x8C0479C8,3)
    w(0x432b)
    w(0x6323)
    a.label('skip')
    jump(0x8C0479D8,'zero')
    a.pool()
    return a.finish()[0]

def repair(boot):
    if len(boot)!=0x3b0000:
        raise ValueError('Unexpected boot length')
    for lo,hi,digest in (
        (0x37970,0x37ab0,'298af4e926d455050c0e00959f44463aa77de01c122301649e8e8fa9bbfc1a07'),
        (0x40834,0x40994,'23106a335891ec0fb0f916d0bec62db052bfc293df84e1a72208ca99256d2f54')):
        if sha256(boot[lo:hi]).hexdigest()!=digest:
            raise ValueError('Native timer or activation code differs')
    site,lo=SITE-BASE,LEASE-BASE
    code=emit()
    if len(code)>LIMIT or any(boot[lo:lo+LIMIT]):
        raise ValueError('Guest presentation lease occupied or too small')
    if boot[site:site+10]!=bytes.fromhex('2f90 ec02 2822 0889 ec03'):
        raise ValueError('Guest timer prologue changed')
    raw=bytearray(boot)
    raw[site:site+10]=struct.pack('<3HI',0xd301,0x432b,0x0009,LEASE)
    raw[lo:lo+len(code)]=code
    return bytes(raw)
