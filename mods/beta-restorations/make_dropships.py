"""Turns the dropship loadout back on for the four GDI missions that still list units for it.

Usage: python -I make_dropships.py <game folder> <output folder>

Writes modified copies of the missions from your own game. They are game data, so do not
share or commit them.
"""
import os,re,sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from mixread import find

if len(sys.argv) != 3:
    sys.exit(__doc__)
game, out = sys.argv[1:]

# This mod's choices: one dropship, ten seconds in, landing at the mission's home waypoint.
# The retail maps give the unit lists and limits only.
DELIVERY = """
[Basic]
StartingDropships=1

[GDI]
Credits=50

[TaskForces]
900=TSDROPTF
[TSDROPTF]
0=1,DSHP
Name=Dropship
Group=-1

[ScriptTypes]
900=TSDROPSC
[TSDROPSC]
Name=Move home and unload
0=3,98
1=8,1

[TeamTypes]
900=TSDROPTM
[TSDROPTM]
Name=Dropship delivery
House=GDI
Max=0
Priority=7
Group=-1
Waypoint=CU
Script=TSDROPSC
TaskForce=TSDROPTF

[Triggers]
TSDROPTR=GDI,<none>,Dropship delivery,0,1,1,1,0

[Events]
TSDROPTR=1,13,0,10

[Actions]
TSDROPTR=1,7,1,TSDROPTM,0,0,0,0,A

[Tags]
TSDROPTG=0,Dropship delivery,TSDROPTR
"""

os.makedirs(out, exist_ok=True)
for name in ('GDI2A.MAP', 'GDI3A.MAP', 'GDI3B.MAP', 'GDI4A.MAP'):
    data = find(game, name)
    if data is None:
        print('not found, skipped', name)
        continue
    mission = data.decode('latin-1')
    if not re.search(r'(?m)^AllowableUnits=', mission):
        print('no unit list, skipped', name)
        continue
    mission = mission.rstrip('\r\n\0') + '\r\n' + DELIVERY.replace('\n', '\r\n')
    with open(os.path.join(out, name), 'wb') as f:
        f.write(mission.encode('latin-1'))
    print('wrote', name)
