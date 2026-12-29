# Native Linux playtest log

These clips document an earlier Linux build. See the [latest gameplay videos](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/#videos) and [current playtest notes](../PATCH_NOTES.md). The [Dreamcast R21 release](../../README.md#installation) has a separate move set. The clips below show inputs replayed in Ultimate Versus through the native renderer. They run at half speed, without audio, and contain flashing effects.

## Air attacks after Terry’s launcher

[Watch Terry against Rock and Kyo](launcher.mp4)

Terry walked right until the defender was against the wall. He used light punch, light kick, then crouching heavy punch. The launcher connected in all four matches. Changing the defender changed what happened in the air.

| Opponent | First three hits | Air follow-up | Total damage |
| --- | ---: | --- | ---: |
| Kyo | 25 | LP, LK and HP connected | 44 |
| Rock | 25 | No contact | 25 |
| Iori | 25 | No contact | 25 |
| Joe | 25 | No contact | 25 |

For a repeatable test, start on the left with the opponent against the right wall. Use the following offsets in rendered frames from the first LP. The game received five-frame button presses.

| Offset | Input |
| ---: | --- |
| 0 | LP |
| 10 | LK |
| 22 | Down + HP |
| 32 | Up-forward |
| 37 | LP |
| 47 | LK |
| 59 | HP |
| 72 | HK |

In the captured build, launch reactions 13/16 and 13/21 selected rows 96 for Rock, 321 for Iori and 379 for Joe. Each had four empty body boxes. Rock spent 24 displayed frames in these reactions. The catch box still existed. Terry had an active punch, and ordinary contact checks were enabled. A delayed LP and an LK starter also missed Rock. Kyo's corresponding frame had a body box and the same LP connected.

## Corner pressure

[Compare midscreen with the right corner](pressure.mp4)

Rock crouch-blocked all three ground attacks. Neither replay dealt damage. Both ended 285 game units apart after starting 80 apart. Midscreen Rock moved back 205 units. Against the wall Terry moved back the same distance instead. After the unblocked string the corner flag changed repeatedly while Rock's position alternated between 1243 and 1245. This is a spacing measurement for review. The intended pushback distance is still being checked. These recordings predate the later widescreen camera adjustment.

## Terry’s movement fixes

[Jump and fall comparison](jump.mp4) · [Air dash comparison](commands.mp4)

Terry used to revert to his takeoff pose while falling after an aerial light punch. The corrected native profile restores the full roll and holds the final falling pose until contact. In 1,370 captured frames the only changed measurements were his sprite and animation timer. Position, velocity, collision pattern and landing timing were unchanged.

Double-tapping back in the air now triggers the backward dash, as does back with both punches. Testing covered both facings, held back without a second tap, dash into an air attack and a second dash attempt before landing. An uninterrupted jump still permits one dash.

These observations describe specific development builds. The videos are evidence of the tests captured here and do not certify every fighter or every matchup.
