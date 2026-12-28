# Nine-fighter Linux expansion

[Native source patch](umvc2.patch) · [Importer and tests](../../tools/r21_import/USAGE.md) · [Original PC port by djultra64](https://github.com/djultra64/UMVC2)

This source update adds Terry Bogard, Kyo Kusanagi, Iori Yagami, Rock Howard, Geese Howard, Joe Higashi, Haohmaru, Ultra Rugal and Zero to Ultimate. It covers selection and HUD labels, tag attacks, throw positioning, specials, supers, counter reactions, effects and regression tests. The patch includes the latest Geese counter positioning changes and Zero’s launcher adjustments.

## Apply to a clean checkout

Start at the root of this expansion repository. Use an empty destination for the upstream checkout. The patch targets the exact upstream revision below. It already contains the earlier guest fixes.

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

Follow the [upstream build instructions](https://github.com/djultra64/UMVC2/tree/409c70a8f33be96558654f9094ad779492d79cf1) for Linux i386. Prepare the game data separately. The [importer guide](../../tools/r21_import/USAGE.md) lists the required R21 inputs. Set `MVC2_EXPANSION_DIR` to the directory holding the nine matching DAT and ART pairs before starting the game. Select **Ultimate** in Training or Versus. This repository does not provide the private packs, disc data, music or a playable binary.

## Test coverage

The nine-fighter playtest covered 22 solo super activations, 54 close attack inputs, 36 ground throws, 18 air throws and both quarter-circle-forward commands after tagging in. Five mid-screen sequences allowed a late guard in the tested setup. Rock’s Deadly Rave connected for 15 hits with tight follow-up timing. Slower follow-ups allowed a block. The subsequent Geese counter adjustment has separate grip and counter tests. Matchups, assists and team combinations still need testing.

## Credits and license

The Linux changes build on [djultra64’s Ultimate Marvel vs. Capcom 2](https://github.com/djultra64/UMVC2) and the work of [gibletto and contributors](https://github.com/gibletto/mvc2-naomi-dc). The expansion team modified these sources for the nine guest fighters on 2026-12-28. See the [AGPL-3.0 license](LICENSE), [upstream notice](NOTICE.md) and [port notices](ports/NOTICE.md).
