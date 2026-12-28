"""R10 Joe Hurricane Tiger and Geese Raging Storm ground combo corrections.
Use the existing Jaeiken/Rock native ground-hit policy for intermediate hits.
No damage, hitbox, timing, meter, block pushback or airborne reaction overrides.
"""
import struct
from hashlib import sha256
import terry_program as tp
PINS={('3F', 'A'): '2a05d2035ff01ee2453bc239fce1286b716d0b2f6d73c7af452c14e7372fea96',
 ('3F', 'B'): '317b6ec7d553316c1922f70f5d2278e6f2af332d8ee047bb8ece167d7d8c64d1',
 ('3F', 'C'): '737d2b8e84f5130c7cd6fad2396f6374a8f4be5be4288d98065662a2203044a8',
 ('3F', 'D'): '979909e7383d3bd4829784e66a460cb997f6bc916ec70a5de57aedc0185f927b',
 ('3F', 'DAT'): '83e3987368debf2f957e1c87f1caf197ed0ccb3ac3fcb004cd9e675dbda380f5',
 ('3F', 'E'): '36a905c3252766236fc88b0849d095b5d1385482192d95f914e0e1dc8c30703e',
 ('3F', 'F'): '005a386aba1d80cf58428f2f40bc19eec3f5e6644f7bc2283379d6ad77d0b1f6',
 ('40', 'A'): '199f3706bd87cbd6237fe6710a8af6765291c93c1f371224668016df8443f97b',
 ('40', 'B'): 'ca91850285cab7d72eb2f5965e4b8d66c29194d2a95131f6138f889ec10fc595',
 ('40', 'C'): '1bc4d94258a7fe609a2d559a7d24b32e5b1cfbfa024e5aef5c2d10f5e330c707',
 ('40', 'D'): '244c87c93fb446e0fa07dd829d52362e3c0599f0015b945be4c7ae4fd3740b90',
 ('40', 'DAT'): '40c1a857c5379063934d8bb9c107f4c2db2a47bf4713dccd60507afd658c92a4',
 ('40', 'E'): '181f8ce25e10e5442d9425a84f5b123fd3dd8a1abcf4bdb39682409bacdb5727',
 ('40', 'F'): '84d0fdd86a87e0a9c5ea973c6f0e7129e9eb1255ac37dc06e12d23d783b995e3'}
def check(k,v,data):
    if PINS.get((k,v))!=sha256(data).hexdigest():
        raise ValueError(f'Expected R10 {k} {v} input')
def repair_dat(dat,k='40'):
    check(k,'DAT',dat)
    if k!='40':return dat
    out=bytearray(dat)
    meta=struct.unpack_from('<I',dat,32)[0]
    # Punch records erroneously use reaction 1, launching the grounded target.
    # Clear only that low bit. Damage, guard, scale, and all kick records stay.
    for ident in range(65,69):
        p=meta+ident*28
        if dat[p:p+3]!=bytes((2,1,16)):raise ValueError('Punch record differs')
        out[p+1]=0
    return bytes(out)
def repair(raw,v,k):
    check(k,v,raw)
    lo=0x320
    hi=0x48e
    origin=tp.load_base(v)|0x80000000
    a=tp._SH4Block(origin+lo-tp.ORIGINAL_LENGTH)
    w=a.word
    def get(off):
        a.field(off);w(0x00ec);w(0x600c)
    def check_actor(off,n):
        get(off);w(0x8800|n);a.if_false('prev')
    a.begin('hold')
    w(0x2fe6);w(0x2f86);w(0x6e43)
    check_actor(1,int(k,16))
    check_actor(0x1d0,29)
    check_actor(0x1e9,3 if k=='3F' else 4)
    get(0x19e);w(0xc880);a.if_true('prev');w(0xc810);a.if_false('prev')
    if k=='40':
        get(0x1a1);w(0xe141);w(0x3013);a.if_false('prev')
        w(0xe144);w(0x3016);a.if_true('prev')
    else:
        check_actor(7,4)
        get(0x1a5);w(0xe101);w(0x3016);a.if_false('prev')
    a.field(0x20c);w(0x08ee)
    a.literal('p0',0x8c268340,1);w(0x3813);a.if_false('prev')
    a.literal('end',0x8c26a518,1);w(0x3812);a.if_true('prev')
    a.field(0x1d0);w(0x008c);w(0x8820);a.if_false('prev')
    a.field(0x1f9);w(0x008c);w(0x8802);a.if_true('prev')
    a.field(0x1b8);w(0x008e);w(0x30e0);a.if_false('prev')
    a.literal('no_push','no_push',2);a.field(0x214);w(0x0826)
    a.label('prev');a.literal('prev',struct.unpack_from('<I',raw,0x352c)[0],3)
    w(0x68f6);w(0x432b);w(0x6ef6);a.pool()
    a.label('no_push');a.data.extend(b'\xff'*4)
    code,labels=a.finish()
    if len(code)>hi-lo:raise ValueError('Prefix overlap')
    for at in range(0,len(raw)-3,2):
        if 0x1c<=at<0x48e:continue
        ptr=struct.unpack_from('<I',raw,at)[0]&0x1fffffff
        if (origin&0x1fffffff)+lo<=ptr<(origin&0x1fffffff)+lo+len(code):
            raise ValueError(f'Live pointer at {at:X}')
    out=bytearray(raw)
    out[lo:lo+len(code)]=code
    struct.pack_into('<I',out,0x352c,origin+lo)
    return bytes(out)
