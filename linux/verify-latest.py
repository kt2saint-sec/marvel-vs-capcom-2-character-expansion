#!/usr/bin/env python3
"""Compare the public Latest Linux download with the exact local playtest."""
import argparse
import hashlib
from pathlib import Path
import runpy
import shutil
import tarfile
import tempfile
import urllib.request


ROOT = Path(__file__).resolve().parent
RELEASES = "https://github.com/kt2saint-sec/marvel-vs-capcom-2-character-expansion/releases"
PACKAGE = "umvc2-expansion-linux-i386.tar.gz"


def require(match, message):
    if not match:
        raise SystemExit(message)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("executable", type=Path, help="the combined Linux executable that passed testing")
    args = parser.parse_args()
    pins = runpy.run_path(str(ROOT / "play"))
    digest = pins["digest"]
    tested = digest(args.executable)
    tag_url = f"{RELEASES}/tag/{pins['TAG']}"
    latest = f"{RELEASES}/latest"
    with urllib.request.urlopen(latest, timeout=30) as response:
        require(response.geturl() == tag_url, "GitHub Latest and the Git launcher pin differ.")

    with urllib.request.urlopen(f"{latest}/download/SHA256SUMS", timeout=30) as response:
        checksums = response.read().decode().splitlines()
    require(f"{pins['SHA']}  {PACKAGE}" in checksums, "Published checksum and launcher pin differ.")

    with tempfile.TemporaryDirectory() as tmp:
        archive = Path(tmp) / PACKAGE
        with urllib.request.urlopen(f"{latest}/download/{PACKAGE}", timeout=90) as response:
            with archive.open("wb") as dest:
                shutil.copyfileobj(response, dest)
        require(digest(archive) == pins["SHA"], "Latest download failed the archive checksum.")
        with tarfile.open(archive, "r:gz") as bundle:
            for name, expected in [
                ("umvc2", tested),
                ("source/linux/native/umvc2.patch", digest(ROOT / "native/umvc2.patch")),
            ]:
                item = bundle.getmember(f"umvc2-expansion/{name}")
                require(item.isfile(), f"Unexpected release entry for {name}")
                with bundle.extractfile(item) as file:
                    actual = hashlib.sha256(file.read()).hexdigest()
                require(actual == expected, f"Latest {name} differs from the tested build.")
    print(f"Verified {tag_url}\nLinux executable SHA-256 {tested}")


if __name__ == "__main__":
    try:
        main()
    except (OSError, KeyError, tarfile.TarError) as exc:
        raise SystemExit(f"Release verification failed ({type(exc).__name__}).") from None
