"""Reads files out of the game's mix archives, using the key and cipher tables in code/."""
import base64,os,re,struct,zlib
from pathlib import Path

repo = str(Path(__file__).resolve().parents[2])

src=open(repo+'/code/blowfish.cpp',encoding='latin1').read()
def table(n):
    body=src[src.index(n):]; body=body[body.index('=')+1:body.index('};')]
    return [int(x,16) for x in re.findall(r'0x[0-9a-fA-F]+',body)]
P0=table('BlowfishEngine::P_Init'); S0=table('BlowfishEngine::S_Init'); assert len(P0)==18 and len(S0)==1024
class BF:
    def __init__(s,key):
        s.P=list(P0); s.S=[S0[i*256:(i+1)*256] for i in range(4)]
        for i in range(18):
            v=0
            for j in range(4): v=(v<<8|key[(i*4+j)%len(key)])&0xffffffff
            s.P[i]^=v
        l=r=0
        for box in [s.P]+s.S:
            for i in range(0,len(box),2):
                l,r=s.block(l,r,s.P); box[i],box[i+1]=l,r
    def F(s,x):
        a,b,c,d=s.S
        return (((a[x>>24]+b[x>>16&255])^c[x>>8&255])+d[x&255])&0xffffffff
    def block(s,l,r,P):
        for i in range(16):
            l^=P[i]; r^=s.F(l); l,r=r,l
        l^=P[16]; r^=P[17]; return r,l
    def dec(s,data):
        P=s.P[::-1]; o=bytearray()
        for i in range(0,len(data),8):
            o+=struct.pack('>2I',*s.block(*struct.unpack_from('>2I',data,i),P))
        return bytes(o)
pk=open(repo+'/code/_pk.cpp',encoding='latin1').read()
pk=pk[pk.rindex('char const Keys'):]
b64=re.search(r'"1=([A-Za-z0-9+/=]+)',pk).group(1); der=base64.b64decode(b64)
assert der[0]==2
mod=int.from_bytes(der[2:2+der[1]],'big')
def mixid(n):
    n=n.upper().encode()
    if len(n)&3:
        a=len(n)&~3; n+=bytes([len(n)-a]); n+=bytes([n[a-0]])*((4-len(n)%4)%4)
    return zlib.crc32(n)
def entries(f,base):
    f.seek(base); first,flags=struct.unpack('<HH',f.read(4))
    if first:
        f.seek(base); count,size=struct.unpack('<HI',f.read(6)); idx=f.read(count*12); start=base+6+count*12
    elif flags&2:
        enc=f.read(80); plain=b''
        for i in (0,40):
            v=pow(int.from_bytes(enc[i:i+40],'little'),65537,mod); plain+=v.to_bytes(40,'little')[:39]
        bf=BF(plain[:56]); head=bf.dec(f.read(8)); count,size=struct.unpack_from('<HI',head)
        need=(6+count*12+7)//8*8; head+=bf.dec(f.read(need-8)); idx=head[6:6+count*12]; start=base+4+80+need
    else:
        count,size=struct.unpack('<HI',f.read(6)); idx=f.read(count*12); start=base+10+count*12
    return {i:(start+o,s) for i,o,s in struct.iter_unpack('<3I',idx)}

def archives(game):
    for name in sorted(os.listdir(game)):
        if name.lower().endswith('.mix') and not name.lower().startswith(('movies', 'scores', 'ecache99')):
            f = open(os.path.join(game, name), 'rb')
            try:
                yield name, f, entries(f, 0)
            except struct.error:
                continue

def find(game, wanted, container=None):
    """Returns the first copy of a file, searching the named inner archive or every archive."""
    for _, f, top in archives(game):
        if container:
            inners = [mixid(container)] if mixid(container) in top else []
        else:
            if mixid(wanted) in top:
                offset, size = top[mixid(wanted)]
                f.seek(offset)
                return f.read(size)
            inners = [k for k, (_, size) in top.items() if size > 100000]
        for key in inners:
            try:
                inner = entries(f, top[key][0])
            except struct.error:
                continue
            if mixid(wanted) in inner:
                offset, size = inner[mixid(wanted)]
                f.seek(offset)
                return f.read(size)
    return None
