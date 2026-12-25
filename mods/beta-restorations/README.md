# Beta restorations (not yet played through)

Two opt-in changes built from material that survives in the retail game.

| Change | Retail evidence | What it needs |
| --- | --- | --- |
| Jump Jet Infantry tumble as they die | `ART.INI` defines `Tumble=436,15,0` for the Jump Jet | This fork's engine |
| Two plug sockets on the GDI radar | `GTCOMMMK.SHP` construction sequence with two round sockets | Settings only |

Neither change shows how a particular beta build behaved.

## Apply

1. Copy `RULES.INI`, `ART.INI` and, for Firestorm, `FIRESTRM.INI` out of your game into the `INI` folder beside the game executable. Do not commit them.
2. Append `rules-append.ini`, `art-append.ini` and `firestrm-append.ini` to the matching copies. The engine merges a repeated section into the earlier one.

## Test in a skirmish

| Check | Expected |
| --- | --- |
| Shoot down a flying Jump Jet | It tumbles until it hits the ground, and only then the blood pool spreads. It does not get up or fly again. |
| Shoot one down over water | It splashes. |
| Kill a Jump Jet on the ground | It explodes at once, as in the stock game. |
| Build the GDI radar on a temperate map | Two round sockets appear during construction. |
| Place two plugs on the radar | Both attach, draw power and grant their superweapon. A third is refused. |
| Look for the Upgrade Center | It is not in the build list. |
| Sell the radar with two plugs | No crash. |
| Play against a GDI computer player | It builds the radar and adds plugs. |

## Limits

- The finished radar is expected to keep the retail image, so the sockets disappear when construction ends.
- The plug positions are the Upgrade Center's and may need adjusting for the radar.
- The snow version of the socketed sequence has not been confirmed to exist.
- Campaign missions that place an Upgrade Center with plugs are not covered.
