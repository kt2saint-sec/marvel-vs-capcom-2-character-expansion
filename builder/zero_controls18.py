"""MvC2 button routing in the supplied PL44 programs, six placements.

Keep native parser caches, cancel gates, hit IDs, timing and entry points.
Add two classifiers after the last live command and before private storage.
No outside animation, data table or shared engine changes.
"""
import hashlib, struct
import terry_program as tp

VARIANTS='ABCDEF'
HASH='bd4f88900ee5395542b907cf6b9ec6681e6c4a02a9a00c36a495a3d175c8abdc'
START=0x6d80
END=0x6f80
def routing(base):
    a=tp._SH4Block(base+START-tp.ORIGINAL_LENGTH);w=a.word
    def get(f):a.field(f);w(0x00ec);w(0x600c)
    def return_to(label,off):a.literal(label,base+off,3);w(0x432b);w(9)
    # At +40ca r8 = 3 * posture + native strength; r2 = strength.
    # Preserve direct, dash-cancel, chain, air and directional admission.
    a.begin('normal')
    w(0x6023);w(0x8802);a.if_true('heavy')
    w(0x2008);a.if_false('picked') # retain a chained medium
    get(0x1fe);w(0x380c)           # neutral LK uses own M sequence
    a.branch('picked')
    a.label('heavy');get(0x1fe);w(0x8801);a.if_true('kick')
    get(0x1f9);w(0x8801);a.if_true('launch')
    w(0x8802);a.if_true('air_punch')
    a.field(0x1fa);w(0x01ed);a.field(0xc00,2);w(0x2129);a.field(0x800,2)
    w(0x3120);a.if_false('picked');w(0xe80c);a.branch('picked') # 6HP
    a.label('air_punch')
    a.field(0x1fa);w(0x01ed);a.field(0x1000,2);w(0x2128);a.if_true('picked')
    w(0xe80b);a.branch('picked') # air down HP
    a.label('kick');get(0x1f9);w(0x8801);a.if_true('picked') # 2HK = 2H
    w(0x8802);a.if_false('launch');w(0xe80a);a.branch('picked') # j.HK
    a.label('launch');w(0xe809) # 2HP or standing HK
    a.label('picked');return_to('load',0x4134);a.pool()
    # At +5d14 R1 = native back-motion button set. 214P upward,
    # 214LK short/down, 214HK long/forward. Prior code chooses posture.
    a.begin('qcb');a.field(0x300,2);w(0x2128);w(0xe802);a.if_false('shift')
    w(0xe220);w(0x2128);w(0xe801);a.if_false('shift');w(0xe800)
    a.label('shift');return_to('next_shift',0x5d2e);a.pool()
    # At +5d50 R1 = forward-motion buttons. HP always heavy.
    # Ground LP weak, K medium. Air LP steep dive, K feint.
    a.begin('qcf');a.field(0x100,2);w(0x2128);w(0xe802);a.if_false('projectile')
    get(0x1f9);w(0x8802);a.if_true('air_cast')
    w(0xe260);a.branch('choose') # any kick
    a.label('air_cast');a.field(0x200,2) # LP
    a.label('choose');w(0x2128);w(0xe801);a.if_false('projectile');w(0xe800)
    a.label('projectile');return_to('next_cast',0x5dba);a.pool()
    return a.finish()

def patch(mod,slot):
    if len(mod)!=0x8000 or mod[START:END]!=bytes(END-START):
        raise ValueError('Unexpected PL44 size or occupied module tail')
    base=0x8ce30000+0x8000*slot
    code,labels=routing(base)
    assert START+len(code)<=END
    out=bytearray(mod);out[START:START+len(code)]=code
    def word(at,old,new):
        if struct.unpack_from('<H',out,at)[0]!=old:raise ValueError(f'Bad PL44 word at {at:X}')
        struct.pack_into('<H',out,at,new)
    for off,name,first in ((0x40ca,'normal',0x6023),(0x5d14,'qcb',0x9285),(0x5d50,'qcf',0x9267)):
        if struct.unpack_from('<H',out,off)[0]!=first:raise ValueError('Unexpected input branch')
        a=tp._SH4Block(base+off-tp.ORIGINAL_LENGTH)
        a.begin(name);a.literal('entry',base+START+labels[name],3);a.word(0x432b);a.word(9);a.pool()
        call,_=a.finish()
        assert len(call)<=12
        out[off:off+len(call)]=call
    # 2HK now owns 2H. Make it terminal so HK cannot cancel into itself.
    word(0x44b0+4*5+2,0x2ff,0xffff)
    # Both buttons in each family accepted in all six posture/motion rows.
    for off in range(0x5fb2,0x6003,16):word(off,0x340,0x360)
    # 623P light/heavy, 623K middle. No other parser cache changed.
    word(0x5c58,0xe240,0xe260)
    # Native charge ingress, all equivalent frame callbacks and live release.
    for off in (0x4756,0x510a,0x5b3a,0x600c,0x6016):word(off,0x340,0x300)
    # Genmu Zero: native two kicks at both detection and mask check.
    # These are the final Sougenmu-aware regular and incoming DHC handlers.
    for off in (0x6846,0x6cda):word(off,0x220,0x60)
    return bytes(out)

def changes(files):
    if not __debug__:raise ValueError('Run with assertions enabled')
    keys=['S_PL44'+v+'.BIN' for v in VARIANTS]
    if hashlib.sha256(b''.join(files[k] for k in keys)).hexdigest()!=HASH:
        raise ValueError('Expected six PL44 r16 parent programs')
    return {k:patch(files[k],slot) for slot,k in enumerate(keys)}
