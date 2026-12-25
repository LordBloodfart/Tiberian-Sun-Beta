---
key: TumbleDeath
summary: Makes a jumpjet killed in the air tumble to the ground instead of exploding at once.
see_also: [JumpJet, InfantryExplode]
when_omitted:
  kind: value
  value: "no"
---

`TumbleDeath=yes` applies to a [`JumpJet=yes`](/keys/jumpjet/) soldier killed while airborne. The soldier plays the `Tumble` entry of its art sequence as it falls. The last six frames of `Tumble` are the landing. The frames before them repeat until the soldier lands, then the last six play once. The soldier is then removed and leaves one of the `[AudioVisual] DeadBodies` animations. A sequence of six frames or fewer repeats whole while falling. Over water the soldier leaves a wake and a splash instead.

The soldier explodes at once, as without this setting, when it is within 10 leptons of the ground or its sequence has no `Tumble` frames.

```ini title="rules.ini"
[JUMPJET]
TumbleDeath=yes
```
