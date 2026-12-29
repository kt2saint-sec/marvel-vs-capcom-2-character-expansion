# Credits and source

This community Linux release modifies [UMVC2](https://github.com/djultra64/UMVC2)
by djultra64, based on the [decompilation and PC port](https://github.com/gibletto/mvc2-naomi-dc)
by gibletto and contributors. It adds local support for nine R21 fighters plus Dante, Vergil and Phoenix.
The [corresponding source and build files for linux-twelve-2-12](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/tree/linux-twelve-2-12/linux/native)
are available under the [GNU AGPL version 3](LICENSE) for contributor-authored
work, subject to the [original project notice](licenses/project.md).

## Third-party components

- The optional MVC1 action runtime uses [Musashi](licenses/Musashi.txt), including [SoftFloat](licenses/SoftFloat.txt).

- [SDL3](licenses/SDL3.txt) supplies the bundled Linux runtime.
- [libchdr](licenses/libchdr.txt) reads CHD images and includes
  [LZMA](licenses/lzma.txt), [miniz](licenses/miniz.txt),
  [Zstandard](licenses/zstd.txt) and the FLAC decoder from [dr_libs](licenses/dr_libs.txt).
  The port also uses dr_libs for audio playback.
- [GekkoNet](licenses/GekkoNet.txt), [zpp_bits](licenses/zpp_bits.txt)
  and [Monocypher](licenses/Monocypher.txt) provide networking and verification code.

Game assets, characters and trademarks belong to their respective owners.
This unofficial project has no affiliation with Capcom, Marvel, SNK or Sega.
The archive includes game-ready character packs, Dante’s combat textures and synthesized effects, and select portraits. Vergil and Phoenix are preview-only. Disc images, extracted retail data and the nine R21 character packs are excluded.
