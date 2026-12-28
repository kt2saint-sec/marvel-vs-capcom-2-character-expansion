"""Convert the original guest packs into local Linux inputs."""

import argparse
import json
import struct
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

from .emit import MARKER, generate
from .mechanics import ROOT
from .pack import require
from .source import GUESTS, TRACK, Source


def export(args):
    root = args.native.resolve(strict=True)
    out = args.out.resolve()
    build = ROOT / "build"
    require(
        out != build and out.is_relative_to(build),
        "use a private subdirectory under this worktree's build/",
    )
    for path in (root, args.compare):
        if path:
            require(
                not out.is_relative_to(path.resolve()), "output inside input directory"
            )
    keys = list(GUESTS) if args.fighter == "all" else [args.fighter]
    errors = {}
    with (root / "roster-v10r21" / TRACK).open("rb") as stream:
        src = Source(stream, root, args.linux.resolve(strict=True))
        out.mkdir(mode=0o700, parents=True, exist_ok=True)
        ignore = out / ".gitignore"
        require(not ignore.is_symlink(), "unsafe output directory")
        if not ignore.exists():
            with ignore.open("x") as guard:
                guard.write("*\n")
        require(ignore.read_text() == "*\n", "use a dedicated ignored output directory")
        with TemporaryDirectory(dir=out) as temp:
            staging = Path(temp)
            for key in keys:
                try:
                    data, art, report = src.fighter(key, args.zero_name)
                    for suffix, blob in [
                        ("dat", data),
                        ("art", art),
                        ("inc", generate(report)),
                        (
                            "json",
                            (
                                json.dumps(report, indent=2, sort_keys=True) + "\n"
                            ).encode(),
                        ),
                    ]:
                        filename = f"{key}.{suffix}"
                        if args.compare and suffix in ("dat", "art"):
                            require(
                                blob == (args.compare / filename).read_bytes(),
                                filename + " differs from native reference",
                            )
                        dest = out / filename
                        require(not dest.is_symlink(), "unsafe destination " + filename)
                        if dest.exists() and suffix == "json":
                            previous = json.loads(dest.read_bytes())
                            require(
                                isinstance(previous, dict)
                                and previous.get("fighter") == key
                                and previous.get("track_sha256")
                                == report["track_sha256"],
                                "refusing to replace unrelated report",
                            )
                        elif dest.exists() and suffix == "inc":
                            require(
                                dest.read_bytes().startswith(
                                    (MARKER + key + ". */\n").encode()
                                ),
                                "unrelated C output",
                            )
                        elif dest.exists():
                            require(
                                dest.read_bytes() == blob,
                                "refusing to overwrite different " + filename,
                            )
                        path = staging / filename
                        path.write_bytes(blob)
                        path.chmod(0o600)
                        require(
                            path.read_bytes() == blob, "read-back failed " + filename
                        )
                    print(
                        key,
                        report["native_id"],
                        report["crc32"],
                        report["sprites"],
                        "sprites",
                        report["regression"]["distinct_routes"],
                        "routes",
                        len(report["commands"]),
                        "motions",
                        flush=True,
                    )
                except (
                    ValueError,
                    IndexError,
                    KeyError,
                    struct.error,
                    OSError,
                    SyntaxError,
                    StopIteration,
                    TypeError,
                ) as e:
                    errors[key] = str(e)
            if errors:
                print(json.dumps({"errors": errors}), file=sys.stderr)
                return 1
            for path in staging.iterdir():
                dest = out / path.name
                if not dest.exists() or dest.read_bytes() != path.read_bytes():
                    path.replace(dest)
    return 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--native", type=Path, required=True)
    parser.add_argument(
        "--linux",
        type=Path,
        default=ROOT,
        help="native Linux source checkout (defaults to this repository)",
    )
    parser.add_argument("--out", type=Path, required=True)
    parser.add_argument("--compare", type=Path)
    parser.add_argument("--zero-name", type=Path)
    parser.add_argument("--fighter", choices=["all", *GUESTS], default="all")
    try:
        return export(parser.parse_args())
    except (
        ValueError,
        IndexError,
        KeyError,
        struct.error,
        ImportError,
        OSError,
    ) as exc:
        print(json.dumps({"source_error": str(exc)}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
