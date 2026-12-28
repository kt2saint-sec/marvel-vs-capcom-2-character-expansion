"""Validate an unbound controls handoff. JSON in, normalized JSON on stdout."""

import argparse
import json
import re
import sys
from pathlib import Path

from .pack import require

SCHEMA = "mvc2.controls.v1"
PINNED = set(json.loads(Path(__file__).with_name("targets.json").read_text()))
BUTTONS = {"LP": 0x200, "HP": 0x100, "LK": 0x40, "HK": 0x20, "PP": 0x300, "KK": 0x60}
DIRECTIONS = {
    "1": 0x1400,
    "2": 0x1000,
    "3": 0x1800,
    "4": 0x400,
    "5": 0,
    "6": 0x800,
    "7": 0x2400,
    "8": 0x2000,
    "9": 0x2800,
}
MAX_BYTES = 65536


def unique(pairs):
    fields = {}
    for key, value in pairs:
        require(key not in fields, "duplicate field " + key)
        fields[key] = value
    return fields


def validate(payload):
    require(len(payload) <= MAX_BYTES, "input exceeds 64 KiB")
    data = json.loads(payload.decode("utf-8"), object_pairs_hook=unique)
    require(
        type(data) is dict
        and set(data) == {"schema", "fighter", "commands"}
        and data["schema"] == SCHEMA,
        "expected mvc2.controls.v1 object with only schema, fighter and commands",
    )

    def identifier(value):
        return isinstance(value, str) and re.fullmatch("[a-z][a-z0-9_]{0,47}", value)

    key = data["fighter"]
    require(
        identifier(key) and key not in PINNED | {"ultra_rugal", "onslaught"},
        "expected a new unbound fighter key",
    )
    commands = data["commands"]
    require(
        type(commands) is list and 1 <= len(commands) <= 128,
        "expected 1 to 128 commands",
    )
    normalized = []
    seen = set()
    for row in commands:
        require(
            type(row) is dict
            and set(row) == {"name", "state", "stance", "motion", "buttons", "bars"},
            "invalid command fields",
        )
        name, state, stance, motion, buttons, bars = (
            row[field]
            for field in ("name", "state", "stance", "motion", "buttons", "bars")
        )
        require(
            identifier(name) and type(state) is int and 0 <= state <= 65535,
            "invalid name or source state",
        )
        require(stance in ("ground", "air"), "expected ground or air")
        require(
            isinstance(motion, str) and re.fullmatch("[1-9]{1,8}", motion),
            "expected 1 to 8 relative numpad directions",
        )
        require(
            type(buttons) is str and buttons in BUTTONS, "unrecognized button or chord"
        )
        require(type(bars) is int and 0 <= bars <= 5, "invalid meter cost")
        require((stance, motion, buttons) not in seen, "ambiguous command binding")
        seen.add((stance, motion, buttons))
        normalized.append(
            dict(
                **row,
                lever_words=[DIRECTIONS[d] for d in motion],
                button_mask=BUTTONS[buttons],
                require_all=buttons in ("PP", "KK"),
            )
        )
    return dict(
        schema="mvc2.controls.normalized.v1",
        fighter=key,
        commands=normalized,
        native_id=None,
        gameplay_verified=False,
        binding="unassigned",
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    args = parser.parse_args()
    try:
        require(
            args.manifest.suffix == ".json" and args.manifest.is_file(),
            "expected a controls JSON file",
        )
        with args.manifest.open("rb") as stream:
            result = validate(stream.read(MAX_BYTES + 1))
    except (OSError, ValueError, RecursionError) as error:
        print(json.dumps(dict(error=str(error))), file=sys.stderr)
        return 1
    print(json.dumps(result, indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    sys.exit(main())
