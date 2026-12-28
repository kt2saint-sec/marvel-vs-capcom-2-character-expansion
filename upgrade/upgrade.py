#!/usr/bin/env python3
"""Build R21 locally from a verified R16 Dreamcast folder. No donor assets included."""
import argparse
import hashlib
from pathlib import Path
import shutil
import sys
import tempfile

if not __debug__:
    raise RuntimeError("Run without -O to enable the patch checks.")
home = Path(__file__).resolve().parent
sys.path[:0] = [str(home), str(home.parent / "builder")]
import disc_sectors as cd
import repair_air17, repair_throw17, repair_blue18, zero_controls18
import repair_jump19, repair_storm19, alternate_palettes20, guest_colors21, repair_power

LABEL = 'Marvel vs. Capcom 2 (USA)'
TRACK = LABEL + ' (Track 3).bin'
R16 = '2add077cedf954c163d0a6a08cfcbea3f46e433320f632c150e8bbce750905de'
R21 = 'a42f9e6e9cc08345b4fa817de923ec872e997d6d378a13152ba3d74105126008'
COMMON = {
    LABEL + '.gdi': '028e1b9283fb050bba57063f5f30389f80ba40e9edfafcee4ff7f2066a76edf1',
    LABEL + '.cue': '38df046e1eb96e876e6a61edb8e5977d1ea35030c9731e64cfad76eca3286ef6',
    LABEL + ' (Track 1).bin': 'ae09b8049e5cbc25642000db97a0f91a409dafca65d14430b79470bd5f4dbe90',
    LABEL + ' (Track 2).bin': 'c021c659506fd32bd6736f5dcc3fba27450e23a18e64d38aae314ad9c3e9cfdc',
}
BOOT = "1ST_READ.BIN"


def verify(folder, version):
    for name, want in {**COMMON, TRACK: version}.items():
        with (folder / name).open('rb') as f:
            if hashlib.file_digest(f, 'sha256').hexdigest() != want:
                raise ValueError("Wrong build or modified file: " + name)


def transform(files):
    out = dict(files)
    out[BOOT] = repair_air17.repair(out[BOOT])
    for key in ('3C', '44'):
        name = f'PL{key}_DAT.BIN'
        out[name] = repair_throw17.repair(out[name], key)
    out[BOOT] = repair_blue18.repair(out[BOOT])
    out.update(zero_controls18.changes(out))
    out.update(repair_jump19.changes(out))
    out[BOOT] = repair_storm19.repair_boot(out[BOOT])
    for v in 'ABCDEF':
        program = f'S_PL3F{v}.BIN'
        out[program] = repair_storm19.repair_program(out[program])
    out['PL3F_DAT.BIN'] = repair_storm19.repair_dat(out['PL3F_DAT.BIN'])
    out.update(alternate_palettes20.changes(out))
    out.update(repair_power.changes(out))
    out.update(guest_colors21.changes(out))
    return out


def patch(track):
    names = [BOOT, "SNKCPU.BIN"]
    names += [f'PL{k}_DAT.BIN' for k in ('3B','3C','3D','3E','3F','40','41','43','44')]
    names += [f'S_PL{k}{v}.BIN' for k in ('3F','44') for v in 'ABCDEF']
    with track.open('r+b') as f:
        image = cd.DataTrack(f, 45000, f.seek(0,2))
        loc = {n: image.root_file(n+';1') for n in names}
        files = {n: image.extent(*pos) for n,pos in loc.items()}
        updates = transform(files)
        count = 0
        for name, new in updates.items():
            sector, size = loc[name]
            if len(new) != size:
                raise ValueError("Unexpected file size change: " + name)
            for i in range(0, size, cd.USER_BYTES):
                chunk = new[i:i+cd.USER_BYTES]
                if chunk == files[name][i:i+cd.USER_BYTES]:
                    continue
                lba = sector + i // cd.USER_BYTES
                raw = bytearray(image.raw(lba))
                cd.verify_mode1(raw)
                raw[16:16+len(chunk)] = chunk
                f.seek(image.raw_offset(lba))
                f.write(cd.regenerate_mode1(raw))
                cd.verify_mode1(image.raw(lba))
                count += 1
        print(f"Updated and verified {count} sectors.")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("input", type=Path, help="R16 folder or R21 folder with --verify")
    cli.add_argument("output", nargs="?", type=Path, help="A new folder outside the source")
    cli.add_argument("--verify", action="store_true", help="Check the five R21 files only")
    args = cli.parse_args()
    if args.verify == bool(args.output):
        cli.error("Specify a new output folder or --verify.")
    src = args.input.resolve(strict=True)
    if args.verify:
        verify(src, R21)
    else:
        dst = args.output.resolve()
        if dst.exists() or args.output.is_symlink() or dst.is_relative_to(src) or not dst.parent.is_dir():
            cli.error("Use a new output directory outside the original folder, under an existing parent.")
        verify(src, R16)
        with tempfile.TemporaryDirectory(dir=dst.parent, prefix=".r21-") as tmp:
            stage = Path(tmp) / "verified"
            stage.mkdir()
            for name in [*COMMON, TRACK]:
                shutil.copyfile(src / name, stage / name)
            patch(stage / TRACK)
            verify(stage, R21)
            stage.rename(dst)
    print("Verified all five Dreamcast R21 files. Track 3 SHA-256", R21)


if __name__ == "__main__":
    main()
