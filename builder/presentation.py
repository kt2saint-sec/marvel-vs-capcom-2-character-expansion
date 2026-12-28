"""Native group 18/0 introductions and group 26/0..7 presentation.

Calls the same source readers as the original local mod.  No art is embedded.
Ryu-derived native requests may still select the existing victory banks.  Rock
uses its own external SNKCPU table and Geese's group 19 belongs to receiving.
"""
from read_present import *
import presentation_art
import terry_program as tp
from rebuild_v10r6 import entry
from hashlib import sha256
INTRO={'3B':(80,), '3C':(80,81), '3D':(80,81), '3E':(81,82), '3F':(80,), '40':(80,), '41':(80,), '43':(80,81)}
ADD=('3E','3F','41','43')
def put(data,at,val):struct.pack_into('<I',data,at,val)
def fit(timeline,ticks):
    # Preserve every original pose and relative timing. An end hold in the
    # source is explicit and must not consume the entire pre-fight camera.
    weights=[min(32,max(1,d)) for s,d in timeline]
    total=sum(weights)
    targets=[0]
    for i in range(1,len(weights)):
        targets.append(min(ticks-(len(weights)-i),max(targets[-1]+1, round(sum(weights[:i])*ticks/total))))
    targets.append(ticks)
    return [(s,targets[i+1]-targets[i]) for i,(s,d)in enumerate(timeline)]
def revised(k,d):
    external=k=='3E'
    chosen=INTRO[k]
    timeline=source(k)
    if k in ('41','43'):
        keys=(*chosen,36,44,*((82,)if k=='41'else ()))
        d,mapping,t=presentation_art.material(k,d,source=root,sequences=keys)
        assert all(t[n]==timeline[n]for n in keys)
        convert=mapping.__getitem__
    else:convert=lambda x:x
    ceiling=993 if external else u32(d,u32(d,4))//4
    start=0 if external else u32(d,20)
    a=bytearray(d[start:])
    _,idle=seq(a,0,0)
    assert idle and not idle[0][0]
    base=int.from_bytes(idle[0][18:20],'little')
    assert 0<=base<8192
    row=bytearray(20)
    row[8]=idle[0][8]
    struct.pack_into('<H',row,18,base)
    prior=len(a)
    def add(seqids,mode):
        frames=[pair for s in seqids for pair in timeline[s]]
        if mode=='intro':frames=fit(frames,115)
        at=len(a)
        for src,delay in frames:
            sprite=convert(src)
            assert 0<=sprite<ceiling,(k,src,sprite,ceiling)
            row[2:4]=bytes((min(delay,60),0));put(row,4,sprite)
            assert row[2]>0 and row[0:2]==bytes(2)
            a.extend(row)
        last=len(a);row[2:4]=bytes((1,128));a.extend(row);a.extend(struct.pack('<I',last))
        return at
    table=u32(a,0x148)
    assert table>=0x100 and u32(a,table)
    put(a,table,add(chosen,'intro'))
    allowed={table,table+1,table+2,table+3}
    if k in ADD:
        assert u32(a,0x168)==0
        table26=len(a);a.extend(bytes(32))
        put(a,0x168,table26)
        allowed|=set(range(0x168,0x16c))
        win=add((44,),'win')
        two=add((45,),'win') if k in ('3E','3F')else win
        taunt=add((36,82)if k=='41'else(36,),'taunt')
        # Ryu resolves a random win variant. Keep the native timeout outcomes
        # neutral, distinct from the victory and the actor's receiving group.
        neutral=u32(a,u32(a,0x100))
        for index,at in enumerate((win,two,win,two,neutral,neutral,win,taunt)):put(a,table26+index*4,at)
    total=start+len(a)
    a.extend(bytes(-total%32))
    assert {i for i,(old,new) in enumerate(zip(d[start:],a))if old!=new}<=allowed
    assert len(a)+start<=(0x29000 if external else 0x145000)
    for g,s in ([(18,0)]+([(26,n)for n in [0,1,2,3,6,7]]if k in ADD else [])):
        at,rows=seq(a,g,s)
        assert at>=prior and rows
        assert all(not row[0]and not row[1] and not any(row[9:18]) and u32(row,4)<ceiling and row[2]for row in rows)
        assert rows[-1][3]==128 and u32(a,at+20*len(rows))==at+20*(len(rows)-1)
        if g==18:assert sum(row[2]for row in rows)==116
    return d[:start]+bytes(a)
def key(k):return 'SNKCPU.BIN' if k=='3E' else 'PL'+k+'_DAT.BIN'
ACT=0x8c3be800
def scene():
    """Direct round-only sequence playback. Same native callers as Zero,
    avoid Sakura/Dhalsim presentation event spawners and foreign FX."""
    a=tp._SH4Block(ACT-tp.ORIGINAL_LENGTH);w=a.word
    def get(i):a.field(i);w(0x00ec);w(0x600c)
    def put8(i,v):a.field(i);w(0xe200|v);w(0x0e24)
    def call(tag,addr):a.literal(tag,addr,3);w(0x430b);w(0x64e3)
    for entry_id,group in (('intro',18),('win',26)):
        end=entry_id+'_done'
        a.begin(entry_id)
        for op in (0x2fe6,0x4f22,0x6e43):w(op)
        get(1);w(0x8841);a.if_true(entry_id+'_own');w(0x8843);a.if_false(end)
        a.label(entry_id+'_own');get(0x55c);w(0xe105);w(0x3016);a.if_true(end)
        call('pause',0x8c36bcf4);w(0x2008);a.if_false(end)
        if group==26:
            call('completion',0x8c046c8a);w(0x2008);a.if_false('clear_win')
        get(6);w(0x8800);a.if_false(entry_id+'_advance')
        if group==18:
            a.literal('phase',0x8c2895f0,2);w(0x6020);w(0x600c);w(0xe102);w(0x3012);a.if_true('begin_intro')
            put8(0x12c,0);a.branch(end)
            a.label('begin_intro');put8(5,0)
        put8(0x12c,1);put8(6,1);w(0xe200)
        for i in (0x19e,0x19f,0x1a1,0x1a7):a.field(i);w(0x0e24)
        a.field(0x1ac);w(0x0e25)
        for i in (0x1c4,0x5c,0x60,0x68,0x6c):a.field(i);w(0x0e26)
        a.field(0x41c);w(0x02ee);a.field(0x38);w(0x0e26)
        w(0xe500|group);w(0xe600);call('load',tp.ANIMATION_LOAD);a.branch(end)
        a.label(entry_id+'_advance');w(0x8801);a.if_false(end)
        get(0x159);w(0x8800|group);a.if_false(end)
        call('advance',tp.ANIMATION_ADVANCE);get(0x143);w(0xc880);a.if_true(end)
        put8(6,2)
        if group==18:put8(5,1)
        else:
            a.branch(end);a.label('clear_win');put8(0x12c,1);call('release',tp.NORMAL_FINISH)
        a.label(end);w(0x4f26);w(11);w(0x6ef6);a.pool()
    return a.finish()
def present(files):
    out={key(k):revised(k,files[key(k)])for k in INTRO}
    b=bytearray(files['1ST_READ.BIN'])
    assert u32(b,0x34bc54)==len(files['SNKCPU.BIN'])==51168
    assert u32(b,0x34bc58)==u32(b,0x34bc4c)==0x8c3c1000
    put(b,0x34bc54,len(out['SNKCPU.BIN']))
    at=ACT-0x8c010000
    code,labels=scene()
    assert len(code)<=0x400 and not any(b[at:at+0x400])
    b[at:at+len(code)]=code
    out['1ST_READ.BIN']=bytes(b)
    for k in ADD:
        for v in 'ABCDEF':
            n=f'S_PL{k}{v}.BIN'
            before=files[n];m=bytearray(before)
            old=entry(before,v)
            if k in ('3E','3F'):
                assert m[0x1484:0x1486]==bytes.fromhex('13e5')
                assert old[7]==tp.load_base(v)+0x144e
                m[0x1484]=26
                assert old==entry(bytes(m),v)
            else:
                base={'41':0x5134,'43':0x3e40}[k]
                assert m[base:base+112]==struct.pack('<28I',*old)
                put(m,base+0x18,ACT+labels['intro'])
                put(m,base+0x1c,ACT+labels['win'])
                assert [i for i,(x,y)in enumerate(zip(old,entry(bytes(m),v)))if x!=y]==[6,7]
            out[n]=bytes(m)
    return out
