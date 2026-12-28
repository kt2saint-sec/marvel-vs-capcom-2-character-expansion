#!/usr/bin/env python3
"""Export the nine private Linux fighter packs from the player's exact R21 Track 3."""
import argparse
import os
import struct
import tempfile
import zlib
from pathlib import Path

from tools.r21_import.pack import pack, require, sha, u32
from tools.r21_import.source import GUESTS, TARGETS, TRACK, ZERO_NAME, verify
from upgrade.disc_sectors import DataTrack


def words(blob, limit):
    """Read an R21 word stream. A zero-distance command fills with zeros."""
    require(not len(blob) % 2, "odd word stream")
    stream = (word for (word,) in struct.iter_unpack("<H", blob))
    out = bytearray()
    try:
        for flags in stream:
            for bit in reversed(range(16)):
                value = next(stream)
                if flags & (1 << bit):
                    distance = (value & 2047) * 2
                    size = ((value >> 11) or next(stream)) * 2
                    if not size and not distance:
                        require(next(stream, None) is None, "data after word terminator")
                        return bytes(out)
                    require(size and distance <= len(out), "bad word reference")
                    require(len(out) + size <= limit, "word stream too large")
                    if distance:
                        for _ in range(size):
                            out.append(out[-distance])
                    else:
                        out.extend(bytes(size))
                else:
                    require(len(out) + 2 <= limit, "word stream too large")
                    out.extend(struct.pack("<H", value))
    except StopIteration:
        pass
    raise ValueError("unterminated word stream")


def spread(n):
    """Spread the low eight bits into even positions of a Morton address."""
    n = (n | (n << 4)) & 0x0F0F
    n = (n | (n << 2)) & 0x3333
    return (n | (n << 1)) & 0x5555


def zero_label(seltex):
    """R21's missing standalone VQ name, reconstructed from the player's atlas."""
    atlas = words(seltex, 0x3F0000)

    def strip(column, x):
        page = 0x1E0000 + (column // 8) * 0x20000
        return tuple(struct.unpack_from("<H", atlas, page + 2 * (
            spread(x) + 2 * spread(32 * (column % 8) + y)))[0] for y in range(32))

    # R21 uses the white strokes of the native large select alphabet.
    glyphs = {}
    for column, text in [(0, "RYU"), (2, "GUILE"), (14, "VENOM"), (1, "ZANGIEF")]:
        runs = []
        current = []
        for x in range(256):
            white = [(c >> 11) >= 29 and (c >> 5 & 63) >= 58 and (c & 31) >= 29
                     for c in strip(column, x)]
            if any(white[2:30]):
                current.append(white)
            elif current:
                runs.append(current)
                current = []
        require(len(runs) == len(text), "unexpected stock select alphabet")
        for c, run in zip(text, runs):
            glyphs.setdefault(c, run)
    label = []
    for ch in "ZERO":
        if label:
            label.extend([[False] * 32] * 4)
        label.extend(glyphs[ch])
    left = (256 - len(label)) // 2
    width = left - 5
    columns = [strip(0, 119)] * 256
    # R21 nearest-sample stripe ties fall on the preceding colour.
    for x in range(width):
        columns[x] = columns[255-x] = strip(0, ((2*x+1)*50 - 1) // width)
    for x, mask in enumerate(label, left):
        columns[x] = tuple(65535 if ink else bg for ink, bg in zip(mask, columns[x]))

    # The 32x256 name is eight 32x32 Morton tiles. Each 2x2 colour
    # block is already aligned, so an exact sorted codebook is sufficient.
    blocks = [None] * 2048
    for x in range(0, 256, 2):
        for y in range(0, 32, 2):
            i = (x // 32) * 256 + spread(x // 2 % 16) + 2 * spread(y // 2)
            blocks[i] = (columns[x][y], columns[x+1][y], columns[x][y+1], columns[x+1][y+1])
    book = sorted(set(blocks))
    require(len(book) <= 256, "unexpected Zero alphabet colour count")
    keys = {value: i for i, value in enumerate(book)}
    data = b"".join(struct.pack("<4H", *block) for block in book).ljust(2048, b"\0")
    data += bytes(keys[block] for block in blocks)
    require(sha(data) == ZERO_NAME, "Zero lettering differs from R21")
    return data


class SpriteCodec:
    """Validate each compressed sprite part as it goes through the public packer."""

    @staticmethod
    def decode_lzss(data, expected):
        require(0 < expected <= 1024 * 1024, "bad sprite size")
        out = bytearray()
        i = 0
        while len(out) < expected:
            require(i < len(data), "missing sprite flag")
            flags = data[i]
            i += 1
            for bit in reversed(range(8)):
                require(i < len(data), "missing sprite token")
                token = data[i]
                i += 1
                if flags & (1 << bit):
                    distance = 1 + (token >> 4)
                    require(distance <= len(out), "sprite reference out of bounds")
                    for _ in range(2 + (token & 15)):
                        out.append(out[-distance])
                else:
                    out.append(token)
                if len(out) >= expected:
                    break
        return bytes(out[:expected]), i


def expand(data, pixels):
    # Both formats use the same Morton order. A VQ index is replaced by
    # its four stored pixels directly, with no resampling or colour changes.
    require(len(data) == 2048 + pixels // 4, "wrong VQ size")
    table = [data[i:i+8] for i in range(0, 2048, 8)]
    return b"".join(table[i] for i in data[2048:])


def convert(stream):
    verify(stream)
    disc = DataTrack(stream, 45000, stream.tell())

    def read(name):
        return disc.extent(*disc.root_file(name + ";1"))

    boot = read("1ST_READ.BIN")
    rock = boot[0x35D300:0x35D300 + 75488]
    snk = read("SNKCPU.BIN")
    zero = read("PL44_DAT.BIN")
    cpu = zero[u32(zero, 52):]
    require(len(cpu) == 2592, "wrong CPU table")
    atlas = read("SNKSEL.BIN") + read("ZERSEL.BIN")
    require(atlas[:8] == b"SNKART2\0" and u32(atlas, 20) == 10, "wrong selection pack")
    require(zlib.crc32(atlas[512:]) == u32(atlas, 48), "bad selection pack CRC")
    label = zero_label(read("SELTEX.BIN"))
    outputs = {}
    for key, (slot, host) in GUESTS.items():
        source = read(f"PL{slot}_DAT.BIN") if key != "zero" else zero
        dat, _ = pack(slot, source, rock, snk, cpu, SpriteCodec)
        # Preserve the R21 table indices, including the gap before Rugal.
        index = int(slot, 16) - 0x3B
        record = struct.unpack_from("<10I", atlas, 64 + 40 * index)

        def section(n, size):
            start = record[n]
            block = atlas[start:start+size]
            require(len(block) == size and zlib.crc32(block) == record[n+4],
                    f"wrong {key} select section {n}")
            return block

        start = 0x394200 + 4096 * index
        letters = label if key == "zero" else boot[start:start+4096]
        victory = words(read(f"PL{slot}_WIN.BIN"), 131072)
        require(len(victory) == 131072, f"wrong {key} victory image")
        face = read(f"PL{slot}_FAC.BIN")
        body = (expand(section(1, 3072), 64 * 64)
                + expand(section(2, 6144), 64 * 256)
                + expand(letters, 32 * 256)
                + section(4, 18432) + victory + face)
        header = struct.pack("<8sIII", b"GUEST01\0", host, len(face), zlib.adler32(body))
        for suffix, content in (("dat", dat), ("art", header + body)):
            filename = key + "." + suffix
            require(sha(content) == TARGETS[key][suffix], f"wrong {filename} fingerprint")
            outputs[filename] = content
    require(len(outputs) == 18, "incomplete Linux export")
    return outputs


def save(files, destination):
    parent = destination.parent
    require(parent.is_dir(), "create the output parent directory first")
    require(not os.path.lexists(destination), "choose a new output directory")
    with tempfile.TemporaryDirectory(dir=parent, prefix=".r21-linux-") as temp:
        stage = Path(temp) / "packs"
        stage.mkdir(mode=0o700)
        for name, content in files.items():
            path = stage / name
            path.write_bytes(content)
            require(path.read_bytes() == content, f"readback failed for {name}")
        require(not os.path.lexists(destination), "output directory already exists")
        stage.rename(destination)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("track", type=Path, help="R21 Track 3 .bin file or its directory")
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--check", action="store_true", help="verify all packs in memory without writing")
    mode.add_argument("--out", type=Path, help="new private directory for the nine .dat and .art pairs")
    args = parser.parse_args()
    os.umask(0o077)
    try:
        path = args.track / TRACK if args.track.is_dir() else args.track
        require(path.is_file(), "Track 3 does not exist")
        if args.out is not None:
            require(not os.path.lexists(args.out), "choose a new output directory")
        with path.open("rb") as stream:
            files = convert(stream)
        for name, blob in files.items():
            print(sha(blob), name)
        if args.out is not None:
            save(files, args.out)
            print("Wrote verified private packs to", args.out)
        else:
            print("Verified all 18 files for nine fighters in memory. No packs written.")
    except (OSError, ValueError, struct.error) as error:
        parser.error(str(error))


if __name__ == "__main__":
    main()
