"""Snapback for combined R5/R6 Kyo, Iori, Rock using each fighter's own standing heavy.
The installed command calls assist before the old Ryu snap command. Intercept
04, use the real snapback recognizer and dispatch 20 only for the accepted move.
See geese_snap_counter, terry_snapback and roster_snapback in the original tree.
"""
from hashlib import sha256
import struct
import terry_program as tp
import terry_snapback as native
PINS={('3C', 'A'): 'a5f8cb754ee13c535d785486c3bad874b1133a80bcae249e8bd89cd19df8341f',
 ('3C', 'B'): '02e3b7dd23cd5deee6a0dbb4d2023664798839d698e1959bf4c7c2d4f0975014',
 ('3C', 'C'): '182b9ab18b723ac1c03d8ad21f049082978562bd17e704d22c5fae5ad17aba9c',
 ('3C', 'D'): 'eab22afa7e724be84b4085b045bb11552a50af5b5045be858594afb7c1cec7f8',
 ('3C', 'DAT'): 'cec8afa9d8f35d6e23f1cbb51f85f5ce8c5c4e559b500be7edbd9739f94b6f39',
 ('3C', 'E'): 'c199f06e98dc72cab3c85692c6e8c5a576c2873197c59e7a87e3d362e9ab8b4e',
 ('3C', 'F'): 'b9df13263dcfa298ec0dacc40ade3a4cc215a53899ecbd1de133017eb029e1f8',
 ('3D', 'A'): '6ffd8b1cf9fe73c3722fa09cf9d7cc8c1c4f63313ecded5d374f938d311b0646',
 ('3D', 'B'): '63b39f5133488dc678401a24c09213affb8996fd0295166996863c270a8798db',
 ('3D', 'C'): '479b286c73245323b360df845b9cebd6d2be8fc783cb9522f95431ed0019a1fe',
 ('3D', 'D'): '8c4a2b40cc3e174938cce12510e434f58b6886a19b6578604f69b4017c5f62aa',
 ('3D', 'DAT'): '89534d9bede07fd69a176532a89fb1a141c59d7785ddb750418034ee6ee3b2e8',
 ('3D', 'E'): 'd0c41067c4b36c61fa87699906336149b7f16b05c233a89fc005fd86e9a9bae8',
 ('3D', 'F'): 'e16435e6efe599f8fd7c697b65421540d9b2d57a92a9ee1667712cd1cc44e566',
 ('3E', 'A'): 'c224f2eef123f9b1d591d03525aa1f9ebe9f4ffe19823c6c3a8c6f3e210dcb59',
 ('3E', 'B'): 'fbcbbdd03b2b541eb61550b35a3652c469d80bb912ce6ffe5b1e0cbdde9bad2b',
 ('3E', 'C'): 'e38d693d54296adee504ab54794357bb18a196029c09a2bd4f59fd6eaf3aaa78',
 ('3E', 'D'): '71c7f2be0cfc2c8937e799613dfa534c7a04126bd2a2aafddc4f8c4070f958ce',
 ('3E', 'DAT'): '307906b98b155e8b1802590b166cd14daacc302241961010364421462488f2d5',
 ('3E', 'E'): '67dcce17bd0ab5b9f04f005910988d4d44e9d83623802e468103e98224e56903',
 ('3E', 'F'): 'fd7e40713f4ee234d65c08a6740d6fb3210e19bebd3d3f82aeed1f6893ebc0ec'}
META={'3C':72,'3D':94,'3E':94}
def check(raw,k,v):
    if sha256(raw).hexdigest()!=PINS.get((k,v)):raise ValueError(f'Expected R5/R6 {k} {v} input')
def number(data,offset):return struct.unpack_from('<I',data,offset)[0]
def repair_dat(data,k):
    check(data,k,'DAT')
    start=number(data,32)+META[k]*28
    old=data[start:start+28]
    if old!= (bytes(28) if k=='3C' else native.SNAP_METADATA):
        raise ValueError('Unexpected snapback row')
    return data[:start]+native.SNAP_METADATA+data[start+28:]

class Compact(tp._SH4Block):
    """Keep all short jumps local to their code island."""
    def __init__(self,base):
        super().__init__(base-tp.ORIGINAL_LENGTH)
        self.short=[]
        self.segments=[]
    def near(self,op,name):
        self.short.append((len(self.data),op,name))
        self.word(0)
    def yes(self,target):self.near(0x8900,target)
    def no(self,target):self.near(0x8b00,target)
    def island(self,start,name):
        if len(self.data)>start:raise ValueError(f'At {name} {len(self.data):X} exceeds {start:X}')
        self.data.extend(bytes(start-len(self.data)))
        self.first=start
        self.begin(name)
    def end(self,end):
        self.pool()
        if len(self.data)>end:raise ValueError(f'{self.routine}: {len(self.data):X} exceeds {end:X}')
        self.segments.append((self.first,len(self.data)))
    def finish(self):
        for pos,op,name in self.short:
            delta=self.labels[name]-pos-4
            if delta%2 or not -256<=delta<=254:raise ValueError(f'Short jump range to {name} {delta}')
            struct.pack_into('<H',self.data,pos,op|((delta//2)&255))
        return super().finish()

def repair(raw,v,k,dat):
    """Input dat is the original R5/R6 file, before repair_dat."""
    check(raw,k,v)
    patched=repair_dat(dat,k)
    base=tp.load_base(v)|0x80000000
    group,seq=10,(5 if k=='3E' else 4)
    anim=number(patched,20)
    root=number(patched,anim+0x100+group*4)
    stream=number(patched,anim+root+4*seq)
    off=anim+stream
    cells=[]
    for i in range(16):
        cell=patched[off+i*20:off+i*20+20]
        if len(cell)!=20 or not cell[2]:raise ValueError('Invalid fighter animation')
        cells.append(cell)
        if cell[3]&128:break
    if not cells[-1][3]&128 or cells[-1][0] or not any(c[0] for c in cells):
        raise ValueError('Standing HP expected')
    identity=int(k,16)
    metadata=META[k]
    a=Compact(base);w=a.word
    def save():w(0x2fe6);w(0x4f22);w(0x6e43)
    def ret():w(0x4f26);w(11);w(0x6ef6)
    def call(name,address):a.literal(name,address,3);w(0x430b);w(0x64e3)
    def tail(name,address):w(0x64e3);w(0x4f26);a.literal(name,address,3);w(0x432b);w(0x6ef6)
    def get(f):
        if f<=15:w(0x84e0|f)
        else:a.field(f);w(0x00ec)
        w(0x600c)
    def put(f,x):
        if f<=15:w(0xe000|x);w(0x80e0|f)
        else:w(0xe200|x);a.field(f);w(0x0e24)
    def clear():
        w(0xe200)
        for f in (0x141,0x1a1,0x1a7,0x19e,0x19f):a.field(f);w(0x0e24)
        a.field(0x1ac);w(0x0e25)
        a.field(0x1c4);w(0x0e26)
    def sync():
        get(0x140);w(0x2008);w(0xe200)
        a.yes(a.routine+'_inactive');w(0xe200|metadata)
        a.label(a.routine+'_inactive');a.field(0x1a1);w(0x0e24)
    def meter(label):
        a.field(0x40c);w(0x02ee);w(0x2228);a.yes(label)
        w(0x6220);w(0x622c);w(0x2228);a.yes(label)

    # Only the retired command region may change. 0xc6..0xcb are still
    # required by native startup. 0x200..31f contains Iori's Team Hyper fix.
    a.island(0x1c,'command');save()
    get(1);w(0x8800|identity);a.no('fallback')
    get(0x255);w(0xe102);w(0x3016);a.yes('fallback')
    get(0x1d0);w(0x8815);a.yes('fallback');w(0x881d);a.yes('fallback')
    get(0x34a);w(0xc990);w(0x4009);w(0x8824);a.yes('fallback')
    meter('fallback');call('snap',native.NATIVE_COMMAND)
    w(0x600c);w(0x2008);a.yes('fallback')
    put(0x1e9,13);put(5,0);put(6,0);put(7,0)
    w(0xe51d);call('admit',native.SET_ACTION);w(0xe001);ret()
    a.label('fallback');tail('old04',number(raw,0x3510));a.end(0xc6)
    a.island(0xcc,'actor');save()
    for f,x in ((1,identity),(0x1d0,29),(0x1e9,13)):
        get(f);w(0x8800|x);a.no('old_actor')
    get(0x255);w(0xe102);w(0x3016);a.yes('old_actor')
    for f,limit in ((0x1f9,1),(6,1),(7,0)):
        get(f);w(0xe100|limit);w(0x3016);a.yes('bad')
    get(0x1a3);w(0x8801);a.yes('bench');w(0x8802);a.no('bad')
    a.label('bench');get(0x1a0);w(0x2008);a.no('done')
    get(6);w(0x2008);a.if_true('start')
    for f,x in ((0x159,group),(0x158,seq)):
        get(f);w(0x8800|x);a.no('bad')
    get(0x143);w(0xc880);a.no('bad')
    a.field(0x168);w(0x02ee)
    if k=='3E':
        # Rock's external SNKCPU and DAT animation tables give the same
        # sequence different offsets. Follow live group10, sequence5.
        w(0x70c0);w(0x032e);w(0x332c);w(0x5335)
    else:a.literal('stream',stream,3)
    w(0x323c)
    a.field(0x154);w(0x01ee);w(0xe000|(len(cells)-1))
    a.label('loop');w(0x3120);a.yes('advance')
    w(0x7214);w(0x4010);a.no('loop')
    a.label('bad');a.branch('finish')
    a.label('old_actor');tail('old20',number(raw,0x352c))
    a.label('advance');call('adv',tp.ANIMATION_ADVANCE);sync()
    get(0x143);w(0xc880);a.no('bad')
    get(0x1a1);w(0x2008);a.yes('done')
    a.literal('step',0x40555555,2);w(0x425a);w(0xf30d)
    get(0x1d2);w(0x2008);a.yes('facing');w(0xf34d)
    a.label('facing');w(0xe034);w(0xf2e6);w(0xf230);w(0xfe27)
    a.label('done');ret();a.end(0x200)
    a.island(0x320,'start');meter('finish');clear();w(0xe200)
    for f in (0x5c,0x60,0x68,0x6c):a.field(f);w(0x0e26)
    a.field(0x1f9);w(0x0e24)
    a.field(0x41c);w(0xf2e6);w(0xe038);w(0xfe27)
    w(0xe500);call('reset',0x8c035162);call('init',0x8c05218a);call('fx',0x8c05115a)
    a.literal('counter',tp.ATTACK_COUNTER_GLOBAL,3);w(0x6232)
    get(2);w(0x4000);w(0x727c);w(0x012d);w(0x7101);w(0x0215)
    put(6,1);w(0xe500|group);w(0xe600|seq);call('load',tp.ANIMATION_LOAD);sync()
    put(0x141,0)
    w(0x7ff4);a.literal('flash_x',0x41c80000,2);w(0x2f22)
    a.literal('flash_y',0x43250000,2);w(0x1f21);w(0x65f3)
    call('flash',native.NATIVE_FLASH);w(0x7f0c);ret()
    a.label('finish');clear();tail('finish',tp.NORMAL_FINISH);a.end(0x48e)
    code,labels=a.finish()
    result=bytearray(raw)
    for i,j in a.segments:
        for at in range(0,len(raw)-3,2):
            if 0x1c<=at<0x48e:continue
            ptr=number(raw,at)&0x1fffffff
            if (base&0x1fffffff)+i<=ptr<(base&0x1fffffff)+j:
                raise ValueError(f'Pointer at {at:X} to retired code')
        result[i:j]=code[i:j]
    for at,key in ((0x3510,'command'),(0x352c,'actor')):
        struct.pack_into('<I',result,at,base+labels[key])
    return bytes(result)
