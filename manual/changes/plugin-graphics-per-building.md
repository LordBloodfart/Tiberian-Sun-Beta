---
title: Keep each building's own plug-in graphics
category: fix
release: 0.3.0
targets:
- type: key
  id: PowersUpBuilding
  effect: changed
credit:
- LordBloodfart
---

Two buildings of one type with different plug-ins in the same socket each keep their own plug-in graphic. Before, the last plug-in installed set the graphic for every building of that type, which showed when an animation restarted, for example after a repair. Saved games from an earlier build do not load.
