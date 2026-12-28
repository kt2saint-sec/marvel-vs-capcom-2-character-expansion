"""Correct jump/fall presentation. All changes use existing non-attacking group 1 cells."""
import hashlib, struct
from read_present import u32,seq,anim
# Pin all movement streams including their exact positions, aliasing and loop words.
PINS={
 '3B':'d225eb789ae6b27b9e6a1e3e375a2c7a8dab0786f0f9346cf2c70b43e41275f2',
 '3C':'54a66d1bf68c7d0381dab0e6eb4d33cec09f7ee45f3808949e3d04c9c7657b05',
 '3D':'3d60ac45e66e02f62518865a7e3612af1a357405c96f17038b4475545cd06d1d',
 '3E':'86fed78e64850c20d8fe542a4b3c2f982cf7e639ec4ac8a34b9695a47dbcd586',
 '3F':'c7a66212e77cc3eaf99fbe625461c36fe676a840e769a028cce219ab76d80d9e',
 '40':'56e575034a487651122790caae1abffc5578c2ef95ce115584f6454331d0c3dd',
 '41':'a23fcf5adb4aabb8a67edc26972df138558b6fb7bcab758c645853590f33ad81',
 '43':'2f23de488e0a583cb6843cc00a07b5f39e6c5acf6b6346d63c0c168f37834bd1',
 '44':'96012ff0a27ac4b7d38c5d201a4fa403fc24f0a73f8d89a9c34b70769091be11',
}
def streams(a):
    return [seq(a,1,n) for n in range(12)]
def fingerprint(a):
    z=b''.join(struct.pack('<I',offset)+a[offset:offset+20*len(rows)+4] for offset,rows in streams(a))
    return hashlib.sha256(z).hexdigest()
def repair(raw,k):
    base=0 if k=='3E' else u32(raw,20)
    a=raw if k=='3E' else anim(raw)
    if fingerprint(a)!=PINS[k]: raise ValueError('Unexpected jump stream '+k)
    if k=='44': return raw  # UMvC3 directional jumps and distinct recovery art are already correct
    out=bytearray(raw)
    seen=set()
    for n,(start,rows) in enumerate(streams(a)):
        if start in seen or n in (3,4,5) or (k=='3B' and n==10): continue
        seen.add(start)
        dt=base+start
        last=start+20*(len(rows)-1)
        assert all(r[0]==0 for r in rows) and rows[-1][3]==128
        def sprite(index,value):
            struct.pack_into('<I',out,dt+20*(index%len(rows))+4,value)
        # source common 18..20. Use local palette/tile indexing for 41 and 43.
        fall={'3B':(194,195),'3C':(407,408) if n%3==1 else (398,397),
              '3D':(257,259),'3E':(392,394),'3F':(203,204),'40':(103,104),
              '41':(89,90),'43':(175,173) if n%3==1 else (173,174)}[k]
        if n>=9:
            assert len(rows)==2
            sprite(0,fall[0]);sprite(1,fall[1])
            struct.pack_into('<I',out,base+last+20,last)
            continue
        # An 8x4-tick roll completed before the vertical apex. Keep the four
        # startup ticks, then span the rising and falling parts of the actual arc.
        if 6<=n<=8:
            assert len(rows)==9 and all(r[2]==4 for r in rows)
            for i,duration in enumerate((8,9,10,11,11,10,9,8),1):
                out[dt+20*i+2]=duration
        if k in ('41','43'):
            assert rows[0][1]==0 and rows[0][2]==4
            out[dt+1]=1  # takeoff waits for startup to finish
        if k in ('3C','3D','40'):
            sprite(-1,fall[1])  # do not revert to a retracted apex after extending the legs
            if k=='40' or (k=='3C' and n not in (1,2,8)): sprite(-2,fall[0])
        if k=='3E':
            # External relocation left four stale branch words. Cue the crouch on
            # the ground, then first airborne art with its existing air pattern.
            assert u32(a,last+20) in (0x9b4,0x9cc)
            assert rows[1][-2:]==b'\x00\x00' and rows[2][-2:]==b'A\x00'
            sprite(0,396);sprite(1,385)
            out[dt+38:dt+40]=rows[2][-2:]
            if u32(rows[2],4)==385: sprite(2,386)
            sprite(-1,394)
            struct.pack_into('<I',out,base+last+20,last)
    return bytes(out)
def changes(files):
    changed={}
    for k in PINS:
        name='SNKCPU.BIN' if k=='3E' else 'PL'+k+'_DAT.BIN'
        raw=files[name];result=repair(raw,k)
        assert len(raw)==len(result) and (raw==result)==(k=='44')
        if raw!=result: changed[name]=result
    return changed
