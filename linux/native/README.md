# Twelve-fighter Linux playtest

**[Download the Linux build](https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases/download/linux-twelve-2-7/umvc2-expansion-linux-i386.tar.gz)** · [Player guide](distribution/README.md) · [Inputs and test results](PLAYTEST.md) · [Source patch](umvc2.patch)

This build adds Terry Bogard, Kyo Kusanagi, Iori Yagami, Rock Howard, Geese Howard, Joe Higashi, Haohmaru, Ultra Rugal, Zero, Dante, Vergil and Phoenix to Ultimate Training and Versus. Use the archive for a prebuilt i386 executable, SDL3 and three Linux guest packs. Supply the game data and compatible R21 packs separately.

Shadow Lady uses a compatible five-file import alongside the full roster. [Install and select her](distribution/README.md#shadow-lady).

## Build from source

From the root of the expansion repository or the extracted archive’s `source` directory, use an empty destination. The patch contains the prior guest fixes. It applies once to the exact upstream revision shown here.

```sh
set -eu
EXPANSION=$(pwd)
git clone https://github.com/djultra64/UMVC2.git umvc2-linux
cd umvc2-linux
git switch --detach 409c70a8f33be96558654f9094ad779492d79cf1
git apply --check "$EXPANSION/linux/native/umvc2.patch"
git apply "$EXPANSION/linux/native/umvc2.patch"
mkdir -p tools
cp -R "$EXPANSION/tools/r21_import" tools/
python3 -B -m unittest tools.r21_import.test_import tools.r21_import.test_post_tag
```

Use a Linux i386 environment with GCC, G++, Python 3.11+, Ninja, CMake and 32-bit SDL3. Set `SDL_PREFIX` to the SDL3 installation prefix. See the [upstream port instructions](https://github.com/djultra64/UMVC2/blob/409c70a8f33be96558654f9094ad779492d79cf1/ports/README.md#linux-32-bit-x86) and [SDL source](https://github.com/libsdl-org/SDL/tree/release-3.4.2). The playtest uses an i686 toolchain on Debian 12.

```sh
cmake -S ports -B build-linux -G Ninja -DCMAKE_PREFIX_PATH="${SDL_PREFIX:?Set SDL_PREFIX}" \
  -DMVC2_DECOMP="$PWD" -DMVC2_VERSION=expansion-combo-extensions -DBUILD_TESTING=ON \
  -DCMAKE_SKIP_RPATH=OFF -DCMAKE_BUILD_WITH_INSTALL_RPATH=ON \
  "-DCMAKE_C_FLAGS=-ffile-prefix-map=$PWD/=" "-DCMAKE_CXX_FLAGS=-ffile-prefix-map=$PWD/="
cmake --build build-linux
cp -L "$SDL_PREFIX/lib/libSDL3.so.0" build-linux/
cp "$EXPANSION/linux/native/distribution/play" build-linux/
chmod +x build-linux/play
ctest --test-dir build-linux --output-on-failure
```

Some integration tests require local game inputs. The source patch targets gameplay and roster revision `42013f8` and includes the two test fixture updates from `d7f709a`. For a source build, copy the release archive’s `extra/` and `source/` folders beside `build-linux/play` to enable the three guest packs and R21 import. A full existing twelve-pack `guests/` works with the built launcher on its own. To use the built program, follow the [player guide](distribution/README.md) from `build-linux`. Developers with the original R21 project can also use the [importer and regression tests](../../tools/r21_import/USAGE.md).

## Credits and license

[djultra64](https://github.com/djultra64/UMVC2) created Ultimate Marvel vs. Capcom 2 using the work of [gibletto and contributors](https://github.com/gibletto/mvc2-naomi-dc). The expansion team modified these sources for the twelve guest fighters on 2026-12-28. See the [AGPL-3.0 license](LICENSE), [upstream notice](NOTICE.md), [port notices](ports/NOTICE.md) and [runtime notices](distribution/NOTICE.md).
