"""Builds the socketed GDI radar sprite from your own copy of the game.

Usage: python -I make_sockets.py <game folder> <output folder>

Writes ECACHE99.MIX to the output folder. It holds game art, so do not share or commit it.
"""
import base64,os,re,struct,sys,zlib
from pathlib import Path

if len(sys.argv) != 3:
    sys.exit(__doc__)
game, out = sys.argv[1:]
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

def archives():
    for name in sorted(os.listdir(game)):
        if name.lower().endswith('.mix') and not name.lower().startswith(('movies','scores','maps','ecache99')):
            f = open(os.path.join(game, name), 'rb')
            try:
                yield name, f, entries(f, 0)
            except struct.error:
                continue

def find(container, wanted):
    """Returns the first copy of a file inside the named inner archive."""
    for _, f, top in archives():
        if mixid(container) not in top:
            continue
        inner = entries(f, top[mixid(container)][0])
        if mixid(wanted) in inner:
            offset, size = inner[mixid(wanted)]
            f.seek(offset)
            return f.read(size)
    return None

def read_frames(data):
    _, width, height, count = struct.unpack_from('<4H', data)
    frames = []
    for i in range(count):
        x, y, w, h, flags, color, reserved, start = struct.unpack_from('<4H4I', data, 8 + i * 24)
        pixels = bytearray(width * height)
        p = start
        for row in range(h if start else 0):
            if flags & 2:
                end = p + struct.unpack_from('<H', data, p)[0]
                p += 2
                line = bytearray()
                while p < end:
                    value = data[p]
                    p += 1
                    if value:
                        line.append(value)
                    else:
                        line += bytes(data[p])
                        p += 1
            else:
                line = data[p:p + w]
                p += w
            at = (y + row) * width + x
            pixels[at:at + w] = line[:w].ljust(w, b'\0')
        frames.append((pixels, color))
    return width, height, frames

def write_shape(width, height, frames):
    header = bytearray(struct.pack('<4H', 0, width, height, len(frames)))
    body = bytearray()
    base = 8 + 24 * len(frames)
    for pixels, color in frames:
        used = [(i % width, i // width) for i, v in enumerate(pixels) if v]
        if not used:
            header += struct.pack('<4H4I', 0, 0, 0, 0, 0, color, 0, 0)
            continue
        x0 = min(x for x, _ in used)
        y0 = min(y for _, y in used)
        w = max(x for x, _ in used) - x0 + 1
        h = max(y for _, y in used) - y0 + 1
        header += struct.pack('<4H4I', x0, y0, w, h, 1, color, 0, base + len(body))
        for y in range(y0, y0 + h):
            body += pixels[y * width + x0:y * width + x0 + w]
    return bytes(header + body)

def socketed(container, letter):
    """Copies the two sockets from the construction art onto the finished radar."""
    sockets = find(container, 'G%sCOMMMK.SHP' % letter)
    stock = find(container, 'G%sRADRMK.SHP' % letter)
    finished = find('TEMPERAT.MIX' if letter == 'T' else 'SNOW.MIX', 'G%sRADR.SHP' % letter)
    if not (sockets and stock and finished):
        return None
    with_sockets = read_frames(sockets)[2][19][0]
    without = read_frames(stock)[2][19][0]
    changed = [i for i in range(len(without)) if with_sockets[i] != without[i]]
    width, height, frames = read_frames(finished)
    for pixels, _ in frames[:2]:
        for i in changed:
            pixels[i] = with_sockets[i]
    return write_shape(width, height, frames)

files = {}
for container, letter, name in (('ISOTEMP.MIX', 'T', 'GTCOMM.SHP'), ('ISOSNOW.MIX', 'A', 'GACOMM.SHP')):
    shape = socketed(container, letter)
    if shape:
        files[name] = shape
        print('built', name)
    else:
        print('not found, skipped', name)
if not files:
    sys.exit('No radar art found in ' + game)

index = bytearray()
body = bytearray()
signed = lambda v: v - (1 << 32) if v >= 1 << 31 else v
for name in sorted(files, key=lambda n: signed(mixid(n))):
    index += struct.pack('<3I', mixid(name), len(body), len(files[name]))
    body += files[name]
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, 'ECACHE99.MIX'), 'wb') as f:
    f.write(struct.pack('<HI', len(files), len(body)) + index + body)
print('wrote', os.path.join(out, 'ECACHE99.MIX'))
