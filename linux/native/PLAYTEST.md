# Linux Playtest 2.12 · Dante Alpha and two character previews

[Download](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/download/linux-twelve-2-12/umvc2-expansion-linux-i386.tar.gz) · [Setup and controls](distribution/README.md)

## Playtest 2.12 results

Native Linux i386 · SHA-256 `fbab4aa281fd5cbfb5f38a44291e7d23f0de8ff0e3f651c19441e22e3f52faeb`

### Dante against Haohmaru

Face right for these inputs. Reverse horizontal directions when facing left. PP means LP + HP. KK means LK + HK.

| Route | Result |
| --- | --- |
| LP → LP → HP → ↓ ↘ → + PP, then alternate punches | Million Dollars reached 31 hits for 54 damage and spent one bar. |
| ↓ + HP → jump → LP → LP → HP → ↓ ↘ → + HK | The full route through Sky Dance reached 11 hits for 38 damage. Both fighters recovered on the ground. |
| Jump → ↓ ↘ → + HK against held back | Two blocked contacts for 2 chip. Dante could act again with LP. |
| ↓ ↙ ← + KK → jump → ↓ ↘ → + HK | Devil Trigger spent one bar. The airborne follow-up hit twice for 6. Dante landed and recovered. |

### Character select and regressions

Both controllers hovered Vergil and Phoenix, then tried all six buttons. Neither player could confirm either fighter. Moving to an available fighter still worked. The 56 selection checkpoints include random movement, a forced timer expiry and missing HD art. Both sides could choose Dante when his art was present.

The combined game passed 80 automated tests. All ten playable guests connected with HP in separate Ultimate Versus matches. The original nine need the R21 packs. The optional Shadow Lady import registered separately.

Earlier results below describe their respective releases. Vergil and Phoenix remain locked in 2.12.

## Playtest 2.11 results

Native Linux i386 · SHA-256 `f462e0fdd2adcd1e1cdd313aa3953449e7b8e43a478f82f5616fd71f07392a2b`

Ultimate Versus, stage 102. These are counts and damage from the same controller sequences in both builds. The first three rows test Joe as the target. The last two test his landing as the attacker.

| Match and route | 2.10 hits / damage | 2.11 hits / damage |
| --- | --- | --- |
| Zero vs Joe, LP → LK → ↘ HP → jump forward → LP → LK → HP → HK | 3 / 35 | 7 / 66 |
| Terry vs Joe at the right wall, LP → LK → ↓ HP → jump forward → LP → LK → HP | 3 / 25 | 6 / 44 |
| Ultra Rugal with Haohmaru vs Joe, two low kicks into launcher and five air hits | 4 / 36 | 9 / 65 |
| Joe vs Ryu, ↓ HP → jump forward → LP → LK → LP → LK → HP | 6 / 47 | 6 / 47 |
| Joe with Ultra Rugal vs Ryu, two standing punches into the same air combo | 9 / 57 | 9 / 57 |

**Launch and guard** · Zero’s single launcher hit on frame 76. Joe reached the same peak of 416 on frame 102 and landed on 123. He had no body hurtboxes for 24 frames in the old launch. Both Zero and Ultra Rugal now finish their combos on either side against a defender who holds back after the opener. Guarding before the opener prevented the launch in all four controls. Ultra Rugal dealt one point of chip and Zero dealt none.

**Jump and landing** · On both pads, Joe’s jumping LP, HP, LK and HK dealt 5, 12, 6 and 14 against Ryu. Ryu blocked all four for zero damage. Each of twelve normal and super jump paths matched the prior build. After an early super jump HK, Joe now goes through four recovery poses before landing. A very late missed HK shows the last descending pose for one frame before touchdown.

After Joe’s solo and assisted air combos, the camera can still follow Ryu far enough to leave Joe briefly above the view. Joe previously dropped from height 623 to the floor in one frame. Now he passes through height 597 and lands on frames 218 and 242 respectively.

**Replay** · The source patch includes `ports/tests/scenarios/linux_joe_air.py`. Run it with Python 3 and the unstripped game directory, imported data directory and guest pack directory as its three arguments. The six matches cover both sides. For the mirrored Zero route, hold down on the airborne HP. A separate set of 14 matches as Joe covered 6,320 simulation ticks and 1,742 captured frames. Eight more matches checked Joe’s defense.

The combined executable passed all 80 native tests, 20 roster checks and eight Zero checks. All 12 guest slots and optional Shadow Lady registered. These results cover Joe’s part of [issue #1](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/1) and the landings in [issue #85](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/85).

## Playtest 2.10 results

Native Linux i386 · SHA-256 `782d8ca3774c99fa839a9aa06ca62231c977aa3a0d5dededed3e43848a42d25f`

Zero’s final ready pose held him in the super after Ryu could already move. Reducing that hold from 26 to five move ticks restored control 17 recorded gameplay frames earlier in these tests. The last hit landed on the same frame in both builds.

| Ultimate Versus on stage 102 | Last hit | Zero walks in 2.9 | Zero walks in 2.10 | Ryu walks in both | Hits / damage |
| --- | ---: | ---: | ---: | ---: | ---: |
| Rekkoha alone | 182 | 222 | 205 | 206 | 30 / 40 |
| LP → LK → HP → Rekkoha | 221 | 261 | 244 | 246 | 35 / 63 |

**Repeat the test** · Start with five bars and walk forward for 60 frames. Count from the first gameplay sample. For Rekkoha alone, press down at 65, down-forward at 70 and forward + both punches at 75. Hold back with Ryu from 140 and forward with Zero from 192. For the combo, press LP at 66, LK at 78 and HP at 90, then use the same motion at 120, 125 and 130. Hold back with Ryu from 76 and forward with Zero from 231.

**Check the first punch** · In separate runs, tap LP instead of walking at frame 206 after the standalone super or 245 after the combo. Playtest 2.9 ignored both taps. Playtest 2.10 started LP on the input frame without adding to the combo. The mirrored standalone walk and mirrored combo punch also passed. Holding back with Ryu from frame 59 blocked the standalone super for zero damage on either side. Each super spent one bar.

**Corner and repeat inputs** · Against either wall Zero moved at 385 and Ryu at 386 after the last hit at 362. Repeated LP against idle Ryu landed a separate hit at 211 on both sides. The longest combo stayed at 30 hits.

## Playtest 2.9 results

Native Linux i386 · SHA-256 `80297c057ac231d3d2771e95ef16413bbea6728475bfa161c343ffdfd1ad7ade`

In Ultimate Versus on stage 102, scripted controller inputs selected both teams. Matches began with five bars except for the noted meter checks. Timings below count from the first logged gameplay tick. Hit counts are the in-game combo counter. Damage excludes later attacks.

| Route | Observed in this build |
| --- | --- |
| Standing LP → LK → HP → Rekkoha | 35 hits, 63 damage and one bar on both sides. Ryu held back from tick 76 after the first hit. The first pillar hit at 174 and the last at 221. |
| Standing LP → LK → HP → Genmu Zero | Six hits, 75 damage and three bars. The crescent hit on tick 178 against late guard. |
| Launch → forward super jump → LP → LK → HP → HK | Including the initial LP and LK, seven hits for 64 against Ryu. Down-forward + HP and the opposite air spin also worked on P2. |
| Sougenmu → standing HP | One bar. The double contributed two contacts for a five-hit string worth 23. |
| Ground Buster | Held LP for 40, 75 and 145 ticks. Releases did 8, 14 and 24 damage. |
| Hadangeki and Ryuenjin | LP, LK and HP waves did 14, 14 and 22. The three rising attacks hit once, three times and five times for 14, 18 and 23. |
| Team actions | Both snapbacks cost one bar each and replaced Ryu with the requested reserve. Terry snapped Zero in from either reserve slot. Zero’s LP then hit for 7. Alpha, Beta and Gamma did 23, 14 and 18 against Terry and withdrew. |

**One continuous match.** Zero landed a seven-hit air string on Ryu for 64. A separate snapback at 437 did 10 and brought in Cyclops at 506. LP → LK → HP into Rekkoha against Cyclops ran from 624 to 775 for 35 hits and 63 damage. Both players ended in neutral. The snapback and Rekkoha used two bars in total.

**Additional checks.** A raw Rekkoha landed 30 hits for 40. A guarded snapback did one chip without changing the defender. Forward and back ground HP, ground HK and air HK each produced one throw for 16. The camera still crops the highest Hienkyaku poses. These checks do not cover every matchup or every animation frame.

**Reproduce the standing test.** Walk forward for 60 ticks. Press LP at 66, LK at 78 and HP at 90. Use down at 120, down-forward at 125 and forward with both punches at 130. To try Genmu Zero use both kicks instead. The same air chain also reached seven hits at the wall, seven hits for 64 against Terry and seven for 66 against Mega Man. The old build lost the last two HP contacts and the counter reset before Rekkoha.

**Reproduce the air test.** Walk forward from tick 64 through 113. Press LP at 121, LK at 133 and down + HP at 145. Hold up-forward for ten ticks from 164. Press LP, LK, HP and HK at 174, 187, 200 and 213. Previously Zero rose out of range after hit five.

**Repeat the test.** Run `python3 ports/tests/scenarios/linux_zero_links.py GAME DATA GUESTS` from the patched source with an unstripped game folder, managed game data and local expansion folder. All six trials passed. Both pads completed the air string and late-guard super cancel. Ryu blocked the full sequence from the start on both sides for zero damage.

**Visual scale.** In the same idle pose at 854 × 480, the helmet-to-boot color span fell from approximately 206 to 176 pixels. Mega Man measured 148 in both frames. The ponytail is excluded. The camera can still clip high rises. See [the camera report](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/67).

## Playtest 2.8 results

Native Linux i386 · SHA-256 `026eadd7c0d12dff162d7103343ce9781f9b302255dec619f89b82b70dd6e7ee`

These tests used scripted controller inputs in the running game. Training set positions, meter and guard behavior before each trial. Hit counts, health, reactions and recovery came from gameplay. Frame captures were reviewed separately.

| Test | Observed result |
| --- | --- |
| Laser against Ryu on both sides | 11 hits, 35 damage, one bar and 181 frames to neutral at close, middle and long range. Held guard blocked both sides. |
| Widescreen coverage | Checked both screen edges over 222 frames from first hit through last at middle and long range. The opening three-frame gap at long range is gone. |
| Drill into laser | All 14 late-guard checks stayed in combo. Light Drill into laser at +25 produced 13 hits for 41 damage. Heavy at +43 gave 16 for 48. The totals include the drill. |
| Other cancels | No cancel on whiff or empty meter. Early guard blocked the follow-up. The two kick supers can be blocked after the drill. |
| Forward + HP | All eight charge poses and five release poses displayed on each side. Across six uses, 3,024 gameplay observations matched the previous build. |
| Wall tags | Zero and Shadow Lady each hit once against Ryu and Cable, including mirrored second-reserve entries. Damage was 5 and 10 respectively, with all 12 spin poses. Held guard prevented damage and launch. |

With Shadow Lady facing right, enter ↓ ↘ → + LP or HP, then ↓ ↘ → + LP + HP during contact. The laser costs one bar. A missed Drill cannot cancel. A blocked Drill can cancel, and the defender can keep blocking.

The combined build passed 80 native tests and the 20-case roster check. The source patch includes the repeatable Training test in `ports/tests/scenarios/linux_shadow_drill.py`. Run it with Python 3 and the path to an unpacked game with the full local import.

### Earlier Playtest 2.7 checks

## Shadow Lady in Ultimate Training

| Move | Input facing right | Meter |
| --- | --- | ---: |
| Miracle Drill | Quarter-circle forward + P | 0 |
| Rainbow Missile | Quarter-circle forward + K | 0 |
| Plasma Barrier | Forward, down, down-forward + P | 0 |
| Sky Counter Crash | Half-circle back + K | 0 |
| Infinity Leg | Tap K repeatedly | 0 |
| Big Bang Laser | Quarter-circle forward + both punches | 1 |
| Galaxy Missile | Quarter-circle forward + both kicks | 1 |
| Final Mission | Hold back, then forward, back, forward + both kicks | 3 |

All eight commands registered guard contact when the second controller held back and under Training’s Always Guard. The sound pack contains 39 audible command IDs and one silent slot. Full-length waveforms from all 39 matched the stereo mixer output. A separate capture verified both channels of the Linux output device. The device, Training and missing-pack checks use the combined executable.

All eight moves also received an interruption after their own attack handler had entered. The team checks covered all six lineup positions, a delayed assist interrupting Final Mission, hyper combinations in both directions, a down-forward heavy-kick launcher, snapback, Training restart and a full-health rematch after KO. Both players regained control after the captured fighter was released.

Miracle Drill’s extended hitbox begins 50 source pixels above the floor. Standing Servbot’s hurtbox ends at 50, so the drill passes over him. At the same spacing, either punch dealt five damage to jumping Servbot on both sides. Heavy Sky Counter Crash connected against standing Servbot from farther away.

The roster sweep covered all 73 selectable opponents, both controller sides, and 13 move and strength combinations per side. It identified additional Final Mission impact animations when Storm and Magneto hovered above the floor. The local import includes those three four-frame programs.

Playtest 2.7 executable SHA-256 `3fcc73f8361723e1d32953accaa5fee0d49b0c241e173e9048951b67a906006f`.

## Two super combos in Ultimate Versus

- **Joe** · Sweep with ↓ + HK, then enter ↓ ↘ → + LP + HK. Hurricane Tiger picks the opponent up into all twelve punches, both winds and the rising kick. With the sweep, that’s **16 hits for 45 damage** and one bar against Ryu.
- **Ryu to Haohmaru** · Put Haohmaru in the first reserve slot. Use ↓ ↘ → + both punches with Ryu, then repeat the motion as the beam connects to switch supers. Two beam hits and all fifteen sword hits make **17 hits for 29 damage** and two bars against Ryu.

These numbers include the starter. Inputs assume the player is facing right. Both routes stay connected when the defender holds back after the opener. Holding the correct guard before contact still blocks them.

### Reproduce the checks

Use stage 102, the first assist type and five starting bars. Test against Ryu. Time the inputs from the beginning of play. Complete each quarter circle in three directions spaced five ticks apart. Press the buttons on the last direction.

| Fighter order | Approach | Opener | Follow-up | Late guard |
| --- | --- | --- | --- | --- |
| Joe, Ultra Rugal, Haohmaru | Walk forward for 185 ticks | Sweep at 230 | Finish Hurricane Tiger at 262 | Hold back from 240 |
| Ryu, Haohmaru, Joe | Walk forward for 65 ticks | Finish the beam input at 85 | Finish Haohmaru’s input at 149 | Hold back from 145 |

For the early guard control, hold down-back from tick 219 against Joe or back from tick 80 against Ryu. On this replay, switching at tick 147 canceled the beam after one hit. Switching at 149 or 151 gave two beam hits. All three timings connected through all 15 sword hits. Joe’s 45 damage includes continuous combo scaling. The dropped combo in 2.5 reset that scaling midway through.

The native test reads the defender’s combo count and attack order through the finishing hit. It checks meter use, the active team slot and both players’ recovery. Run it with the unstripped game executable and its adjacent SDL library, managed game data and all twelve guest packs.

```sh
python3 -B ports/tests/scenarios/linux_extensions.py "$GAME" "$DATA" "$GUESTS"
```

The release passed the six idle, late-guard and early-guard cases, 80 engine tests and 20 roster checks. Separate replays confirmed both late-guard routes on the other player side.

[Joe’s sweep · #74](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/74) · [Haohmaru’s super change · #75](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/75)

```text
Roster      42013f8
Executable  d5fc0b9f6ecc513e3fc40f87b7dadaea25b23c2ee372a8109b4c655a326f91bf
```

## Results retained from Playtest 2.5 · Assist into air combo

Set up Ultimate Versus on stage 102 with the first assist type for each teammate. Start close to Ryu. Tap Assist 1 just before the first low kick or standing punch. Repeat that light input for the medium, then launch with down + HP. Jump up-forward and press LP → LK → LP → LK → HP. Use the opponent’s combo counter to check the assist and all five airborne hits.

| Point fighter | Assist 1 | Open with | Jump after launcher input | Hits | Damage |
| --- | --- | --- | ---: | ---: | ---: |
| Ultra Rugal | Haohmaru | Crouching LK twice | 17 ticks | 9 | 64 |
| Haohmaru | Ultra Rugal | Crouching LK twice | 13 ticks | 9 | 61 |
| Joe | Ultra Rugal | Standing LP twice | 11 ticks | 9 | 57 |

These are successful timings at the tested speed. Other timings and matchups can give different results. The assist lands third and the launcher fourth. None of these routes uses meter.

### Other checks

- **Ultra Rugal** recovered from far HP in 28 animation ticks, down from 36. Both launcher directions led to a six-hit solo sequence. Guard and whiff controls stayed grounded. The move review covered 18 special inputs, including four God Lane directions and button pairs, all four supers, the three assists, tags, throws, both snapbacks, team hyper and all four incoming super changes.
- **Haohmaru** completed far HP in 38 animation ticks, down from 59. His one-bar rising super hit 15 times for 39 on a fresh Ryu, including the last cut. At the wall, sweep into quarter-circle back + both punches hit the grounded opponent at a 38-tick delay. Waiting 41 ticks let Ryu wake up.
- **Joe** retained 12 hits for 47 damage or 18 chip at point-blank range in the post-tag corner test. From farther away, the stationary wind missed. The moving wind took 17 chip against continuous guard, down from 35. Hurricane Tiger hit 15 times for 35 from standing.
- **Snapbacks** cost one bar and dealt 10 on hit. Standing guard took one chip and kept the original fighter in play. Ultra Rugal also passed crouching guard, the other assist button and a one-tick input shift.

The extended move checks ran across development builds. The 2.5 executable passed 80 engine tests, 20 roster checks and the eleven Versus cases below. These cover three assist combos, three unguarded and three guarded snapbacks, the rising finisher and cyclone guard. Use the unstripped native executable with its SDL library, managed data and all twelve guest packs.

```sh
python3 -B ports/tests/scenarios/linux_trio.py "$GAME" "$DATA" "$GUESTS"
```

```text
Roster      1a06b06
Executable  fbae1e717790279ced32d0209622b28bf172d410f4fe25a7c949f4178a0cc6c0
```

## Results retained from Playtest 2.4 · Geese in Versus

**Double Reppuken** starts farther forward. When the opening hit connects, Geese steps into his standing heavy punch so it can catch the opponent during pushback. Both waves now connect midscreen. Ryu held back after the opener in each test.

| Into quarter-circle forward + HP | Hits | Damage against Ryu |
| --- | ---: | ---: |
| LP → LK → HP | 5 | 41 |
| LP → HP | 4 | 33 |
| LK → HP | 4 | 35 |
| Jumping HP → standing HP | 4 | 38 |

**Command throws** use quarter-circle back and one attack button at close range. LP and LK slam the opponent in front for 19 and 21 damage. HP and HK throw over the shoulder for 20 each. The lift and roll follow Geese’s arms, and the ground impact registers once. All four worked from both player sides against Ryu. Separate tests covered Terry’s jump-in, standing punch and low kick.

The heavy wave still deals two points of chip if the opponent blocks from the start. The light wave retains its original reach.

### Reproduce the midscreen strings

Use stage 102. Walk Geese and Ryu together for 45 ticks. For the five-hit route press LP at 58, LK at 67 and HP at 84. Press down at 89, down-forward at 94 and forward + HP at 99. Hold back with Ryu from 62. The combo counter should reach five without a guard gap. Delaying the whole fireball input by three ticks also worked. For the jump-in, jump at 58, press HP at 94 and standing HP at 112, then finish the motion at 127. Have Ryu hold back from 100.

### Reproduce the command throws

Tag Geese in from Zero and close the distance before each throw. Use the four buttons in LP, LK, HP, HK order. Reverse the last motion after the HP throw switches sides. On both pads the damage events occurred at samples 350, 569, 731 and 931. The first two put Ryu down immediately. The other two switched sides once and knocked him down on landing.

The test uses two scripted pads. From the patched source tree run the following with the paths to the game executable’s directory, game data and twelve guest packs.

```sh
python3 -B ports/tests/scenarios/linux_geese.py "$GAME" "$DATA" "$GUESTS"
```

The release checks included 21 recorded replays with 4,276 samples and a separate Player 2 jump-in. Visual review covered 2,080 displayed throw frames. Matchup coverage focused on Ryu and Terry. Additional checks covered out-of-range and empty-jump misses.

```text
Roster      97a3ee8
Executable  15db1e9e493af5a3ae75631c42687f76746e8e96d37f0494776f65b066fa3f57
```

## Results retained from Playtest 2.3

[Zero effects · #66](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/66) · In Ultimate Versus against Ryu, Genmu Zero landed once for 55 with three bars. Rekkoha landed 30 times for 40 with one bar. After Sougenmu, a heavy punch with the double landed five hits for 23. The same tests passed on both player sides.

For the super checks, use stage 102 with five bars. Walk toward Ryu for 55 ticks. Start the quarter-circle at 65, press the diagonal at 70 and finish with the button pair at 75. For Sougenmu, press HP at 160. Mirror directions on the opposite side. Try the six [dash routes](../zero.md) near both walls and after switching sides. At the top of a rising dash the camera can still crop Zero. The trail follows the existing movement and adds no attack boxes.

**Terry** · Use forward or back + HK at close range. In four runs, Ryu lost 16 health, hit the floor, got up and returned to neutral. Run `ports/tests/scenarios/linux_terry_throw.py` with the game, data and guest directories to check all four directions and sides.

[Zero update · #65](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/65) · Forward HP outside throw range landed three hits for 6 each. Jump HP landed twice for 10 and jumping down + HP landed three times for 15 in mirrored air-to-air tests. The active side of each spin lights up. Close forward HP still threw for 16. Sougenmu followed the recorded spin.

**Rekkoha timing test** · Use Zero against Ryu in Ultimate Versus on stage 102. Walk forward for 55 ticks. Input down at 65, down-forward at 70 and forward + both punches at 75. Hold back with Ryu from tick 140, walk forward with Zero from 147 and tap LP every eleven ticks from 161 through 348.

| Measurement | Playtest 2.1 | Playtest 2.2 |
| --- | ---: | ---: |
| Solo first and last hit, sampled ticks | 135–321 | 135–182 |
| Solo damage / meter | 40 / 1 bar | 40 / 1 bar |
| Ryu recovers | 346 | 206 |
| Zero can move again | 222 | 222 |
| Longest combo with the LP attempts against late guard | 35 | 30 |

The defender also recovered first at both walls and in the jump test. Against an idle Ryu, the first follow-up LP started a new combo. Guard before the super blocked all 30 contacts for zero damage. See [Zero’s matchup notes](../zero.md) for the effect on team damage.

[Character select update · #64](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/64) · On both player sides, Dante, Vergil and Phoenix turn toward the opposing team. The standing poses are 28.6% wider and the team cards use closer portraits. Names use the roster lettering on character select and the life bars. The change leaves combat scale and collision boxes intact.

The Playtest 2.3 executable passed 80 engine tests and 20 in-game checks with scripted controller inputs. The checks covered three selection grids, two Training teams, three Arcade starts and twelve Ultimate Versus matches. Dante, Vergil and Phoenix loaded together on Player 1 in Training. The unlocked Ultimate grid had 72 selectable tiles on each side.

| Versus lead | Heavy punch damage | Versus lead | Heavy punch damage |
| --- | ---: | --- | ---: |
| Terry | 10 | Haohmaru | 18 |
| Kyo | 14 | Ultra Rugal | 20 |
| Iori | 21 | Zero | 15 |
| Rock | 11 | Dante | 12 |
| Geese | 15 | Vergil | 12 |
| Joe | 12 | Phoenix | 9 |

Each opponent started at 144 health. The opposing team rotated with the lead, so these results measure contact in those matchups. Full super, throw, tag and assist coverage for the three newcomers is still in progress.

```text
Roster      80cf8f8
Executable  c08c10468ca442861ae66c6276ed1e924d3fa447af6cf198875e216f99f26ba0
```

## Playtest 1 · Original nine fighters

The following results are from the earlier build. Use them as a reference for the original nine fighters.

The Linux i386 game ran scripted controller inputs in Ultimate Versus on stage 102. The first pass covered 86 matches. Follow-up runs checked Iori’s guard damage, Rock’s opener and Joe’s recovery against a second opponent. Captures and frame traces came from the packaged executable.

```text
Build       1fcceb9
Executable  0a43dffed6a5fb07650ff6fa4eba41527c991a6f133644c9558c0b5cc9e3929c
```

## Solo supers against Ryu

Face right for the arrows below. Reverse the horizontal direction when facing left. Press both buttons together. A and S are light and heavy punch on the default keyboard. Z and X are light and heavy kick.

Every listed super spent the expected meter and both fighters returned to neutral. Counts measure health deductions at the tested spacing and include manual follow-ups. They can vary with spacing, position and target.

| Fighter | Super | Input | Bars | Hits | Damage |
|---|---|---|---:|---:|---:|
| Terry | Triple Geyser | ↓ ↘ → + LP + HP | 1 | 3 | 48 |
| Terry | Buster Wolf | ↓ ↙ ← + LP + HP | 1 | 2 | 18 |
| Kyo | Rush Super | ↓ ↘ → + LP + HP | 1 | 8 | 53 |
| Kyo | Orochinagi | ↓ ↙ ← + LP + HP | 1 | 5 | 53 |
| Iori | Ya Otome | ↓ ↘ → + LP + HP | 1 | 12 | 47 |
| Iori | Ya Sakazuki | ↓ ↙ ← + LP + HP | 1 | 8 | 54 |
| Rock | Raging Storm | ↓ ↘ → + LP + HP | 1 | 5 | 48 |
| Rock | Shine Knuckle | ↓ ↘ → + LK + HK | 1 | 6 | 39 |
| Rock | Deadly Rave | ↓ ↙ ← + LK + HK | 1 | 15 | 43 |
| Geese | Raging Storm | ↓ ↘ → + LP + HP | 1 | 5 | 53 |
| Geese | Deadly Rave | ↓ ↙ ← + LK + HK | 1 | 11 | 59 |
| Joe | Double Cyclone | ↓ ↘ → + LP + HP | 1 | 15 | 50 |
| Joe | Hurricane Tiger | ↓ ↘ → + LP + HK | 1 | 16 | 39 |
| Haohmaru | Tenha Fuujin Zan | ↓ ↘ → + LP + HP | 1 | 14 | 38 |
| Haohmaru | Tenha Seiou Zan | ↓ ↙ ← + LP + HP | 3 | 1 | 67 |
| Ultra Rugal | Gigantic Pressure | ↓ ↘ → + LP + HP | 1 | 2 | 50 |
| Ultra Rugal | Genocide Heaven | ↓ ↘ → + LP + HK | 1 | 7 | 52 |
| Ultra Rugal | Last Judgment | ↓ ↙ ← + LP + HP | 3 | 15 | 32 |
| Ultra Rugal | G. End | ↓ ↙ ← + LK + HK | 3 | 13 | 37 |
| Zero | Rekkoha | ↓ ↘ → + LP + HP | 1 | 30 | 40 |
| Zero | Sougenmu | ↓ ↙ ← + LP + HP | 1 | Install | Follow-ups |
| Zero | Genmu Zero | ↓ ↘ → + LK + HK | 3 | 1 | 55 |

- **Rock’s Deadly Rave** also accepts ↓ ↙ ← + LP + HP. A clean opener now completes the 15-hit sequence automatically. A pre-held block took one chip and stopped the chain.
- **Geese’s Deadly Rave** uses LP, LP, LK, LK, LP, LK, HP, HK, then ↓ ↙ ← + LP. Delaying the finisher can allow a block.
- **Zero’s Sougenmu** adds delayed copies to subsequent attacks. The test used HP followed by three separate fireball inputs.
- **Joe’s Hurricane Tiger** and **Terry’s Triple Geyser** use a corner setup in the table. Midscreen they scored 15 hits for 35 and three for 48 respectively.

## Rock Howard

| Command | What to expect |
|---|---|
| ↓ ↘ → + LP or HP | LP sends one traveling wave. HP starts with a stationary burst and then sends one wave. The extra pose after recovery is gone. |
| ↓ ↘ → + LK or HK | These are counters. Use LK against a jump-in or standing strike and HK against a low strike. A successful counter releases the target on the kick. |
| ↓ ↙ ← + LK or HK | Rock runs into his hopping punch. The last stride continues through startup. |
| ↓ ↙ ← + HP | Hard Edge links the second hit on a clean elbow. Ryu took 10 + 5 even with back held one tick after contact. Pre-guard took one chip. |
| ↓ ↘ → + LP + HP | Raging Storm starts on the first playable tick after the flash. Holding the buttons adds no delay. Its lower flare and upper pillars have separate hitboxes. |

## What changed

- **Throws** · Rock and Ultra Rugal use paired airborne motions. Terry, Kyo, Iori, Geese and Joe received grip, pose or release corrections. Joe’s open heavy kick throw ended 296 game units apart instead of 548. Both escape attempts prevented throw damage.
- **Receiver animations** · Geese’s high, standing and low counters and Ultra Rugal’s God Press and Execution moved the opponent through the hold and release. All 12 command tests across the two player sides ended with both players in control.
- **Joe’s jump** · Six neutral and directional jump arcs covered normal and super jumps, plus a check after a jumping punch.
- **Follow-ups** · Holding back after the opener failed to interrupt Triple Geyser, both Kyo supers, Rock’s three supers, Geese’s manual Rave and Hurricane Tiger. Pre-held guard stopped Iori’s Ya Otome and reduced Ya Sakazuki to eight one-point chips.

## Throw coverage

At close range hold forward or back and press HP or HK on the ground. In the air use HK for Terry, Kyo, Iori, Rock, Geese, Joe and Zero, HP for Ultra Rugal, and HP or HK for Haohmaru. Tests covered both directions, both player sides and every listed button. All 72 ground cases and 40 air cases dealt damage, released to the requested side and returned both fighters to neutral. The runtime combines poses from each fighter’s existing pack where a dedicated sequence was missing.

## Limits

These checks cover the listed moves, inputs and matchups. Six of 27 character-specific assist configurations have passed so far. Further tests are needed for other body sizes, heights, corner setups and team combinations. Joe can hit a larger opponent again after air recovery. Those extra contacts can be blocked.
