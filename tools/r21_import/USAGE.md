# R21 Linux importer

The importer converts the nine guest slots in the original private R21 mod. It does not install files, run a game, modify the original release or convert compiled character programs into C. Runtime behavior still depends on the native actor code. The public source package contains no game files.

## Import from the R21 release

Players only need a matching R21 expansion track to export the Linux fighters. The [Linux launcher](../../linux/native/distribution/README.md) includes this conversion. From the repository root with Python 3.11+, use the commands below to check an existing R21 folder and write the packs to a new directory. The exporter reads Track 3, reconstructs Zero’s lettering from the selection atlas and verifies all 18 expected SHA-256 values. It never overwrites an output directory.

```sh
python3 -B -m tools.r21_import.export_r21 "roster-v10r21" --check
python3 -B -m tools.r21_import.export_r21 "roster-v10r21" --out linux/guests
```

## Developer conversion from the original project

Use Python 3.11 or later from the repository containing this tool. Use trusted, authorized project inputs. The private mod directory must contain the pinned roster-v10r21 release, its original Python tools and logs/host-assist-r21.log. The replay additionally uses that project's tests. Use a compatible native Linux source checkout with guest_ids.h, guest_images.inc, guest_throw.c and the command and animation readers. Use the [native patch](../../linux/native/README.md) with the documented upstream revision.

Set MOD to the private mod directory, LINUX to the native source directory, and REFERENCE to the private comparison directory. Omit --linux when running from the native checkout. The optional --compare check reads independent Linux inputs. Output must be a dedicated subdirectory of this repository's build directory. Keep it private.

```sh
python3 -B -m tools.r21_import --native "$MOD" --linux "$LINUX" --out build/r21 \
  --compare "$REFERENCE" --zero-name "$REFERENCE/zero.art"
python3 -B -m tools.r21_import --native "$MOD" --linux "$LINUX" --out build/r21 --fighter terry
```

The default covers Terry, Kyo, Iori, Rock, Geese, Joe, Haohmaru, Ultra Rugal (rugal) and Zero. Zero needs the exact name.vq565 or the verified reference zero.art for the lettering. The second option means that region is shared with the comparison file. No other fighter uses that option. The converter rejects unknown source revisions, unsafe destinations, changed existing binary outputs and mismatched reference files. A batch validates in staging before individual file replacements. Use a fresh directory to recover from an interrupted write.

| Private output | Meaning |
| --- | --- |
| key.dat | Little-endian FILE_PART pack, 14 host sections with the fixed CPU data tables. Executable overlays and surplus attachment storage are excluded. |
| key.art | GUEST01 texture pack with the Linux ID, FAC length and payload checksum. |
| key.inc | Typed R21Fighter and R21Command C tables. Include with tools/r21_import/native on the include path. |
| key.json | Provenance, frame timings, attack candidates, body boxes, commands, throw route and grip validation, tag and snapback policy, recorded assist starts, unconverted mechanics and validation status. |

Conversion errors go to stderr as JSON and cause a nonzero exit. The nine accepted input/output identities are versioned in targets.json. Do not bypass an ID or hash error. The timing comparisons cover known animation routes. A candidate attack requires geometry and a frame code, but only an actor can decide whether a particular event actually hits. The assists use a pinned R21 trace. Joe and Rugal have incomplete third-assist observations.

## Native check

Use an i386 Linux build environment with GCC and 32-bit headers. For a local, already installed i386 Docker image with GCC and setarch, append --image followed by the local image tag. The check disables network access in the container, uses one CPU and mounts files read-only. With no image argument it uses gcc -m32 directly. Both modes use dummy SDL input surfaces. Pass --fighter with the same key to check an individual pack.

```sh
python3 -B -m tools.r21_import.verify --native "$MOD" --linux "$LINUX" --out build/r21
python3 -B -m unittest tools.r21_import.test_import
```

The verifier compares both facings, direction deadlines, missing directions, stance, button strength and staggered pairs at a fixed RNG draw. It executes the supplied R21 input reader and the Linux pl_sw_set and com_nml_ck implementations. It separately tests all six callback table placements, the actual Haohmaru command callback at zero through three bars, and the native frame reader with the incoming tag policy. Audio, landing and unrelated services are isolated. A tag line shows the baseline callback followed by the imported route as group/sequence/attack. An isolated success does not change the running game.

## Native API

Preflight the image and match its host ID, source slot, size and CRC with r21_matches. Pass a dedicated history record to r21_poll once per command visit. Preserve the actor's order, shared airborne caches, follow-up gates and post-recognition meter checks. R21_INVALID is an error. R21_NONE means there is no direct actor selector or start animation. Never dispatch a donor CPU word as an actor ID, or use the raw source cache offset as a host pointer. The six Zero special motion descriptors require his classifier. Rock's ordinary commands and other compiled logic remain outside this conversion.

The optional r21_tag_frame adapter uses the imported start, final active cell and recovery frame. Supply R21_ENTER once, then R21_FLY, R21_LAND once, and R21_RECOVER until zero. The caller owns trajectory, collisions, interruption and team state. The native patch also uses this adapter during manual tags.

## Future fighters

The separate handoff requires only an asset-free JSON document. It accepts no game files, executable code, paths, art or animation data. It never registers a guest or modifies the pinned set.

```sh
python3 -B -m tools.r21_import.handoff tools/r21_import/controls.example.json
```

Use the exact mvc2.controls.v1 fields in the synthetic input example. State is an unsigned 16-bit mod-local identifier. Stance is ground or air. Motion is one to eight relative numpad digits with 5 neutral and 6 forward. Declare 2 and 3 separately for down and down-forward. Buttons are LP, HP, LK, HK, PP or KK. Bars range from 0 to 5. Declare at most 128 unique stance/motion/button combinations. Output on stdout is mvc2.controls.normalized.v1 with lever words, button masks, chord requirements, unassigned binding and no native ID. It is a review format, with no raw PS3 support. An actor author still owns timing, priority, triggers, assets and runtime testing.

## Linux guest regression tests

The i386 game uses native handlers for the compiled behavior. Terry's checked-in command header contains only the input descriptors. The verifier checks it against the current R21 source with the same emitter used for the private C tables. To compare the command-only header independently, run this from the repository root.

```sh
python3 -B -c 'import json,sys
from tools.r21_import.emit import generate_commands
sys.stdout.buffer.write(generate_commands(json.load(open("build/r21/terry.json"))))' \
  | diff -u src/dc/guest_terry_commands.h -
python3 -B -m unittest tools.r21_import.test_import tools.r21_import.test_post_tag
sh tools/r21_import/test_grip.sh build/r21
```

The grip check needs GCC with i386 headers and all nine verified packs. The 216 normal throw cases exercise both facings, wall placement, grounded HP and HK grips and the primary air throws. Eight additional cases step Geese's high and standing counter holds through the original selectors, checking the contact side, floor, opening descent, slam pose and release event. This check isolates the grip and release callbacks. Collision, meter and match recovery need the game.

The following test runs nine real Ultimate Versus matches using the game's Linux scenario runner, two dummy pads, a fresh temporary VMU per match and stage 102. Set GAME to the directory containing the unstripped i386 umvc2 executable and libSDL3.so.0, DATA to the prepared private game data directory, and PACKS to the nine imported packs. Use a scratch directory where temporary executables can run. The output path must be new. Repeat --fighter to select a subset.

```sh
mkdir -p build/match-qa
python3 -B tools/r21_import/post_tag.py --game "$GAME" --data "$DATA" --packs "$PACKS" \
  --scratch build/match-qa --output build/match-qa/post-tag.jsonl
```

P1 walks for 120 ticks, tags the guest with LP+LK, walks back into range, then performs 236LP on tick 310 and 236PP on tick 510 against idle Ryu. Only the three starting bars are initialized directly. The test checks roster identity, one incoming damage event, move state, animation group and sequence, hit totals, meter and recovery. Each JSON line includes the executable SHA-256. Damage expectations apply to this sequence and opponent. When balance changes deliberately, review the recorded totals before updating them. The test does not cover all command variations or replace visual inspection.

For Joe's Hurricane Tiger, repeat the command with a new output file and
`--joe-hurricane` in place of any `--fighter` options. This runs two more
matches with 236LP+HK at tick 310. Ryu first holds back from tick 240,
checking that he can guard the opener and take only seven points of chip
damage. In the second match he holds back from tick 357, after the opening
hit. The test requires all 15 hits for 35 damage, two grounded tornado
reactions, a launch on the rising kick, one bar spent and both players
back in neutral. The expected damage includes scaling from this sequence.
