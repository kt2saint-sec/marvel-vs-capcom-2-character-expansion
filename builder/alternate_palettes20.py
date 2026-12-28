"""Repack the existing guest palette data into six 8-row MVC2 sets."""
import struct,hashlib
EXPECTED={
'3B':'3b57e66e20bced4ed65ce9acf3b5b91567a94ccb5bb21c90deeae5a2928a7eb2',
'3C':'e8b5d86721ccef346c4f8b56de9c95aa945cf9a3c267cbb559a846679210a825',
'3D':'448f253fbdd3299e065446c6a25cfbae1a1539b55552227981c962936c3fedb7',
'3E':'02a104a0c270c3aced217601e1a40bc9adddef465fbe903e116e7007995fde0c',
'3F':'4cc977adf486b404aa104b85dbbfd0e4db5ab32c5dc5568353b6b349e6343cf0',
'40':'495c38352b47c0343dd7753c420bca7adc602a7e65b3d22fcf7e8e709e833e6c',
'41':'9b5c4798240bfa16ab06ef98a9077e5b3b553f40b6f04da653a289f895e7f642',
'43':'e2c02d66cab993fc99d06e441bd1a0c839cebe569e59e310b4e980c528302895',
'44':'ec1147da977fb311a9b1b69a8d591d0b79fdd81fe52d12d22bb2f5da0a3c269f',
}
# Five visually distinct six-row donors per fighter. The native 8-row
# slot also has two spare rows, which retain the default unused padding.
SETS={
 '3B': (3,5,4,6,1), '3C': (7,2,4,3,6),
 '3D': (6,3,7,4,5), '3E': (1,2,4,6,7),
 '3F': (6,4,5,1,2), '40': (7,5,6,4,1),
 '41': (1,3,4,6,5), '43': (7,2,3,6,1)
}
# Zero has a single body scheme. Borrow existing ARGB4444 color ramps
# from these DATs, while preserving his face, highlights, saber and FX.
# Each tuple is the dark-to-light metal ramp and a contrasting hair ramp.
Z_RAMP=(
 ((0x026,0x06b,0x3cf),(0xb71,0xfc2,0xff8)),
 ((0x031,0x082,0x5f6),(0x349,0x77b,0xcce)),
 ((0x930,0xf71,0xff8),(0x455,0x9aa,0xeff)),
 ((0x305,0xb1c,0xd8d),(0x156,0x2bd,0x9ff)),
 ((0x223,0x445,0x789),(0xa10,0xf31,0xff9))
)
def zerobank(body):
    out=[]
    for row,level in enumerate((15,15,12,8,4,12,8,4)):
        for value in body:
            r,g,b=value>>8&15,value>>4&15,value&15
            if 1<=row<=4:
                v=max(r,g,b);r,g,b=v//3,v,v*2//3
            out.append(0 if not value else 0xf000|(r*level//15)<<8|(g*level//15)<<4|b*level//15)
    return struct.pack('<128H',*out)
def banks(k,p,available):
    result=[p[:256]]
    if k=='44':
        default=struct.unpack_from('<16H',p)
        assert zerobank(default)==p[:256]
        for armor,hair in Z_RAMP:
            body=list(default)
            body[2:5]=[0xf000|v for v in armor]
            body[8:11]=[0xf000|v for v in hair]
            assert set(body)<=available, [hex(v) for v in set(body)-available]
            result.append(zerobank(body))
    else:
        for choice in SETS[k]:
            result.append(p[choice*192:choice*192+192]+p[192:256])
    assert len({bank[:32] for bank in result})==6 and all(len(b)==256 for b in result)
    return b''.join(result)
def changes(files):
    palettes={}
    for k,expected in EXPECTED.items():
        d=files[f'PL{k}_DAT.BIN'];start,end=struct.unpack_from('<2I',d,8)
        p=d[start:start+1536]
        if start+1536>end or hashlib.sha256(p).hexdigest()!=expected:
            raise ValueError('Unexpected palette prefix for PL'+k)
        palettes[k]=p
    available={v for p in palettes.values()for v in struct.unpack('<768H',p)}
    result={}
    for k,p in palettes.items():
        name=f'PL{k}_DAT.BIN';d=files[name];start=struct.unpack_from('<I',d,8)[0]
        out=d[:start]+banks(k,p,available)+d[start+1536:]
        assert d[:start+256]==out[:start+256] and d[start+1536:]==out[start+1536:]
        result[name]=out
    return result
