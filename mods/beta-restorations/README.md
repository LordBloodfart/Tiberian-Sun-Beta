# Beta restorations (not yet played through)

Two opt-in additions built from material that survives in the retail game.

| Addition | Retail evidence | What it needs |
| --- | --- | --- |
| Jump Jet Infantry tumble as they die | `ART.INI` defines `Tumble=436,15,0` for the Jump Jet | This fork's engine |
| A second GDI radar with two plug sockets | `GTCOMMMK.SHP` construction sequence with two round sockets | Settings and a sprite built from your game |

Neither shows how a particular beta build behaved.

The socketed radar (`GACOMM`) is a new building with its own three plug-ins. The stock radar, the Upgrade Center and its plug-ins keep their settings.

## Apply

1. Copy `RULES.INI`, `ART.INI` and, for Firestorm, `FIRESTRM.INI` out of your game into the `INI` folder beside the game executable. Do not commit them.
2. Append `rules-append.ini`, `art-append.ini` and `firestrm-append.ini` to the matching copies. The engine merges a repeated section into the earlier one.
3. Build the finished radar sprite into the game folder you test with:

   ```powershell
   python -I make_sockets.py "<your game folder>" "<your test folder>"
   ```

   This writes `ECACHE99.MIX`. It holds game art, so do not share or commit it.

## Test in a skirmish

| Check | Expected |
| --- | --- |
| Shoot down a flying Jump Jet | It tumbles until it hits the ground, and only then the blood pool spreads. |
| Shoot one down over water | It splashes. |
| Kill a Jump Jet on the ground | It dies at once, as in the stock game. |
| Build the Socketed Radar on a temperate map | Two round sockets appear during construction and stay. |
| Place two plug-ins on it | Both sit on the sockets, draw power and grant their superweapon. A third is refused. |
| Build the stock radar | It looks and behaves as before and accepts no plug-ins. |
| Own only the Socketed Radar | The Tech Center and other radar-dependent items are available. |
| Sell the Socketed Radar with two plug-ins | No crash. |

## Limits

- The plug-in positions were measured from the sprites and may need adjusting in game.
- The new plug-ins use the same build icons as the Upgrade Center's.
- The computer player does not build the Socketed Radar.
- Items that needed the GDI radar now also accept a captured Nod radar.
- No snow version of the socketed art was found, so test on temperate maps.
