# Zero in Ultimate on Linux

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
