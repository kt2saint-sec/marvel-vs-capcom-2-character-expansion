"""Replay the deployed R21 parser against the Linux command and animation code."""

import argparse
import json
import os
import shlex
import struct
import subprocess
import sys
import tempfile
import zlib
from pathlib import Path

from .emit import generate, generate_commands
from .mechanics import ROOT, inspect_fighter
from .pack import require, sha, u32
from .source import GUESTS, TARGETS, TRACK, Source


def make_reader(native):
    # Use the supplied fixture's SH4 interpreter, not a rewritten motion filter.
    # Its native_run pins RNG to zero, as does the isolated C runner.
    sys.path[:0] = [str(native / "tests"), str(native / "tools")]
    from test_terry_program import NormalsSH4
    from test_terry_special_moves import NativeCommandCPU

    class Reader(NativeCommandCPU):
        def __init__(self, boot, descriptor, facing, air):
            # Only seed the minimal neutral actor. The full fixture would
            # require a separate historical build and unrelated move files.
            NormalsSH4.__init__(self, descriptor, 0x610000)
            self.ensure_address = None
            self.boot = boot
            self.visited = []
            self.write(u32(boot, 0x45CC8), self.game, 4)
            self.write(self.game + 0x4C, 5, 1)
            self.write(self.enemy + 0x235, 0, 1)
            self.write(self.player + 0x1D0, 20, 1)
            self.write(self.player + 0x1D2, facing, 1)
            self.write(self.player + 0x1F9, 2 if air else 0, 1)
            self.put_float(self.player + 0x38, 100 if air else 0)
            self.put_float(0x8C26A5B8, 1000)

        def step(self, pc):
            # Same post-increment load as the supplied air-special fixture.
            word = self.read(pc, 2)
            if word & 0xF00F == 0xF008:
                m = (word >> 4) & 15
                self.fr[(word >> 8) & 15] = self.get_float(self.reg[m])
                self.reg[m] += 4
                return None
            return super().step(pc)

        def tick(self, value):
            self.write(self.player + 0x4DC, value, 2)
            self.native_run(0x8C04FC20)
            cache = self.player + 0x364
            self.reg[5:7] = [self.base, cache]
            result = self.native_run(0x8C054E58)
            return (
                result,
                self.read(cache, 1),
                self.read(cache + 1, 1),
                self.read(cache + 2, 1),
                self.read(cache + 6, 2),
            )

    return Reader


def cases(words):
    _, flags, _, _, a, b, c, buttons = words
    first = buttons & -buttons
    pair = bool(flags & 0x8000)
    btn = buttons if pair else first
    air = int(bool(flags & 0x2000))
    yield "direct", air, [a, b, c | btn]
    yield "missing_diagonal", air, [a, c | btn]
    yield "inside_direction_window", air, [a] + [0] * 10 + [b, c | btn]
    yield "expired_direction", air, [a] + [0] * 11 + [b, c | btn]
    yield "late_button", air, [a, b, c] + [0] * 14 + [btn]
    yield "other_stance", 1 - air, [a, b, c | btn]
    if pair:
        for lead in (first, buttons ^ first):
            yield f"stagger_{lead}", air, [a, b, c | lead, c | buttons]
        yield "one_button", air, [a, b, c | first, c | first]
    else:
        for button in (512, 256, 64, 32):
            if button & buttons and button != first:
                yield f"strength_{button}", air, [a, b, c | button]


def replay(src, keys, out):
    Reader = make_reader(src.root)
    from terry_program import load_base
    from test_four_team_program import ProgramCPU

    pub = ProgramCPU(b"")
    for n, key in enumerate(keys):
        slot, host = GUESTS[key]
        raw = src.read(f"PL{slot}_DAT.BIN")
        data = (out / f"{key}.dat").read_bytes()
        require(
            sha(data) == TARGETS[key]["dat"]
            and sha((out / f"{key}.art").read_bytes()) == TARGETS[key]["art"],
            (key, "changed input pair"),
        )
        report = dict(
            source_id=slot, bytes=len(data), fighter=key, native_id=host, unsupported=[]
        )
        report.update(crc32=f"{zlib.crc32(data):08x}")
        inspect_fighter(src, key, raw, data, report)
        require(
            (out / f"{key}.inc").read_bytes() == generate(report),
            (key, "stale C routes"),
        )
        if key == "terry":
            require(
                (ROOT / "src/dc/guest_terry_commands.h").read_bytes()
                == generate_commands(report),
                "Terry native commands differ from R21",
            )
        saved = json.loads((out / f"{key}.json").read_bytes())
        for field in (
            "commands",
            "regression",
            "tag",
            "callbacks",
            "native_id",
            "native_throw",
            "source_id",
            "assist_observations",
        ):
            require(
                saved[field] == json.loads(json.dumps(report[field])),
                (key, "stale report", field),
            )
        for i, letter in enumerate("ABCDEF"):
            module = src.read(f"S_PL{slot}{letter}.BIN")
            args = (
                module,
                load_base(letter),
                0x8C268340 + 0x5A4 * i,
                0x8C289BD8 + 0x70 * i,
                i,
            )
            table = pub.publish(*args)
            offset = {"41": 0x5134, "43": 0x3E40}.get(slot, 0x350C)
            require(
                table
                == pub.publish(*args)
                == struct.unpack_from("<28I", module, offset),
                (key, letter, "live callback table"),
            )
        sources = dict(boot=src.boot, dat=raw, module=src.read(f"S_PL{slot}A.BIN"))
        for index, route in enumerate(report["commands"]):
            start = route["offset"]
            desc = sources[route["section"]][start : start + 16]
            for name, air, steps in cases(struct.unpack("<8H", desc)):
                for facing in (0, 1):
                    pad = [v ^ 0xC00 if facing and v & 0xC00 else v for v in steps]
                    cpu = Reader(src.boot, desc, facing, air)
                    states = [cpu.tick(v) for v in pad]
                    label = (key, route["name"], name, facing)
                    if name == "direct":
                        require(
                            states[-1][0] == 1,
                            (label, "reference failed to recognize motion"),
                        )
                    yield label, [n, index, facing, air, len(pad), *pad], states


def check_native(image, keys, out, work, script, linux):
    selected = "".join(f'#include "{k}.inc"\n' for k in keys)
    selected += (
        "static const R21Fighter *selected[] = {"
        + ", ".join("&r21_" + k for k in keys)
        + "};\n"
    )
    (work / "selected.inc").write_text(selected)
    env = dict(
        os.environ, SDL_AUDIO_DRIVER="dummy", SDL_VIDEODRIVER="dummy", TMPDIR=str(work)
    )
    harness = ROOT / "tools/r21_import/native"
    includes = "/harness" if image else str(harness)
    options = [
        "-std=gnu17",
        "-ffunction-sections",
        "-fdata-sections",
        "-fno-strict-aliasing",
        "-fsigned-char",
        "-O1",
        "-Iinclude",
        "-Iports/port/include",
        "-Iports/port/render",
        "-Isrc",
        "-I" + includes,
        "-Wno-implicit-function-declaration",
        "-Wno-builtin-declaration-mismatch",
        "-include",
        "ports/port/include/port_prefix.h",
        "-DTARGET_DC",
        "-DBUILD_DATE=20000529",
        "-DMVC2_DC_HOLD",
        includes + "/check.c",
        "src/pl_char.c",
        "src/pl_com.c",
        "src/pl_sub.c",
        "src/dc/guest_haohmaru.c",
        "ports/tests/landing_no_moves.c",
        "-Wl,--gc-sections",
    ]
    if image:
        compiler = ["gcc", *options, "-I/selection", "-I/inputs", "-o", "/tmp/test"]
        run = [
            "docker",
            "run",
            "--rm",
            "-i",
            "--pull=never",
            "--platform",
            "linux/386",
            "--network",
            "none",
            "--cap-drop=ALL",
            "--security-opt",
            "no-new-privileges",
            "--read-only",
            "--tmpfs",
            "/tmp:exec,mode=1777,size=64m",
            "--memory",
            "512m",
            "--cpus",
            "1",
            "--pids-limit",
            "48",
            "--user",
            f"{os.getuid()}:{os.getgid()}",
            "--workdir",
            "/src",
            "-e",
            "HOME=/tmp",
            "-e",
            "SDL_VIDEODRIVER=dummy",
            "-e",
            "SDL_AUDIODRIVER=dummy",
        ]
        for src, dest in [
            (linux, "/src"),
            (harness, "/harness"),
            (work, "/selection"),
            (out, "/inputs"),
        ]:
            run.extend(
                ["--mount", f"type=bind,source={src},destination={dest},readonly"]
            )
        run.extend(
            [
                image,
                "setarch",
                "i686",
                "sh",
                "-ec",
                shlex.join(compiler) + " && cd /inputs && /tmp/test",
            ]
        )
    else:
        run = [str(work / "test")]
        subprocess.run(
            ["gcc", "-m32", *options, "-I" + str(work), "-I" + str(out), "-o", *run],
            cwd=linux,
            env=env,
            check=True,
        )
    return subprocess.run(
        run, cwd=out, env=env, text=True, input=script, capture_output=True, timeout=90
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--native", type=Path, required=True)
    ap.add_argument("--linux", type=Path, default=ROOT)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--fighter", choices=["all", *GUESTS], default="all")
    ap.add_argument(
        "--image",
        help="local offline i386 Docker image with gcc, otherwise use gcc -m32",
    )
    args = ap.parse_args()
    require(__debug__, "R21 interpreter fixture requires assertions. Run without -O")
    keys = list(GUESTS) if args.fighter == "all" else [args.fighter]
    root = args.native.resolve()
    linux = args.linux.resolve(strict=True)
    out = args.out.resolve(strict=True)
    build = ROOT / "build"
    require(out != build and out.is_relative_to(build), "expected output under build/")
    with (root / "roster-v10r21" / TRACK).open("rb") as stream:
        results = list(replay(Source(stream, root, linux), keys, out))
    script = "".join(" ".join(map(str, test)) + "\n" for _, test, _ in results)
    with tempfile.TemporaryDirectory(dir=build) as temp:
        proc = check_native(args.image, keys, out, Path(temp), script, linux)
    if proc.returncode:
        sys.exit(proc.stderr or f"native runner exited {proc.returncode}")
    output = proc.stdout.splitlines()
    for name, line in zip(keys, output[: len(keys)], strict=True):
        require(line.startswith("tag " + name + " "), ("tag run missing", name))
        print(line)
    misses = []
    for (label, _, expected), line in zip(results, output[len(keys) :], strict=True):
        host = [tuple(map(int, state.split(","))) for state in line.split()]
        if host != expected:
            misses.append((label, expected, host))
    print(
        f"{6 * len(keys)} callback tables initialized twice in memory, {len(results)} parser comparisons, {sum(len(x[-1]) for x in results)} ticks, {len(misses)} mismatches"
    )
    if misses:
        for item in misses[:3]:
            print(item, file=sys.stderr)
        sys.exit(1)


if __name__ == "__main__":
    main()
