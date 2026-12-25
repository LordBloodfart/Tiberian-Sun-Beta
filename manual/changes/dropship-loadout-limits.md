---
title: Deliver every limited unit chosen on the dropship screen
category: fix
release: 0.3.0
targets:
- type: key
  id: AllowableUnitMaximums
  effect: changed
credit:
- LordBloodfart
---

The dropship loadout screen used to count each limited unit a second time when the loadout was confirmed, which dropped some of the selected units. With a limit of five, choosing one to five of a type kept 1, 2, 2, 1 and 0. Every selected unit is now kept.
