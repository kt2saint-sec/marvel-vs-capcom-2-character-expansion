"""Native idle Start input for 3E,3F,41,43 and 44 in the local roster."""
import struct, hashlib
import terry_program as tp
from terry_adapter import _replace_dat_sections
from rebuild_v10r6 import entry

BASE=0x8c3bd400
CAPACITY=0x0c00
BOOT_HASH='08267c7a53641629a38ae2957fdd38067b70918e906eae6893231f4012a856fb'
PINS={
    '3E':('dc159caadb67c482cf2551b02b81098acefec958ffd7177288e307d0b0e89eed',),
    '3F':('d40e45b21ddeceea82365f9bc3689013a6457658162799ac41b9874999b5eec3','f679559432ef2e69e4662d37d4eb58caed0fdcf2b1bd0dc0941c7089a57bfbd0'),
    '41':('e856249672a1f40f74945377ed51649def449e2aa5b49260487a2a60cdf68b14',),
    '43':('700c996ce033186c01931270b8c480249c7e036feccb6f761157807c25ca0ccb',),
    '44':('178c4c060843e7b9db37108ac3d45ebe09dac8428498cd2414a1e6bd6852134f',)}
ZERO='2f859015d1a26abf1932162974ebf35a9e5b440b5b81a09ab0ba1c0a3a91aac5'
SEQUENCE=((291,5),(292,4),(293,5),(294,6),(295,5),(296,10),(295,13),(294,4),(293,4),(292,4),(291,4))
def sha(raw):return hashlib.sha256(raw).hexdigest()
def zero_resource(raw):
    if sha(raw)!=ZERO:raise ValueError('Expected r8-r10 PL44_DAT')
    h=struct.unpack_from('<16I',raw)
    cpu=bytearray(raw[h[5]:h[6]])
    u32=lambda offset:struct.unpack_from('<I',cpu,offset)[0]
    neutral=u32(u32(0x100))
    if cpu[neutral:neutral+20].hex()!='00000a006d000000800000000000000000008400':
        raise ValueError('Unexpected Zero neutral properties')
    # Preserve the win route, including all original teleport/cosmetic frames.
    # Add a finite, vulnerable glance away and back using only the six body
    # poses. Do not use the win controller, invisibility or teleport frames.
    table=0x100+4*19
    assert u32(table)==0x3f44 and u32(0x3f44)==0x3f48
    at=len(cpu)
    struct.pack_into('<I',cpu,table,at)
    cpu.extend(struct.pack('<8I',*[0x3f48]*7,at+32))
    for sprite,hold in SEQUENCE:
        cell=bytearray(cpu[neutral:neutral+20]);cell[2]=hold
        struct.pack_into('<I',cell,4,sprite);cpu.extend(cell)
    end=len(cpu);cell[2:4]=b'\x01\x80';cpu.extend(cell);cpu.extend(struct.pack('<I',end))
    cpu.extend(bytes(-len(cpu)%32))
    fixed=_replace_dat_sections(raw,{5:bytes(cpu)})
    new=struct.unpack_from('<16I',fixed)
    assert new[:6]==h[:6] and raw[h[6]:]==fixed[new[6]:] and len(fixed)<=0x145000
    return fixed

def compile_code(previous):
    a=tp._SH4Block(BASE-tp.ORIGINAL_LENGTH);w=a.word
    def begin(n):a.begin(n);w(0x2fe6);w(0x4f22);w(0x6e43)
    def get(f):a.field(f);w(0x00ec);w(0x600c)
    def put(f,v):a.field(f);w(0xe200|v);w(0x0e24)
    def call(n,p):a.literal(n,p,3);w(0x430b);w(0x64e3)
    def ret():w(0x4f26);w(11);w(0x6ef6)
    # Each stub keeps the exact previous callback, including bank-relative
    # Geese DAT addresses. No inference from the actor's dynamic live table.
    for k,v in previous:
        for slot,name in ((1,'command'),(8,'actor')):
            a.begin(name+k+v);a.literal('old',previous[k,v][slot],3)
            a.field(1);w(0x004c);w(0x8800|int(k,16));a.if_false('previous')
            a.field(0x55c);w(0x004c);w(0x8800|'ABCDEF'.index(v));a.if_false('previous')
            a.branch(name);a.pool()
    a.begin('previous');w(0x432b);w(9)
    begin('command')
    # Preserve the prior input histories, accepted commands and assist priority.
    w(0x430b);w(0x64e3);w(0x2008);a.if_false('previous_result')
    for off in (0x1d0,0x1f9,0x1a0,0x201):
        get(off);w(0x2008);a.if_false('command_no')
    get(0x255);w(0xe102);w(0x3016);a.if_true('command_no')
    # Edge only. Native button-config taunt can include the LK bit.
    a.field(0x348);w(0x00ed);w(0x600d)
    a.literal('mask',0xffbf,1);w(0x2019);a.literal('start',0x8000,1);w(0x3010);a.if_false('command_no')
    call('pause',0x8c36bcf4);w(0x2008);a.if_false('command_no')
    put(0x1e9,127);put(5,0);put(6,0);put(7,0)
    w(0xe515);call('enter',0x8c0530d8);w(0xe001);ret()
    a.label('command_no');w(0xe000)
    a.label('previous_result');ret();a.pool()
    a.begin('actor')
    for f,v in ((0x1d0,21),(0x1e9,127)):
        a.field(f);w(0x004c);w(0x8800|v);a.if_false('previous')
    w(0x2fe6);w(0x4f22);w(0x6e43)
    get(0x1a0);w(0x2008);a.if_false('return')
    call('pause',0x8c36bcf4);w(0x2008);a.if_false('return')
    get(6);w(0x2008);a.if_false('update')
    w(0xe200)
    for f in (0x19e,0x19f,0x1a1,0x1a7):a.field(f);w(0x0e24)
    a.field(0x1ac);w(0x0e25)
    for f in (0x1c4,0x5c,0x60,0x68,0x6c):a.field(f);w(0x0e26)
    put(6,1);get(1);w(0xe51a);w(0x8844);a.if_false('load');w(0xe513)
    a.label('load');w(0xe607);call('load',tp.ANIMATION_LOAD);a.branch('return');a.pool()
    a.begin('update');get(0x143);w(0xc880);a.if_false('finish')
    call('advance',tp.ANIMATION_ADVANCE);a.branch('return');a.pool()
    a.begin('finish');put(0x1e9,0);call('finish',tp.NORMAL_FINISH)
    a.label('return');ret();a.pool()
    return a.finish()

def changes(files):
    if not __debug__:raise ValueError('Python assertions must be enabled')
    boot=files['1ST_READ.BIN'];offset=BASE-0x8c010000
    if sha(boot)!=BOOT_HASH or boot[offset:offset+CAPACITY]!=bytes(CAPACITY):
        raise ValueError('Unexpected boot or occupied tail in Sougenmu lease')
    previous={}
    for k in PINS:
        if sha(b''.join(files['S_PL'+k+v+'.BIN'] for v in 'ABCDEF')) not in PINS[k]:
            raise ValueError('Wrong parent module set '+k)
        for v in 'ABCDEF':
            previous[k,v]=entry(files['S_PL'+k+v+'.BIN'],v)
    code,labels=compile_code(previous)
    if len(code)>CAPACITY:raise ValueError('Taunt overlay exceeds free boot space '+str(len(code)))
    out={'1ST_READ.BIN':boot[:offset]+code+boot[offset+len(code):],'PL44_DAT.BIN':zero_resource(files['PL44_DAT.BIN'])}
    for (k,v),table in previous.items():
        name='S_PL'+k+v+'.BIN';raw=files[name]
        packed=struct.pack('<28I',*table)
        if raw.count(packed)!=1:raise ValueError('Ambiguous callback table')
        pos=raw.index(packed)
        fixed=bytearray(raw)
        for slot,kind in ((1,'command'),(8,'actor')):
            struct.pack_into('<I',fixed,pos+4*slot,BASE+labels[kind+k+v])
        new=entry(bytes(fixed),v)
        assert [i for i,(a,b)in enumerate(zip(table,new)) if a!=b]==[1,8]
        out[name]=bytes(fixed)
    return out
