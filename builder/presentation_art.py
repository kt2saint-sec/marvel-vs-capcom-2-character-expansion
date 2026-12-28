"""Append intact fighter sprite cells without renumbering any native offsets."""
from pathlib import Path
import sys, json, struct
HERE=Path(__file__).resolve().parent
ROOT=HERE.parent/'native'
from rebuild_v10r6 import sha
from terry_adapter import _source_sequence,_replace_dat_sections
import rock_adapter, terry_render, haohmaru, ultra_rugal
from unittest.mock import patch

from rebuild_v10r6 import SOURCE_ROOT as SOURCE
FIGHTERS={'41':(haohmaru,'2B','5d4621f17f46ff856cdee2d63b3f0e31552efc99fc046ed4b4c21d621abde64e'),
          '43':(ultra_rugal,'2E','18d6c55c5026fc11e5f81adac261b0b68471aa2d963471da7751bbc05f5df204')}
def heads(raw):return struct.unpack_from('<%dI'%(struct.unpack_from('<I',raw)[0]//4),raw)
def material(k,dat,source=SOURCE,sequences=(36,44,52)):
    module,ident,pin=FIGHTERS[k]
    if sha(dat)!=pin:raise ValueError('Unexpected PL'+k+'_DAT revision')
    donor=Path(source)/module.SOURCE
    pak,tbl=(module.pinned(donor/x,module.PINS[x])for x in ('PL'+ident+'PAK.BIN','PL'+ident+'_TBL.BIN'))
    routes=module.source_routes(tbl)[0]
    timeline={i:[(int.from_bytes(r[4:6],'little'),r[0])for _,r in _source_sequence(tbl,routes[i])[0]]for i in sequences}
    selected={s for rows in timeline.values() for s,_ in rows if s!=65535}
    _,old=module.parts(dat)
    # Reuse the local project's hash-pinned PAL4 orientation and encoder.
    codec=Path(source)/'third_party/mvc2-skin-studio/tools/gfx1_lzss.py'
    with patch.object(terry_render,'CODEC_PATH',codec):
        add1,add2,cellmap,_,budgets=rock_adapter._graphics(pak,selected)
    def parts(gfx):
        pointers=heads(gfx)
        limits=sorted(set(pointers)|{len(gfx)})
        sizes=dict(zip(limits,limits[1:]))
        return [gfx[a:sizes[a]]for a in pointers]
    def merge(gfx,additions):
        tab=list(heads(gfx));payload=bytearray(gfx[len(tab)*4:])
        shift=len(additions)*4
        tab=[v+shift for v in tab]
        start=4*(len(tab)+len(additions))
        for row in additions:
            tab.append(start+len(payload));payload.extend(row)
        out=struct.pack('<%dI'%len(tab),*tab)+payload
        return out+bytes(-len(out)%32)
    matches={r:i for i,r in enumerate(parts(old[0]))}
    indices=[];extra=[];prior=len(heads(old[0]))
    for r in parts(add1):
        if r not in matches:matches[r]=prior+len(extra);extra.append(r)
        indices.append(matches[r])
    extra2=[];first=len(heads(old[1]))
    for r in parts(add2):
        n=struct.unpack_from('<H',r)[0]
        assert 0<n<=384 and len(r)==2+n*8
        cell=bytearray(r)
        for pos in range(8,len(r),8):
            idx=struct.unpack_from('<H',r,pos)[0]
            struct.pack_into('<H',cell,pos,indices[idx])
        extra2.append(bytes(cell))
    new=_replace_dat_sections(dat,{0:merge(old[0],extra),1:merge(old[1],extra2)})
    _,after=module.parts(new)
    for i in range(2,16):
        if i in old:assert old[i]==after[i]
    for i in (0,1):
        d=len(heads(after[i]))-len(heads(old[i]))
        assert [v-4*d for v in heads(after[i])[:len(heads(old[i]))]]==list(heads(old[i]))
        assert after[i][4*len(heads(after[i])):len(old[i])+4*d]==old[i][4*len(heads(old[i])):]
    mapping={i:first+v for i,v in cellmap.items()}
    assert len(new)<=0x145000 and max(mapping.values())<len(heads(after[1]))
    return new,mapping,timeline

