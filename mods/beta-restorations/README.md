# Beta restorations (not yet played through)

Four opt-in additions built from material that survives in the retail game.

| Addition | Retail evidence | What it needs |
| --- | --- | --- |
| Jump Jet Infantry tumble as they die | `ART.INI` defines `Tumble=436,15,0` for the Jump Jet | This fork's engine |
| A second GDI radar with two plug sockets | `GTCOMMMK.SHP` construction sequence with two round sockets | Settings and a sprite built from your game |

| The GDI Mammoth Tank can be built | Retail `RULES.INI` defines `4TNK` with `TechLevel=-1`, and its voxel model ships | Settings |
| Units are picked for a dropship before a mission | Westwood's postmortem reports the screen was played and cut; GDI2A, GDI3A, GDI3B and GDI4A keep unit lists and limits | This fork's engine and missions built from your game |

None shows how a particular beta build behaved.

The socketed radar (`GACOMM`) is a new building with its own three plug-ins. It replaces the stock GDI radar and the Upgrade Center, which can no longer be built. Ones already placed on a map still work, but the Upgrade Center takes no new plug-ins.

## Apply

1. Copy `RULES.INI`, `ART.INI` and, for Firestorm, `FIRESTRM.INI` out of your game into the `INI` folder beside the game executable. Do not commit them.
2. Append `rules-append.ini`, `art-append.ini` and `firestrm-append.ini` to the matching copies. The engine merges a repeated section into the earlier one.
3. Build the finished radar sprite into the game folder you test with:

   ```powershell
   python -I make_sockets.py "<your game folder>" "<your test folder>"
   ```

   This writes `ECACHE99.MIX`. It holds game art, so do not share or commit it.

## Dropship missions

Build the four missions into your test folder:

```powershell
python -I make_dropships.py "<your game folder>" "<your test folder>"
```

The files are game data, so do not share or commit them. Start `GDI2A.MAP` as a single mission. After the briefing, pick up to five units; they arrive by dropship ten seconds into the mission.

The retail missions supply the unit lists and limits. One dropship, 5,000 credits, the delivery time and the landing point are this mod's choices.

| Check | Expected |
| --- | --- |
| Start the mission | The loadout screen opens with the mission's unit list. |
| Pick five of a limited unit | All five are delivered. |
| Wait ten seconds | A dropship lands near the starting view and unloads them. |

## Test in a skirmish

| Check | Expected |
| --- | --- |
| Shoot down a flying Jump Jet | It tumbles until it hits the ground, and only then the blood pool spreads. |
| Shoot one down over water | It splashes. |
| Kill a Jump Jet on the ground | It dies at once, as in the stock game. |
| Build the Socketed Radar on a temperate map | Two round sockets appear during construction and stay. |
| Place two plug-ins on it | Both sit on the sockets, draw power and grant their superweapon. A third is refused. |
| Open the GDI build list | The stock radar and Upgrade Center are not offered. |
| Fire the Hunter Seeker with a plug-in on the Socketed Radar | It launches from the radar. |
| Play against a GDI computer player | It builds the Socketed Radar, then Seeker Control and the Ion Cannon Uplink. |
| Build a War Factory and a Tech Center | The Mammoth Tank is offered, fires both weapons and repairs itself. |
| Own only the Socketed Radar | The Tech Center and other radar-dependent items are available. |
| Sell the Socketed Radar with two plug-ins | No crash. |

## Limits

- The plug-in positions were measured from the sprites and may need adjusting in game.
- The new plug-ins use the same build icons as the Upgrade Center's.
- The computer player never builds the Drop Pod Node, because it has three plug-ins and two sockets.
- Campaign missions can no longer build the stock radar or Upgrade Center. A mission that requires one of those two buildings may not finish.
- Items that needed the GDI radar now also accept a captured Nod radar.
- No snow version of the socketed art was found, so test on temperate maps.
- The Mammoth Tank has no build icon in the game files, so expect a placeholder.
