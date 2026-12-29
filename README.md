# Ultimate Marvel vs. Capcom 2 · Character Expansion

**[Playtest 2.12](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/)** · [Release notes](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/latest) · [All 12 videos](VIDEOS.md) · [Playtest results](linux/native/PLAYTEST.md) · [Report a bug](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/new?template=playtest.yml)

| [![Download Windows ZIP](windows/download.svg)](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/latest/download/umvc2-expansion-windows-x86.zip) | [![Download Linux TAR.GZ](linux/download.svg)](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/latest/download/umvc2-expansion-linux-i386.tar.gz) |
| :--- | :--- |
| Extract All and run **Play.cmd**. Windows x86, tested under Wine. Native Windows 11 testing is pending. | Extract the archive and run **`./play --trio`**. Linux i386, tested on Linux. |
| [Windows setup](windows/README.md) · [SHA-256](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/latest/download/SHA256SUMS-windows.txt) | [Linux setup](linux/native/distribution/README.md) · [SHA-256](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/latest/download/SHA256SUMS) |

**Dante is playable in Alpha.** Select him in Ultimate Training or Versus. Vergil and Phoenix have new full-color portraits marked **Under Construction**. Both slots are locked. Both builds use the same guest code and artwork.

Bring your own game data. Both downloads include Dante and the two previews. For **Terry, Kyo, Iori, Rock, Geese, Joe, Haohmaru, Ultra Rugal and Zero**, add your nine [R21 guest pairs](tools/r21_import/USAGE.md). The optional Shadow Lady import is available on Linux.

## Latest videos

| [Dante First Look · 1:13](https://www.youtube.com/watch?v=nGL6Dcj6tyY) | [Zero + Tron Bonne · 2:30](https://www.youtube.com/watch?v=FqO_N66_vOU) |
| --- | --- |
| [![Dante preview](https://i.ytimg.com/vi/nGL6Dcj6tyY/maxresdefault.jpg)](https://www.youtube.com/watch?v=nGL6Dcj6tyY) | [![Zero and Tron](https://i.ytimg.com/vi/FqO_N66_vOU/maxresdefault.jpg)](https://www.youtube.com/watch?v=FqO_N66_vOU) |
| [Sky Dance changes at 1:03](https://www.youtube.com/watch?v=nGL6Dcj6tyY&t=63s) · 8 hits to 11 | [Uncut gameplay from 0:48](https://www.youtube.com/watch?v=FqO_N66_vOU&t=48s) · Tron traps and air routes |

[Watch Nine Fighters & Assists](https://www.youtube.com/watch?v=Mt0GY8rIZ9o) · [All nine individual assist clips](VIDEOS.md) · [YouTube channel](https://www.youtube.com/@kt2saint-sec/videos). The videos contain flashing effects.

## What changed in 2.12

- **Dante** uses new ground and air textures, a solo super portrait and new effects. Against Haohmaru, Million Dollars reached 31 hits for 54 damage. The launcher into Sky Dance reached 11 hits for 38. [Inputs and test results](linux/native/PLAYTEST.md#playtest-212-results)
- **Vergil and Phoenix** can be highlighted on either side. Both controllers reject confirmation, and random selection and timeout skip these slots.
- **Windows** now has a packaged offline build. [Windows test scope and installation](windows/README.md) · [Build from source](windows/BUILD.md)
- **Linux** loads the included artwork from `extra/` even when older copies are present in `guests/`. [Linux changes](linux/PATCH_NOTES.md)

## Quick start

Choose a fresh writable folder for either platform. Reuse the complete PC port `data` folder or import your own Dreamcast discs, Marvel vs. Capcom 2 (USA) and Capcom vs. SNK 2 (Japan).

- **Windows** → run [Play.cmd](windows/README.md) after extraction. With no prepared data, follow Disc Setup. Keep the bundled `guests` folder intact when adding your nine R21 pairs.
- **Linux** → use the [Linux setup guide](linux/native/distribution/README.md). With prepared data, launch `./play --trio` for Dante and the previews or `./play` with the nine R21 packs.

From the title screen, press **1** for Start, then **Left → Z → Down → Z** for Ultimate Training. On the full board, Dante is the second tile from the bottom in the rightmost column.

<details>
<summary>Linux import commands and Git launcher</summary>

Extract the download and open a terminal beside `play`. On x86-64 enable 32-bit support. Use your USA MVC2 and Japanese CvS2 Dreamcast images for the first command and Python 3.11+ for the second. Skip each import if you already placed its corresponding `data/` or `guests/` folder beside the launcher.

```sh
./play --prepare "MVC2.chd" "CVS2.chd"
./play --import-r21 "roster-v10r21"
./play --check
./play
```

**Prefer Git?** Run the following, then use the commands above inside `linux/`. The first command you run with `./play` downloads and verifies the pinned build. Later launches work offline. To update, pull the main branch with `git pull --ff-only`.

```sh
git clone --depth 1 https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion.git
cd marvel-vs-capcom-2-character-expansion/linux
```

</details>

<details>
<summary>Earlier playtests · Joe, Zero, Geese, Terry and the rest of the roster</summary>

### Linux Playtest 2.11 · Joe’s launch reactions and landings

Joe can now take follow-up hits on the way up. With the same inputs against Joe, Zero went from three hits to seven, Terry from three to six in the corner, and Ultra Rugal from four to nine with Haohmaru’s assist.

After an early jumping attack, Joe now changes pose as he descends. A missed attack ends at the floor, and Joe lands normally after his own air combo. [See the before and after results](linux/native/PLAYTEST.md#playtest-211-results).

### Linux Playtest 2.10 · Zero’s Rekkoha recovery

Zero can move **17 frames sooner** after Rekkoha. In the same match against Ryu, Zero went from recovering 16 frames later to moving one frame earlier.

**Try it** · Facing right, enter ↓ ↘ → + LP + HP. Hold forward as the pillars fade, then try tapping LP instead on the next attempt. Repeat after LP → LK → HP. Reverse the directions when facing left.

### Changes in 2.9

Zero’s in-match sprite is about 14% smaller. He still stands taller than Mega Man. His boots stay on the floor and his saber keeps its reach. The change also covers his shadow, dash trails, Sougenmu double and body hurtboxes.

**Try the air combo**  LP → LK → ↓ + HP → jump forward → LP → LK → HP → HK. Zero stays beside the opponent through the spin. Against Ryu this landed seven hits for 64 damage.

**Try the super cancel**  LP → LK → HP, then ↓ ↘ → + LP + HP on the third cut. Rekkoha kept all 35 hits for 63 damage and one bar against Ryu on both sides. Reverse the directions when facing left.

[Zero’s moves](linux/zero.md) · [Timing and test results](linux/native/PLAYTEST.md)

### Changes in 2.8

**Shadow Lady** can cancel light or heavy Miracle Drill into Big Bang Laser. The laser reaches the screen edge on the opening hit and finishes 19 frames sooner. Against Ryu, it deals 35 damage over 11 hits. Forward + HP keeps Shadow Lady’s own charge and release poses.

**Zero** kicks forward on tag-in, including against a cornered opponent. Both Zero and Shadow Lady launch Ryu and Cable into the full spin on a clean tag. Holding back still blocks the kick.

With Shadow Lady facing right, enter ↓ ↘ → + LP or HP, then ↓ ↘ → + LP + HP during contact. The laser costs one bar. A missed Drill cannot cancel. A blocked Drill can cancel, and the defender can keep blocking.

### Changes in 2.7

Shadow Lady is selectable in Ultimate with a compatible local MVC1 import. All five specials and three supers use their original move handlers. Blocking works with a held direction or Training’s Always Guard. Big Bang Laser uses the full widescreen viewport. Final Mission shows the ground impact for Hulk, Strider and Venom. Linux audio retries through PulseAudio when the 32-bit ALSA default cannot open.

[Installation and selection](linux/native/distribution/README.md#shadow-lady) · [Inputs and tests](linux/native/PLAYTEST.md)

### Changes in 2.6

**[Read the patch notes for the nine guests and Dante, plus two previews](linux/PATCH_NOTES.md)** · [Zero’s inputs and team damage](linux/zero.md) · [Report a playtest issue](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/new?template=playtest.yml)

- **Joe** · Sweep with ↓ + HK, then enter ↓ ↘ → + LP + HK. Hurricane Tiger picks the opponent up into all twelve punches, both winds and the rising kick. With the sweep, that’s **16 hits for 45 damage** and one bar against Ryu.
- **Ryu to Haohmaru** · Put Haohmaru in the first reserve slot. Use ↓ ↘ → + both punches with Ryu, then repeat the motion as the beam connects to switch supers. Two beam hits and all fifteen sword hits make **17 hits for 29 damage** and two bars against Ryu.

[See the input timings and guard tests](linux/native/PLAYTEST.md)

### Changes in 2.5

- **Ultra Rugal** walks 12.5% faster in both directions. His close launcher now lets you follow the first hit into the air. Try down + HP or down-forward + HP, then up-forward.
- **Haohmaru** keeps his walk speed. The long pauses between sword strikes are shorter. His quarter-circle forward + both punches now lands the last rising cut midscreen.
- **Joe** has visible wind-up streaks, knee flames, a descending heel arc and punch trails. His smaller winds fade on impact and the moving wind stops after 17 blocks at the wall.
- **Snapbacks** from these three fighters can be blocked on startup. A clean hit still brings in the selected reserve.

[Try the three nine-hit assist combos](linux/native/PLAYTEST.md)

### Changes in 2.4

- **Geese** can combo into both hits of Double Reppuken from midscreen. Try LP → LK → HP → quarter-circle forward + HP. His four quarter-circle-back grabs now follow the lift through the slam or shoulder toss. [See the inputs and damage](linux/native/PLAYTEST.md).

### Changes in 2.3

- **Zero** leaves a blue-green trail on all six quarter-circle-back routes. His level three now shows the draw, charge and swing before the crescent. Rekkoha, Sougenmu and his specials have new effects.
- **Terry** keeps the opponent close after a grounded HK throw. The opponent has to get up before moving again.
- **Returning players** get the corrected Dante, Vergil and Phoenix menu poses and names, Terry’s double jump, Joe’s corner projectile alignment and Geese’s close grabs and counters.

</details>

## Dreamcast footage

[![Nine guest fighters in action in the Dreamcast R21 mod. Open the Flycast video player.](preview/roster.gif)](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/#watch)

**[▶ Watch the Flycast showcase](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/#watch)**　·　[90-second reel](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/download/r21/Flycast-R21.mp4)　·　[Get the R21 tools](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/download/r21/R21-tools.zip)

Zero opens with a 29-hit Rekkoha. Watch nine guest fighters take turns on point, then call all three members of each team into a Team Hyper Combo. The recordings are from **Dreamcast R21 running in Flycast**. They’re silent, run at 60 fps and contain flashing effects.

## Native PC port and playtest coverage

**[djultra64](https://github.com/djultra64) created [Ultimate Marvel vs. Capcom 2](https://github.com/djultra64/UMVC2)**, the native PC port that makes this expansion possible. Thank you for bringing the game to Windows and Linux. The port builds on the Dreamcast and NAOMI work of [gibletto and contributors](https://github.com/gibletto/mvc2-naomi-dc).

**[Native Linux source and build instructions](linux/native/README.md)** · The patch covers all 12 guest fighters. The [R21 importer and regression tests](tools/r21_import/USAGE.md) use separately supplied game data.

Our fork combines the nine Dreamcast guests with Dante and two preview slots. You can [follow the bugs and retests](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues) or [report a playtest issue](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/new?template=playtest.yml).

[![Linux playtest coverage for selection, entrances, taunts, wins, tag attacks, snapbacks, supers and character-specific assists](linux/progress.svg)](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/#progress)

Each bar counts a specific in-game test. In Linux testing, Zero landed a five-hit launcher combo and all three assists. He can use Rekkoha, Genmu Zero and Sougenmu. [See Zero’s inputs and results](linux/zero.md).

**[Entrances, taunts and wins](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/48#issuecomment-8141726254)** · All nine fighters passed all three checks in Linux Versus. Terry and Joe now use their own taunts, and Joe has his original win pose.

**Linux Playtest 1 · Original nine** · All 22 solo supers spent the expected meter and returned to neutral. Eight follow-up sequences stayed connected against a late block. All 56 directional ground and air throw inputs passed from both player sides. [See the move list, test conditions and remaining limitations](linux/native/PLAYTEST.md).

**Tag-in update** · All nine R21 guests use their own entry attacks in the public Linux build. Each hit once from either slot on both player sides. Blocking cost no health. [Read the test results](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/27#issuecomment-8141540121) or [inspect the importer](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/tree/linux/fighter-importer/tools/r21_import). Each guest also landed a quarter-circle-forward special and super after tagging in. Assist and matchup checks are ongoing.

[View the test criteria and counts](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/#progress) · [Linux playtest footage](linux/evidence/README.md) · [Progress data](linux/progress.json)

## Pick a fighter or team

Select an image to open its video. Each row ends with the team in Training.

| Lead | Second | Third | Team Hyper Combo |
| :---: | :---: | :---: | :---: |
| [![Zero in action](media/zero.jpg)](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=zero)<br>**[Zero](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=zero)**<br>Rekkoha | [![Kyo Kusanagi in action](media/kyo.jpg)](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=kyo)<br>**[Kyo Kusanagi](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=kyo)**<br>Aragami → Rush super | [![Iori Yagami in action](media/iori.jpg)](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=iori)<br>**[Iori Yagami](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=iori)**<br>Ya Otome | [![Team Zero in action](media/team-zero.jpg)](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=team-zero)<br>**[Team Zero](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=team-zero)**<br>Zero · Kyo · Iori |
| [![Terry Bogard in action](media/terry.jpg)](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=terry)<br>**[Terry Bogard](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=terry)**<br>Power Geyser | [![Rock Howard in action](media/rock.jpg)](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=rock)<br>**[Rock Howard](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=rock)**<br>Deadly Rave | [![Joe Higashi in action](media/joe.jpg)](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=joe)<br>**[Joe Higashi](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=joe)**<br>Hurricane Tiger | [![Team Terry in action](media/team-terry.jpg)](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=team-terry)<br>**[Team Terry](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=team-terry)**<br>Terry · Rock · Joe |
| [![Geese Howard in action](media/geese.jpg)](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=geese)<br>**[Geese Howard](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=geese)**<br>Raging Storm | [![Haohmaru in action](media/haohmaru.jpg)](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=haohmaru)<br>**[Haohmaru](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=haohmaru)**<br>Tenha Fuujin Zan | [![Ultra Rugal in action](media/rugal.jpg)](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=rugal)<br>**[Ultra Rugal](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=rugal)**<br>Genocide Heaven | [![Team Geese in action](media/team-geese.jpg)](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=team-geese)<br>**[Team Geese](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=team-geese)**<br>Geese · Haohmaru · Ultra Rugal |

**More Zero footage**　[Sougenmu into Hadangeki](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=sougenmu) · [Three-bar Genmu Zero](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/?clip=genmu)

## Installation

These instructions cover **Dreamcast R21 in Flycast**. For Windows or Linux, use the [quick start](#quick-start).

**You need an existing compatible expansion.** The tools upgrade the R16 five-file build or rebuild from the original combined Zero v10 development project. A retail game alone cannot supply the imported characters. The release contains Python source, no game images, extracted sprites, sound banks, emulator or saves. The tools preserve the underlying roster and update the nine guest slots shown here.

### From the R16 expansion

1. Unpack [R21-tools.zip](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/download/r21/R21-tools.zip) outside the game directory. Open a terminal in the extracted folder that contains both `upgrade` and `builder`. Use Python 3.11 or newer. No pip packages are required for this method.
2. Keep the original USA Dreamcast GDI, CUE and three BINs together with their original names. Allow 1.3 GB of free space. Choose an unused output folder under an existing parent. Replace the example paths below with your paths.

```bash
python3 -IB upgrade/upgrade.py "/games/roster-v10r16" "/games/roster-v10r21"
python3 -IB upgrade/upgrade.py "/games/roster-v10r21" --verify
```

3. Start Flycast and open `Marvel vs. Capcom 2 (USA).gdi` from the new folder. Start from a fresh boot. Loading an older save state restores code and art from that earlier version. Keep the R16 folder for rollback.

The [upgrader](upgrade/upgrade.py) verifies the five inputs, applies the source changes in a temporary copy, rebuilds sector checks and publishes the output folder only after all five files match. An unexpected version or an existing output directory stops the upgrade.

| Track 3 | Expected SHA-256 |
| --- | --- |
| R16 input | `2add077cedf954c163d0a6a08cfcbea3f46e433320f632c150e8bbce750905de` |
| R21 output | `a42f9e6e9cc08345b4fa817de923ec872e997d6d378a13152ba3d74105126008` |

### From the original v10 project

For developers who already have the combined Zero v10 project, the [full builder](builder/rebuild.py) requires its original tools and tests, the local `build/mvc2-all-characters-zero-v10` image and build report, verified USA Track 3, the CvS2 Japan donor exports and the project's sprite encoder. See [input hashes](builder/manifest.json) and [project dependencies](builder/rebuild_v10r6.py). Use a trusted local project because the builder imports its Python modules. Allow 4.5 GB free.

```bash
python3 -IB builder/rebuild.py "/projects/expansion" --build "/games/r21-from-source"
python3 -IB builder/rebuild.py "/projects/expansion" --verify "/games/r21-from-source"
```

## Source guide

The patch source includes [Zero's move routing](builder/zero_controls18.py), [Terry's cancels](builder/repair_wave_cancel14.py), [Kyo's rekka timing](builder/repair_rekka16.py), [Iori's Ya Otome grip sequence](builder/repair_ya.py), [Rock and Joe's finishers](builder/repair_rave15.py), [Geese's Raging Storm effects](builder/repair_storm19.py), [Haohmaru and Ultra Rugal's presentation](builder/presentation_art.py), [air dash rules](builder/repair_air17.py), [movement](builder/repair_jump19.py), [super backgrounds](builder/repair_blue18.py), [colors](builder/alternate_palettes20.py) and [damage adjustments](builder/repair_power.py). The underlying game, original development checkout and donor resources are separate prerequisites.

Both paths produced matching R21 game files. The recordings demonstrate specific moves and team combinations. Other routes and matchups still need testing. This independent fan project is unaffiliated with the original publishers. Site typography uses [Lato under the Open Font License](fonts/OFL.txt).
