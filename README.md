# Marvel vs. Capcom 2 Character Expansion

[Watch the Flycast showcase](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/) · [Download the 90-second reel](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/download/r21/Flycast-R21.mp4) · [Get the R21 tools](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/download/r21/R21-tools.zip)

A work-in-progress Dreamcast mod. Zero opens with a 29-hit Rekkoha. Each team has three individual super demonstrations in Versus and a Team Hyper Combo in Training. The final two clips show Zero's Sougenmu into Hadangeki and his three-bar Genmu Zero. These are separate takes played in Flycast on the same R21 build. All clips are silent, run at 640 × 480 and 60 fps, and contain flashing effects.

| Team | Lead | Second | Third | Training |
| --- | --- | --- | --- | --- |
| 01 | [Zero · Rekkoha](media/zero.mp4) | [Kyo · Aragami into rush](media/kyo.mp4) | [Iori · Ya Otome](media/iori.mp4) | [Team Zero](media/team-zero.mp4) |
| 02 | [Terry · Power Geyser](media/terry.mp4) | [Rock · Deadly Rave](media/rock.mp4) | [Joe · Hurricane Tiger](media/joe.mp4) | [Team Terry](media/team-terry.mp4) |
| 03 | [Geese · Raging Storm](media/geese.mp4) | [Haohmaru · Tenha Fuujin Zan](media/haohmaru.mp4) | [Ultra Rugal · Genocide Heaven](media/rugal.mp4) | [Team Geese](media/team-geese.mp4) |

[Zero · Sougenmu](media/sougenmu.mp4) · [Zero · Genmu Zero](media/genmu.mp4)

## Installation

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
