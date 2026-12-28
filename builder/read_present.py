import repair_roster7 as r
from pathlib import Path
import struct
import terry_adapter as t
from rebuild_v10r6 import SOURCE_ROOT as root
char={'3B':'terry','3C':'kyo','3D':'iori','3E':'rock','3F':'geese','40':'joe','41':'haohmaru','43':'ultra-rugal','44':'zero'}
def u32(data,n):return struct.unpack_from('<I',data,n)[0]
def anim(d):return d[u32(d,20):u32(d,24)]
def seq(a,g,s):
    t=u32(a,0x100+g*4)
    if not t:return (0,[])
    start=u32(a,t+4*s)
    if not start or start+20>len(a):return (0,[])
    rows=[]
    for at in range(start,min(start+20*256,len(a)-19),20):
        raw=a[at:at+20]
        rows.append(raw)
        if raw[3]&128:break
    else:return (0,[])
    return start,rows
def source(k):
    name=char[k]
    if name=='zero':return None
    choices=sorted((root/'local/characters'/(name+'-cvs2')).rglob('PL*_TBL.BIN'))
    d=choices[0].read_bytes()
    head=u32(d,u32(d,0))
    src={}
    for s in range(88):
        at=u32(d,head+4*s)
        if not at:break
        rows,mode,b=t._source_sequence(d,at)
        src[s]=[(u32(b,4)&65535,b[0])for _,b in rows]
    return src
