"""Read only the supplied R21 image and use its own codecs."""

import hashlib
import json
import struct
import sys
import zlib
from pathlib import Path

from .mechanics import ROOT, inspect_fighter
from .pack import pack, require, sha, u32

TRACK = "Marvel vs. Capcom 2 (USA) (Track 3).bin"
R21 = "a42f9e6e9cc08345b4fa817de923ec872e997d6d378a13152ba3d74105126008"
TARGETS = json.loads(Path(__file__).with_name("targets.json").read_text())
GUESTS = {k: (v["slot"], v["host"]) for k, v in TARGETS.items()}
ZERO_NAME = "5caebda32d44e59acf5434650011026305a202581638138f35e4d5e3822143d3"
ZERO_ART = "3241de0f37e34c87f88ef117a221cbcc59657c56033c0d78a8eea14559353c8a"


def verify(stream):
    digest = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        digest.update(block)
    require(
        digest.hexdigest() == R21,
        "expected a complete, unmodified roster-v10r21 Track 3",
    )


class Source:
    def __init__(self, stream, native, linux=ROOT):
        self.linux = linux
        self.root = native
        verify(stream)
        sys.dont_write_bytecode = True
        sys.path.insert(0, str(native / "tools"))
        try:
            import cvs2_character
            import cvs2_portrait
            import roster_select_art
            from disc_sectors import DataTrack
            from iso_patch import IsoIndex
        finally:
            sys.path.pop(0)
        for module in (
            cvs2_character,
            cvs2_portrait,
            roster_select_art,
            sys.modules["disc_sectors"],
            sys.modules["iso_patch"],
        ):
            require(
                Path(module.__file__).resolve().parent == (native / "tools").resolve(),
                "loaded codec from a different source tree",
            )
        self.codec = cvs2_character
        self.portrait = cvs2_portrait
        self.disc = DataTrack(stream, 45000, stream.seek(0, 2))
        self.files = {}
        for record in IsoIndex(self.disc).records:
            if record.flags & 2:
                continue
            require(
                record.path not in self.files, "duplicate ISO record " + record.path
            )
            self.files[record.path] = record
        self.boot = self.read("1ST_READ.BIN")
        self.packet = self.read("SNKSEL.BIN") + self.read("ZERSEL.BIN")
        self.art = roster_select_art.parse_resource(
            self.packet, expected_sha256=sha(self.packet)
        )
        self.gfx = self.boot[0x35D300 : 0x35D300 + 75488]
        require(
            sha(self.gfx)
            == "cd6d20908073e37040c97216d59bbf7e7ea197bb5ba7b589fb81f506675e1f0c",
            "wrong Rock sprite table",
        )
        self.snk = self.read("SNKCPU.BIN")
        zero = self.read("PL44_DAT.BIN")
        self.cpu4 = zero[u32(zero, 52) :]
        require(len(self.cpu4) == 2592, "wrong CPU4 size")

    def read(self, name):
        r = self.files.get("/" + name + ";1")
        require(r and not r.unsupported, "missing/unsupported ISO file " + name)
        return self.disc.extent(r.extent, r.size)

    def fighter(self, key, zero_name):
        slot, target = GUESTS[key]
        raw = self.read(f"PL{slot}_DAT.BIN")
        data, report = pack(slot, raw, self.gfx, self.snk, self.cpu4, self.codec)
        art = self.make_art(key, zero_name)
        for suffix, blob in (("dat", data), ("art", art)):
            require(
                sha(blob) == TARGETS[key][suffix],
                f"wrong R21 {key}.{suffix} fingerprint",
            )
        report.update(
            fighter=key,
            native_id=target,
            art_sha256=sha(art),
            track_sha256=R21,
            lettering="boot" if key != "zero" else zero_name.suffix,
            unsupported=[
                "SH-4 move callbacks",
                "throw scheduling",
                "team dispatch",
                "meter admission",
            ],
        )
        inspect_fighter(self, key, raw, data, report)
        return data, art, report

    def make_art(self, key, zero_name):
        # Texture layout from the local pack_guest_art.py.
        slot, target = GUESTS[key]
        index = int(slot, 16) - 59
        src = self.art[index]
        require(
            src["name"] == ("ultra_rugal" if key == "rugal" else key),
            "wrong selection slot " + key,
        )

        def section(kind):
            row = src["sections"][kind]
            start = row["offset"]
            return self.packet[start : start + row["bytes"]]

        def expand(data, w, h):
            return self.portrait.twiddle16(self.portrait.decode_vq565(data, w, h), w, h)

        if key == "zero":
            require(
                zero_name,
                "Zero needs --zero-name pointing at name.vq565 or the reference zero.art",
            )
            lettering = zero_name.read_bytes()
            if sha(lettering) == ZERO_ART:
                start = 20 + 8192 + 32768
                name = lettering[start : start + 16384]
            else:
                require(sha(lettering) == ZERO_NAME, "wrong Zero name texture")
                name = expand(lettering, 32, 256)
        else:
            start = 0x394200 + 4096 * index
            name = expand(self.boot[start : start + 4096], 32, 256)
        win_blob = self.read(f"PL{slot}_WIN.BIN")
        win, used = self.portrait.decode_words(win_blob)
        require(len(win) == 131072 and used == len(win_blob), "wrong win record")
        fac = self.read(f"PL{slot}_FAC.BIN")
        parsed = self.portrait.parse_fac(fac, 3)
        require(
            tuple(len(s["decoded"]) for s in parsed["sections"]) == (8192, 18432, 6144),
            "wrong FAC",
        )
        data = (
            expand(section("icon"), 64, 64)
            + expand(section("profile"), 64, 256)
            + name
            + section("pose")
            + win
            + fac
        )
        require(len(data) == 206848 + len(fac), "wrong texture size")
        return (
            struct.pack("<8sIII", b"GUEST01\0", target, len(fac), zlib.adler32(data))
            + data
        )
