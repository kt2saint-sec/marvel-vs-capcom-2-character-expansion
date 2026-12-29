# Zero in Ultimate on Linux

## Playtest 2.10 · Zero’s Rekkoha recovery

Zero can move **17 frames sooner** after Rekkoha. In the same match against Ryu, Zero went from recovering 16 frames later to moving one frame earlier.

**Try it** · Facing right, enter ↓ ↘ → + LP + HP. Hold forward as the pillars fade, then try tapping LP instead on the next attempt. Repeat after LP → LK → HP. Reverse the directions when facing left.

The super still costs one bar. Against Ryu it dealt 40 damage over 30 hits on its own and 63 damage over 35 hits after LP → LK → HP. Blocking from the start prevented all damage.

[Recovery tests](native/PLAYTEST.md)

## Playtest 2.9 · Zero’s proportions and combos

Zero’s in-match sprite is about 14% smaller. He still stands taller than Mega Man. His boots stay on the floor and his saber keeps its reach. The change also covers his shadow, dash trails, Sougenmu double and body hurtboxes.

**Try the air combo**  LP → LK → ↓ + HP → jump forward → LP → LK → HP → HK. Zero stays beside the opponent through the spin. Against Ryu this landed seven hits for 64 damage.

**Try the super cancel**  LP → LK → HP, then ↓ ↘ → + LP + HP on the third cut. Rekkoha kept all 35 hits for 63 damage and one bar against Ryu on both sides. Reverse the directions when facing left.

Down-forward + HP also launches. In a super jump, down + HP reverses the spin before HK. For the three-bar finish, replace both punches with both kicks in the standing combo. Genmu Zero gave six hits for 75 damage in this test.

[Timing and match results](native/PLAYTEST.md) · [Download](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/latest)

## Playtest 2.3 · Dash trails and super wind-ups

Read the inputs facing right. Mirror the arrows on the other side. Use one attack button for Hienkyaku. Both punches together activate Sougenmu when you have meter.

| Motion | Ground | Air |
| --- | --- | --- |
| ↓ ↙ ← + light kick | Short dash | Drop straight down |
| ↓ ↙ ← + heavy kick | Long dash | Travel forward |
| ↓ ↙ ← + either punch | Rise forward | Rise forward |
| ↓ ↘ → + both kicks | Genmu Zero, three bars | Ground only |
| ↓ ↘ → + both punches | Rekkoha, one bar | Ground only |
| ↓ ↙ ← + both punches | Sougenmu, one bar | Sougenmu, one bar |

Watch for a low draw, a raised saber during the flash, then the level-three swing and crescent. Rekkoha moves the charge from glove to ground. During Sougenmu the delayed double appears translucent green. In Ultimate Versus against Ryu, Genmu Zero landed once for 55 with three bars. Rekkoha landed 30 times for 40 with one bar. After Sougenmu, a heavy punch with the double landed five hits for 23. The same tests passed on both player sides.

Hienkyaku’s blue-green afterimages distinguish movement from the violet Raikousen dash and its delayed lightning. The dive feint leaves a ring. The attacking dives light up the blade. At the top of a rising dash the camera can still crop Zero. The trail follows the existing movement and adds no attack boxes.

## Playtest 2.2

Use forward + HP outside throw range for three cuts. At close range, the same input throws. In a jump, HP spins one way and down + HP spins the other. The saber leaves a green trail, and a brighter edge marks the active side of the swing. The new poses keep the same contact windows.

**Rekkoha** · Quarter-circle forward + both punches. The three rising pillars still deal 30 hits for 40 damage against Ryu at the tested spacing. The first-to-last hit interval dropped from 186 to 47 sampled ticks. Ryu recovered 16 ticks before Zero. The five light punches that used to extend the combo to 35 could all be defended. [Reproduction and results](native/PLAYTEST.md)

**Team damage** · Faster pulses can catch more of the opponent’s movement. The following tests used Ruby Heart on stage 102, starting with five bars. These are totals for the full sequence at the tested spacing.

| Sequence | Bars spent | 2.1 damage | 2.2 damage |
| --- | ---: | ---: | ---: |
| Zero, Ryu and Ken together | 3 | 39 | 54 |
| Ryu into Zero | 2 | 32 | 52 |
| Zero into Ryu | 2 | 50 | 60 |

## Earlier Linux checks

These results come from local Versus matches in the Linux fork, gameplay revision `423402f`. The [showcase videos](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=zero) show the Dreamcast R21 mod in Flycast. The Linux candidate is still in testing.

Read directions facing right and mirror them when facing left. LP and HP mean light and heavy punch. LK and HK mean light and heavy kick. PP means both punches, KK means both kicks. Damage below is the observed change on a 144-point life bar.

| Input | Result in the Linux build |
| --- | --- |
| ↓ ↘ → + PP | Rekkoha used one bar and landed 30 hits for 40 against Cable. Holding back blocked the entire attack. |
| ↓ ↘ → + KK | Genmu Zero used three bars and dealt 55 in one hit against Cable. |
| ↓ ↙ ← + PP | Sougenmu used one bar. The delayed double contributed to a five-hit HP sequence for 23 against Cable. Air activation and landing also worked. |
| LP → LK → ↓ + HP → jump forward → LP → LK | The rising saber launched Terry into a five-hit combo for 49. |
| Back + HP at close range | The reverse Buster throw caught Ryu and released once for 16. |
| → ↓ ↘ + LP, kick or HP | Ryuenjin landed one, three or five hits against Haohmaru for 13, 15 or 20. The heavy version did one point of chip damage on guard. |
| ↓ ↘ → + LP, kick or HP | Hadangeki dealt 13, 13 or 20 against Haohmaru at close range. |
| ↓ ↙ ← + LK, HK or punch | Hienkyaku used the short, long or rising route. All three air variants also recovered. |
| In air, ↓ ↘ → + kick, LP or HP | Sentsuizan feinted or dove steeply or forward. Both dives connected and recovered. |
| In air, → ↓ ↘ + LP, kick or HP | Raikousen used the descending, horizontal or rising route. The descending move now keeps Zero visible on landing. |
| ↓ ↘ → + assist 1 or 2 | Each snapback spent one bar, dealt 10 and forced the corresponding reserve into play. |
| Call Zero as Alpha, Beta or Gamma | Ryuenjin, Hadangeki and Shippuga dealt 20, 13 and 15 against Haohmaru. All three withdrew. |

Walking and ground dash speed increased by about 3%. This change leaves the attack timing alone. Some tests cover a single matchup. [Open issues and retests](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues?q=is%3Aissue+Zero) track remaining work.
