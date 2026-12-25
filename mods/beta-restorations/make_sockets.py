"""Builds the socketed GDI radar sprite from your own copy of the game.

Usage: python -I make_sockets.py <game folder> <output folder>

Writes ECACHE99.MIX to the output folder. It holds game art, so do not share or commit it.
"""
import os,struct,sys
from pathlib import Path

if len(sys.argv) != 3:
    sys.exit(__doc__)
game, out = sys.argv[1:]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from mixread import find, mixid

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
    sockets = find(game, 'G%sCOMMMK.SHP' % letter, container)
    stock = find(game, 'G%sRADRMK.SHP' % letter, container)
    finished = find(game, 'G%sRADR.SHP' % letter, 'TEMPERAT.MIX' if letter == 'T' else 'SNOW.MIX')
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
