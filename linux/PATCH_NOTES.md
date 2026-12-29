# Native Linux patch notes

**[Download the latest Linux playtest](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/latest/download/umvc2-expansion-linux-i386.tar.gz)** · [Checksums](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/latest) · [Setup and controls](native/distribution/README.md) · [Report a playtest issue](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/new?template=playtest.yml)

On Windows, use the [Windows download and setup guide](../windows/README.md). The instructions below apply to Linux.

Close the game and extract the latest download into a new folder. Reuse your `data/` and the nine R21 pairs in `guests/`. Keep the matching `extra/` folder beside `play`. The launcher uses the new packs even if you still have older copies of these three fighters in `guests/`. It leaves your files alone. For a Git install, run `git pull --ff-only` on `main`, then run `./play --check` and `./play` inside `linux/`.

The download includes Dante, Vergil and Phoenix. With your own imported game data, use `./play --trio` to play Dante and preview Vergil and Phoenix. **Zero and the other eight original guests require the R21 expansion or its nine native fighter packs.**

## Playtest 2.12 · Dante Alpha and two character previews

**Dante is playable in Alpha.** Look for his cyan label on Ultimate select. The new artwork follows him from character select into battle. Try Million Dollars, launch into Sky Dance, or activate Devil Trigger and take the fight into the air.

**Vergil and Phoenix are under construction.** Hover over their tiles to see their new portraits. The yellow labels and padlocks mark preview slots. Neither fighter can join a team yet.

[Check inputs, damage and selection results](native/PLAYTEST.md#playtest-212-results).

## Playtest 2.11 · Joe’s launch reactions and landings

- Joe’s airborne hurtboxes now cover his body and raised shoulder. The old launch used a floor collision pattern for 24 frames. Launch height, hit timing and normal jump trajectories stay the same.
- Joe can now take follow-up hits on the way up. With the same inputs against Joe, Zero went from three hits to seven, Terry from three to six in the corner, and Ultra Rugal from four to nine with Haohmaru’s assist.
- Joe uses his recoil, knockdown and get-up poses in sequence. The return from a jumping punch or kick follows his jump arc, even after an early attack in a super jump.
- Missed jumping attacks stop at the floor. After a high air combo sends the opponent away, Joe finishes falling before the game can move him into a ground dash.

[Match results, guard checks and controller inputs](native/PLAYTEST.md#playtest-211-results)

## Playtest 2.10 · Zero’s Rekkoha recovery

Zero can move **17 frames sooner** after Rekkoha. In the same match against Ryu, Zero went from recovering 16 frames later to moving one frame earlier. The last ready pose now lasts five move ticks instead of 26. All four recovery poses remain visible in the animation sequence.

The super still costs one bar. Against Ryu it dealt 40 damage over 30 hits on its own and 63 damage over 35 hits after LP → LK → HP. Blocking from the start prevented all damage.

[Inputs and frame counts](native/PLAYTEST.md)

## Playtest 2.9 · Zero’s proportions and combos

Zero’s in-match sprite is about 14% smaller. He still stands taller than Mega Man. His boots stay on the floor and his saber keeps its reach. The change also covers his shadow, dash trails, Sougenmu double and body hurtboxes.

**Try the air combo**  LP → LK → ↓ + HP → jump forward → LP → LK → HP → HK. Zero stays beside the opponent through the spin. Against Ryu this landed seven hits for 64 damage.

**Try the super cancel**  LP → LK → HP, then ↓ ↘ → + LP + HP on the third cut. Rekkoha kept all 35 hits for 63 damage and one bar against Ryu on both sides. Reverse the directions when facing left.

The standing step requires Zero’s own hit. The air adjustment requires a rising super-jump chain against an airborne opponent. On a confirmed standing HP, Rekkoha begins winding up during its blue flash. Raw Rekkoha keeps its regular start. These changes leave the opponent’s hitstun and the other fighters’ inputs alone.

[Check inputs and timing](native/PLAYTEST.md) · [Move list](zero.md)

## Playtest 2.8 · Shadow Lady and Zero

- **Big Bang Laser** keeps its startup and recovery. The active hold drops from 96 to 72 source ticks. Overlapping sections pulse together every four ticks. In the same midrange test against Ryu, the standalone laser went from 64 hits for 91 damage to 11 hits for 35. The visible beam now covers the widescreen edge on the first damaging frame at long range.
- **Miracle Drill** opens a six-tick cancel window on contact. Both punch strengths combo into the laser. Galaxy Missile and Final Mission also cancel from the drill, though a defender can block their slower startups.
- **Forward + HP** now draws Shadow Lady throughout the charge and release, including on a miss.
- **Zero’s tag** uses his forward air kick through contact. He deals 5 damage and launches into a spin on a clean hit. Shadow Lady’s existing tag also passed the wall checks for 10 damage and the same reaction.

With Shadow Lady facing right, enter ↓ ↘ → + LP or HP, then ↓ ↘ → + LP + HP during contact. The laser costs one bar. A missed Drill cannot cancel. A blocked Drill can cancel, and the defender can keep blocking.

## Playtest 2.7 · Shadow Lady and Linux audio

Shadow Lady is selectable in Ultimate with a compatible local MVC1 import. All five specials and three supers use their original move handlers. Blocking works with a held direction or Training’s Always Guard. Big Bang Laser uses the full widescreen viewport. Final Mission shows the ground impact for Hulk, Strider and Venom. Linux audio retries through PulseAudio when the 32-bit ALSA default cannot open.

[Inputs and tests](native/PLAYTEST.md)

## Playtest 2.6 · Joe and Haohmaru combo fixes

- **Joe** · Sweep with ↓ + HK, then enter ↓ ↘ → + LP + HK. Hurricane Tiger picks the opponent up into all twelve punches, both winds and the rising kick. With the sweep, that’s **16 hits for 45 damage** and one bar against Ryu.
- **Ryu to Haohmaru** · Put Haohmaru in the first reserve slot. Use ↓ ↘ → + both punches with Ryu, then repeat the motion as the beam connects to switch supers. Two beam hits and all fifteen sword hits make **17 hits for 29 damage** and two bars against Ryu.

[Input timing, guard controls and test results](native/PLAYTEST.md)

## Playtest 2.5 · Ultra Rugal, Haohmaru and Joe

- **Ultra Rugal** walks 12.5% faster in both directions. His close launcher now lets you follow the first hit into the air. Try down + HP or down-forward + HP, then up-forward.
- **Haohmaru** keeps his walk speed. The long pauses between sword strikes are shorter. His quarter-circle forward + both punches now lands the last rising cut midscreen.
- **Joe** has visible wind-up streaks, knee flames, a descending heel arc and punch trails. His smaller winds fade on impact and the moving wind stops after 17 blocks at the wall.
- **Snapbacks** from these three fighters can be blocked on startup. A clean hit still brings in the selected reserve.

[Assist timings and damage](native/PLAYTEST.md)

## Playtest 2.4 · Geese’s heavy fireball and command throws

**Double Reppuken** starts farther forward. When the opening hit connects, Geese steps into his standing heavy punch so it can catch the opponent during pushback. Both waves now connect midscreen. Ryu held back after the opener in each test.

| Into quarter-circle forward + HP | Hits | Damage against Ryu |
| --- | ---: | ---: |
| LP → LK → HP | 5 | 41 |
| LP → HP | 4 | 33 |
| LK → HP | 4 | 35 |
| Jumping HP → standing HP | 4 | 38 |

**Command throws** use quarter-circle back and one attack button at close range. LP and LK slam the opponent in front for 19 and 21 damage. HP and HK throw over the shoulder for 20 each. The lift and roll follow Geese’s arms, and the ground impact registers once. All four worked from both player sides against Ryu. Separate tests covered Terry’s jump-in, standing punch and low kick.

The heavy wave still deals two points of chip if the opponent blocks from the start. The light wave retains its original reach.

[Reproduce the checks](native/PLAYTEST.md)

## Playtest 2.3 · Zero’s effects and Terry’s throw

- **Zero’s dashes** leave a blue-green trail. Try quarter-circle back with LK, HK or a single punch, then try each input in the air. The afterimages follow the direction of travel and fade as Zero stops.
- **Genmu Zero** starts with a low draw. Zero pulls back, raises the saber to charge and swings into the crescent. Quarter-circle forward + both kicks still costs three bars and dealt 55 damage to Ryu.
- **Rekkoha** shows the charge in Zero’s raised glove and a ring at the ground strike. **Sougenmu** shows the split into a translucent double so you can track the real Zero.
- **Zero’s specials** have a flaming rising slash, a green edge on diving attacks and a violet trail before the delayed lightning strike. Hadangeki shows the blade sweep. Buster shots show the charge color at release.
- **Terry’s grounded HK throw** keeps the opponent close and forces a knockdown. Forward and back each dealt 16 to Ryu on both player sides.

In Ultimate Versus against Ryu, Genmu Zero landed once for 55 with three bars. Rekkoha landed 30 times for 40 with one bar. After Sougenmu, a heavy punch with the double landed five hits for 23. The same tests passed on both player sides. At the top of a rising dash the camera can still crop Zero. The trail follows the existing movement and adds no attack boxes.

[Inputs and dash directions](zero.md) · [Test steps](native/PLAYTEST.md) · [Issue #66](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/66)

## Playtest 2.2 · Zero’s saber and Rekkoha

| Input | What changed |
| --- | --- |
| Forward + HP outside throw range | The three cuts now read as an overhead swing, an upright slash and a low finish. All three still deal 6 each against Ryu. At point-blank range the same input throws for 16. |
| Jump + HP or jump + down + HP | The two spins rotate in opposite directions. The green trail follows the sword and the brighter edge shows which side can hit. Both attacks keep their original hit timing. |
| Quarter-circle back + both punches | Sougenmu’s delayed copy now follows the recorded spin angle, even after Zero lands. |
| Quarter-circle forward + both punches | Rekkoha fires three rising pillars with smaller impact flashes so you can see the opponent. The first-to-last hit interval dropped from 186 to 47 sampled ticks. |

**The 35-hit extension is fixed.** Against Ryu, Rekkoha still lands 30 hits for 40 damage at a cost of one bar. Ryu recovered 16 ticks before Zero. Holding back after the first hit let Ryu defend against the follow-up jab, fireball or second Rekkoha. Against an idle opponent those attacks started a new combo. The tests covered both player sides and both corners.

**Team damage changed.** At the tested spacing against Ruby Heart, Zero, Ryu and Ken together went from 39 to 54 damage. Ryu into Zero went from 32 to 52 and Zero into Ryu went from 50 to 60. The faster pillars let more hits connect. Meter costs stayed the same.

[Zero’s move list](zero.md) · [Reproduce the timing test](native/PLAYTEST.md) · [Issue #65](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/65)

## Playtest 2.1 · Character select and life bars

Dante, Vergil and Phoenix now face the opposing team on both sides of character select. Their standing poses are 28.6% wider, team cards use closer portraits and their names use the same lettering as the rest of the cast. The name fix also applies to life bars. Combat scale and hitboxes are unchanged. [Issue #64](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/64)

## Playtest 2 · All 12 fighters in one roster

This earlier build let players pick Dante, Vergil and Phoenix alongside the original nine in Ultimate Training and Versus. In 2.12, Dante is playable in Alpha and Vergil and Phoenix are preview-only.

| Fighter | Changes in Playtest 2 |
| --- | --- |
| Dante | Launch with down or either downward diagonal + HP. Try weapon follow-ups, air finishers, Million Dollars and Devil Trigger. |
| Vergil | Multihit attacks carry forward on clean hits. Try aerial Trick cancels, directional throws and throw escapes. |
| Phoenix | All three teleports work directly from a jump. Command attacks and throw positions were updated. With five bars, Phoenix can revive once as Dark Phoenix when knocked out on point. |
| Terry | A double jump replaces the air dash. HK throws release in the intended direction. Air light Burn Knuckle recovers on hit, block and miss. Both air Crack Shoot strengths can hit twice. |
| Joe | Hurricane Upper’s visible wind follows the corner camera. A clean airborne hit from the first heavy wind keeps the target close enough for the second wind to connect. |
| Geese | Tags launch with a spin. Quarter-circle back + one attack button can grab a nearby passive opponent and still counter the matching attack. Raging Storm starts on the first playable tick after the flash and can pick up after a sweep. |
| Iori and other tag-ins | The camera keeps the rising and falling spin in view at both corners. The walls and launch physics stayed in place. |
| Zero | Clearer Buster charge feedback, improved shot effects, a tighter close-throw range, a stepping forward HP and a low down + HK sweep. |

## Playtest 1 · Original nine fighters

The first Linux playtest brought over the R21 tag attacks, post-tag specials and supers, snapbacks, entrances, taunts and victories. The original nine passed 22 solo super checks and 56 directional throw inputs from both player sides. Some throws combine existing poses where a dedicated animation was missing.

| Fighter | Earlier fixes included in 2.2 |
| --- | --- |
| Rock | Reppuken follows the visible wave. Heavy Reppuken loses the extra recovery pose. The run flows into the hopping punch and heavy Hard Edge links both hits. The kick counters distinguish high and low attacks. Raging Storm starts immediately after the flash and Deadly Rave completes automatically on a clean opener. |
| Kyo and Iori | Kyo’s rush super connects eight times and his flame effects are restored. Iori’s Ya Otome respects an existing guard. Guarding Ya Sakazuki reduces it to chip damage. |
| Haohmaru | HP throws keep the opponent on the correct side and release in the intended direction. |
| Geese and Ultra Rugal | Counter and command-grab victims follow the hold and release. Geese’s Deadly Rave still takes manual inputs. Ultra Rugal’s God Press and Execution use paired motions. Rock and Ultra Rugal also received paired air throws. |
| Joe and Terry | Joe’s jump and fall follow the arc, his HK throw releases closer and Hurricane Tiger keeps the opponent in reach for the kick. Terry’s Triple Geyser stays connected after the opener. Both fighters use their own taunts and Joe has his original victory pose. |
| Zero | Launcher reach and blade graphics were aligned. Matching shots clash, and Ultra Rugal’s Dark Barrier can reflect them. |

## Tested and still in progress

The 2.3 executable passed 80 engine tests and 20 roster checks. Playtest 2.2 added 24 focused Rekkoha checks. Each of the 12 guests landed a heavy punch as the lead fighter in a separate Ultimate Versus match. The earlier nine-fighter counts above describe those specific tests. Character-specific assist checks cover 6 of the original 27 configurations. Full throw, tag, assist and super coverage for the three newcomers is still in progress.

[See inputs, damage and test conditions](native/PLAYTEST.md) · [Follow open issues](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues)

When [reporting a bug](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/new?template=playtest.yml), include the playtest version you used, your Linux distribution, your team, assist type, opponent, player side, corner or midscreen position, meter and exact inputs. Keep personal information, local paths and game files out of public reports.

Thanks to [djultra64](https://github.com/djultra64/UMVC2) for Ultimate Marvel vs. Capcom 2 and [gibletto and contributors](https://github.com/gibletto/mvc2-naomi-dc) for the underlying port.
