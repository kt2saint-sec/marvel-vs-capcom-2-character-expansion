# Nine-fighter expansion for Linux

The archive contains the Linux game program, SDL3, a launcher and license notices.
Supply your own game data. You can play the base port without the nine guest packs.

## First launch

1. Unpack the whole archive into a new folder. Open a terminal there. Run
   `chmod +x play umvc2` if your archive tool dropped executable permissions.
2. Place an existing UMVC2 import in `data/` beside `play`, with `data/manifest.txt`
   and its subfolders intact. To import instead, run the following with your own
   **USA Marvel vs. Capcom 2** and **Japanese Capcom vs. SNK 2** Dreamcast images
   in that order. Both discs are required even in base mode.

   ```sh
   ./play --prepare "/path to/MVC2.chd" "/path to/CVS2.chd"
   ```

3. If you have the **Dreamcast R21 expansion**, run this once with Python 3.11+
   and the original R21 folder or its Track 3 BIN. The importer reads your local
   mod, verifies all 18 files and creates a new `guests/` folder. It leaves
   existing folders alone. Keep the included `source/` directory in place.

   ```sh
   ./play --import-r21 "path to/roster-v10r21"
   ```

   If you already have the native R21 `.art` and `.dat` pairs, place them in `guests/`
   beside `play`. Each of these nine lowercase names needs both files, for
   example `guests/terry.art` and `guests/terry.dat`.

   ```text
   terry  kyo  iori  rock  geese  joe  haohmaru  rugal  zero
   ```

   The disc importer only builds the base data. It does not produce these packs.
4. Choose a row below. Run the check first, then start the game.

   | Mode | Check without opening a window | Play |
   | --- | --- | --- |
   | All nine R21 guests | `./play --check` | `./play` |
   | Base port | `./play --check --base` | `./play --base` |

## Find the guests

With default controls press **1** for Start, then **Left** and **Z** for Training.
Press **Down** and **Z** to choose **Ultimate**. From the initial Player 1
cursor, press **Up twice** and **Right four times** for Terry. Confirm with **Z**,
choose an assist and finish choosing your team.

The rightmost column holds Geese, Joe, Haohmaru, Ultra Rugal and Zero from top
to bottom. One column left, Iori and Terry occupy the top two slots and Kyo and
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
