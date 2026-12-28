"""Read animation rows in an existing player file."""
import struct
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
