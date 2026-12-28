#!/bin/sh
# Run from the Linux checkout root after importing all nine private packs.
#   sh tools/r21_import/test_grip.sh build/r21
# Requires the native build's GCC i386 headers and Python 3. For an existing
# offline Linux i386 build image, run the same command in that environment.
set -eu
packs=${1:-build/r21}
python3 - "$packs" <<'PY'
import hashlib
import json
import sys
from pathlib import Path

root = Path(sys.argv[1])
keys = "terry kyo iori rock geese joe haohmaru rugal zero".split()
for name, slot in zip(keys, (60, 62, 64, 66, 67, 68, 69, 70, 71)):
    data = (root / (name + ".dat")).read_bytes()
    info = json.loads((root / (name + ".json")).read_text())
    if (info["fighter"] != name or info["native_id"] != slot or info["validation_errors"]
            or info["bytes"] != len(data) or info["sha256"] != hashlib.sha256(data).hexdigest()):
        sys.exit(f"{name} needs a verified R21 import")
PY

scratch=$(mktemp -d)
trap 'rm -rf "$scratch"' EXIT
gcc -m32 -std=gnu17 -ffunction-sections -fdata-sections -fno-strict-aliasing \
    -fsigned-char -O1 -Iinclude -Iports/port/include -Iports/port/render -Isrc \
    -Wno-implicit-function-declaration -Wno-builtin-declaration-mismatch \
    -include ports/port/include/port_prefix.h -DTARGET_DC -DBUILD_DATE=20000529 \
    -DMVC2_DC_HOLD tools/r21_import/test_grip.c src/pl_char.c src/pl_dm.c src/dc/guest_rugal_pair.c \
    -Wl,--gc-sections -o "$scratch/test"
(cd "$packs" && "$scratch/test")
