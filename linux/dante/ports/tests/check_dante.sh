#!/usr/bin/env bash
# Run from this worktree. Pass a private writable build directory when the
# checkout is mounted read-only in the Linux i386 build environment.
set -euo pipefail
cd "$(dirname "$0")/../.."
out="${1:-.dante-build/native}"
mkdir -p "$out"
cc="${CC:-cc}"
flags=(-std=c17 -g -O1 -Wall -Wextra -Werror -pedantic -Iinclude -Iports/port/include -ffunction-sections -fdata-sections)
san=()
if [[ ${SANITIZE:-1} == 1 ]]; then
    san=(-fsanitize=address,undefined -fno-sanitize-recover=all -fno-omit-frame-pointer -no-pie)
fi
for name in controls moves runtime; do
    "$cc" "${flags[@]}" "${san[@]}" -c "ports/port/game/dante_$name.c" -o "$out/$name.o"
done
core=("$out"/{controls,moves,runtime}.o)
for name in controls runtime; do
    "$cc" "${flags[@]}" "${san[@]}" "ports/tests/test_dante_$name.c" "${core[@]}" -o "$out/test_$name"
    "$out/test_$name"
done
for name in unbound index; do
    "$cc" "${flags[@]}" "${san[@]}" "ports/tests/dante_$name.c" "${core[@]}" -o "$out/dante_$name"
done
python3 -B tools/dante_contract.py --check --probes "$out"
python3 -B tools/dante_motion_test.py
# The original translation units target SHC. Compile only their required
# functions. Do not link the rest of the game or open any disc.
host=(-DHOST_PORT -DTARGET_DC -DBUILD_DATE=20000529 -Isrc -include ports/port/include/port_prefix.h)
for src in ports/tests/dante_pad.c src/hit.c ports/port/game/team_match.c; do
    file="${src##*/}"
    "$cc" "${flags[@]}" "${host[@]}" -std=gnu17 -w -c "$src" -o "$out/${file%.c}.o"
done
"$cc" "${flags[@]}" "${san[@]}" "${host[@]}" -std=gnu17 -Wno-pedantic -Wno-builtin-declaration-mismatch \
    ports/tests/test_dante_host.c ports/port/game/dante_host.c "${core[@]}" \
    "$out"/{dante_pad,hit,team_match}.o -Wl,--gc-sections -o "$out/test_host"
"$out/test_host"
