# Ultimate Marvel vs. Capcom 2 · Windows playtest 2.12

**[Download the Windows ZIP](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/latest/download/umvc2-expansion-windows-x86.zip)** · [SHA-256 checksum](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/latest/download/SHA256SUMS-windows.txt) · [Watch gameplay](https://kt2saint-sec.github.io/marvel-vs-capcom-2-character-expansion/#videos) · [Linux setup](../linux/native/distribution/README.md)

**Dante is playable in Alpha.** Vergil and Phoenix have **Under Construction** portraits you can preview on the Ultimate select screen. You can’t add them to a team yet. Zero and the other eight R21 guests require your own fighter packs.

This is a 32-bit Windows executable for offline play. It has been tested under Wine on Linux. A native Windows 11 playtest is still pending.

## Install and play

1. Use **Extract All** on the ZIP. Choose a new folder where you can save files. Keep `Play.cmd`, `umvc2.exe`, both DLLs, `umvc2.cfg` and `guests` together.
2. **Already have the PC port set up?** Copy your complete `data` folder beside `Play.cmd`. Check that `data\manifest.txt` is there. A complete two-disc import skips Disc Setup.
3. Double-click **`Play.cmd`**. If Disc Setup opens, select your own Dreamcast copies of **Marvel vs. Capcom 2 (USA)** first and **Capcom vs. SNK 2 (Japan)** second. The ZIP contains no game discs or imported game data. Use a CHD, a GDI or CUE with its tracks, a track 3 ISO or an extracted disc folder.
4. To try Dante, press **1** at the title screen, then **Left**, **Z** for Training and **Down**, **Z** for Ultimate. Look for **Dante** with the cyan **Alpha** label in the rightmost column. Press **Z**, choose an assist and finish picking your team.

Use the arrow keys to move, **A/S** to punch, **Z/X** to kick and **D/C** for assists. **Escape** goes back. Change bindings in **Option Mode → Controls**.

## Add the original nine guests

Copy your matching native `.dat` and `.art` files into `guests` beside the bundled files. For example, Zero needs both `guests\zero.dat` and `guests\zero.art`. The nine filenames start with `terry`, `kyo`, `iori`, `rock`, `geese`, `joe`, `haohmaru`, `rugal` and `zero`.

Keep all files included in the ZIP. When updating, back up `savegame.bin`, extract the new version to a fresh folder and copy over only your imported data and R21 pairs. Launch through **`Play.cmd`** each time.

## What was verified

The published ZIP contains the offline Windows x86 executable, two runtime DLLs, the launcher and its configuration, 14 guest files, source and notices. It excludes retail game data and the original nine R21 packs.

Under Wine, Disc Setup imported both Dreamcast discs. All 831 output files matched the Linux import. The Windows game opened from an extracted folder with spaces in the path. It rejected both preview picks, let Dante choose an assist and entered Training. Dante landed the opening attack against Ryu with the bundled guests and against Joe after adding the nine R21 pairs.

The Windows executable SHA-256 is `c784c13ee966cb2de5fa8f9d2e5099ef1df898ec5c1a032cd2833944f71f3d1c`. Verify the whole ZIP against `SHA256SUMS-windows.txt`. From PowerShell in your download folder, run

```powershell
Get-FileHash .\umvc2-expansion-windows-x86.zip -Algorithm SHA256
```

[Watch the published gameplay](../VIDEOS.md) · [Linux move checks](../linux/native/PLAYTEST.md) · [Send Windows feedback](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/new?template=playtest.yml)

## Troubleshooting and feedback

- **Missing files at launch** — Extract the whole ZIP again. Check that `SDL3.dll`, `libwinpthread-1.dll` and `guests` are beside `Play.cmd`.
- **Disc Setup keeps opening** — Check both disc regions and that your copy has `data\manifest.txt` directly inside `data`. If a disc import is incomplete, supply that disc again.
- **Something else went wrong?** [Search open and closed issues](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues?q=is%3Aissue) or [report a problem](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/issues/new?template=playtest.yml). Include your Windows version or Wine version, the playtest number and the steps you took. Leave out private details and game files.

To compile the executable, see [Build for Windows](BUILD.md). The ZIP also includes the guide at `source\windows\BUILD.md` and the [shared source patch](../linux/native/umvc2.patch).
