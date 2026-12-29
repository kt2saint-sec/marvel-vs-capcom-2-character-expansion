# Linux Playtest 2.12 · Dante Alpha and two character previews

**Dante is playable in Alpha.** Look for his cyan label on Ultimate select. The new artwork follows him from character select into battle. Try Million Dollars, launch into Sky Dance, or activate Devil Trigger and take the fight into the air.

**Vergil and Phoenix are under construction.** Hover over their tiles to see their new portraits. The yellow labels and padlocks mark preview slots. Neither fighter can join a team yet.

Keep the matching `extra/` folder beside `play`. The launcher uses the new packs even if you still have older copies of these three fighters in `guests/`. It leaves your files alone. Supply your own game data. Add your R21 packs to play the original nine guests.

**Playtest 2.11 · Joe’s launch reactions and landings**

Choose Zero against Joe. From close range, press LP → LK → down-forward + HP, jump forward and press LP → LK → HP → HK. The counter should reach seven. Reverse directions when facing left.

Then play as Joe. Tap down, then up, and press HK early. Watch Joe change pose as he comes down. Try ↓ + HP into a forward jump and LP → LK → LP → LK → HP against Ryu. Joe should land after the sixth hit.

**Playtest 2.10 · Zero’s Rekkoha recovery**

Zero can move **17 frames sooner** after Rekkoha. In the same match against Ryu, Zero went from recovering 16 frames later to moving one frame earlier.

**Try it** · Facing right, enter ↓ ↘ → + LP + HP. Hold forward as the pillars fade, then try tapping LP instead on the next attempt. Repeat after LP → LK → HP. Reverse the directions when facing left.

**Playtest 2.9 · Zero’s proportions and combos**

Zero’s in-match sprite is about 14% smaller. He still stands taller than Mega Man. His boots stay on the floor and his saber keeps its reach. The change also covers his shadow, dash trails, Sougenmu double and body hurtboxes.

**Try the air combo**  LP → LK → ↓ + HP → jump forward → LP → LK → HP → HK. Zero stays beside the opponent through the spin. Against Ryu this landed seven hits for 64 damage.

**Try the super cancel**  LP → LK → HP, then ↓ ↘ → + LP + HP on the third cut. Rekkoha kept all 35 hits for 63 damage and one bar against Ryu on both sides. Reverse the directions when facing left.

**Playtest 2.8** · Shadow Lady and Zero

With Shadow Lady facing right, enter ↓ ↘ → + LP or HP, then ↓ ↘ → + LP + HP during contact. The laser costs one bar. A missed Drill cannot cancel. A blocked Drill can cancel, and the defender can keep blocking. Zero now kicks forward through contact when you tag him in at the wall.

**Playtest 2.6** · [Two new combo routes](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/blob/linux-twelve-2-6/linux/native/PLAYTEST.md)

- **Joe** · Sweep with ↓ + HK, then enter ↓ ↘ → + LP + HK. Hurricane Tiger picks the opponent up into all twelve punches, both winds and the rising kick. With the sweep, that’s **16 hits for 45 damage** and one bar against Ryu.
- **Ryu to Haohmaru** · Put Haohmaru in the first reserve slot. Use ↓ ↘ → + both punches with Ryu, then repeat the motion as the beam connects to switch supers. Two beam hits and all fifteen sword hits make **17 hits for 29 damage** and two bars against Ryu.

**Playtest 2.5** · Pick Ultra Rugal, Haohmaru and Joe. Call Haohmaru just before two crouching light kicks, launch with down + HP, jump up-forward and press LP → LK → LP → LK → HP. See [all three assist routes](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/blob/linux-twelve-2-6/linux/native/PLAYTEST.md).

**Geese in 2.4** · Use all twelve fighters or the R21 roster. With Geese at close range, press LP → LK → HP, then roll down, down-forward, forward and press HP. Both waves should connect. For a command throw, roll down, down-back, back and press one attack button.

## First launch

1. Unpack the whole archive into a new folder. Open a terminal there. Run
   `chmod +x play umvc2` if your archive tool dropped executable permissions.
2. Place an existing UMVC2 import in `data/` beside `play`, with `data/manifest.txt`
   and its subfolders intact. To import instead, run the following with your own
   **USA Marvel vs. Capcom 2** and **Japanese Capcom vs. SNK 2** Dreamcast images
   in that order. Both discs are required even in base mode.

   ```sh
   ./play --prepare "MVC2.chd" "CVS2.chd"
   ```

   To play Dante and browse both previews with just the game data, run `./play --trio`.

3. For the full roster, import the **Dreamcast R21 expansion** once with Python 3.11+
   and the original R21 folder or its Track 3 BIN. The importer reads your local
   mod, verifies all 18 files and creates a new `guests/` folder. It leaves
   existing folders alone. Keep the included `source/` directory in place.

   ```sh
   ./play --import-r21 "roster-v10r21"
   ```

   If you already have the native R21 `.art` and `.dat` pairs, place them in `guests/`
   beside `play`. Each of these nine lowercase names needs both files, for
   example `guests/terry.art` and `guests/terry.dat`.

   ```text
   terry  kyo  iori  rock  geese  joe  haohmaru  rugal  zero
   ```

   The launcher checks the nine pairs and combines them with the three bundled packs at launch. It leaves your files intact. The matching trio files in `extra/` always take priority.

   The retail discs supply the base game. The original nine require R21 or an existing set of native pairs. Owners of the matching R16 files can use the [R21 upgrade tools](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/tag/r21) first.

4. Choose a row below. Run the check first, then start the game.

   | Mode | Check without opening a window | Play |
   | --- | --- | --- |
   | Nine R21 guests, Dante and two previews | `./play --check` | `./play` |
   | Dante and two previews | `./play --trio --check` | `./play --trio` |
   | Original nine R21 guests | `./play --r21 --check` | `./play --r21` |
   | Base port | `./play --check --base` | `./play --base` |

## Shadow Lady

With the full roster, place the five files from your compatible local US MVC1 fighter import in `guests/` beside the launcher. Run `./play --check` and look for **Shadow Lady (five imported files)**.

```text
native-cpu.bin    native-clips.bin    native-poses.bin
native-sounds.bin    shadow-lady.art
```

Open Training, choose Ultimate and move **down five times from Ruby Heart**. Confirm Shadow Lady, then choose her assist. She has her own select card and health-bar portrait. Her moves use the original local action, animation and sound data.

## Find the guests

With default controls press **1** for Start, then **Left** and **Z** for Training.
Press **Down** and **Z** to choose **Ultimate**. From the initial Player 1
cursor, press **Up twice** and **Right four times** for Terry. Confirm with **Z**,
choose an assist and finish choosing your team.

The rightmost column holds Phoenix, Geese, Joe, Haohmaru, Ultra Rugal, Zero, Dante and Vergil from top to bottom. One column left, Iori and Terry occupy the top two slots and Kyo and
Rock the bottom two. Arrow keys move, **A/S** punch, **Z/X** kick, **D/C** call
assists and **Escape** goes back. Change controls in **Option Mode → Controls**.

## Updates and requirements

Close the game, extract the next release in a new folder and move your `data/`
and `guests/` folders across. To keep them elsewhere set `MVC2_DATA` and
`MVC2_EXPANSION_DIR` to the respective directories. Saves and settings stay in
`${XDG_DATA_HOME:-$HOME/.local/share}/umvc2-expansion/`. Back up `savegame.bin`
and `umvc2.cfg` there. The game starts in local mode.

Use Linux on x86 with Python 3.8+ and 32-bit glibc 2.36 or newer. On x86-64,
enable i386 compatibility. The launcher checks the native loader, imported data
and selected packs. A working desktop and 32-bit display and audio libraries
for SDL are also needed for play. See [notices and source](NOTICE.md).
