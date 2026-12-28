"""Match native throw poses to their references in the pinned mod, without exporting art."""

from itertools import groupby

from .pack import require, seq, u32


# In native catch-index order, normally HK, HP, air HK. Haohmaru and
# Ultra Rugal use HP, HK, air HP. References identify the poses currently
# used by the mod, not proposed replacements or automatic route bindings.
REFERENCES = {
    "terry": ((14, 1), (14, 0), (14, 0)),
    "kyo": ((14, 82), (14, 83), (14, 83)),
    "iori": ((17, 6), (17, 11), (17, 0)),
    "rock": ((10, 23), (10, 4), (10, 23)),
    "geese": ((14, 7), (14, 6), (10, 29)),
    "joe": ((14, 4), (14, 3), (14, 3)),
    "haohmaru": ((10, 4), (10, 23), (10, 23)),
    "rugal": ((10, 4), (10, 23), (10, 23)),
}


def pose_runs(poses):
    return [value for value, _ in groupby(poses)]


def compare_poses(poses, reference, sampled):
    """Reproduce the mod's uniform frame sampler or its retiming of consecutive poses."""
    require(poses and reference, "empty throw pose list")
    expected = pose_runs(reference)
    actual = pose_runs(poses)
    if sampled:
        last = len(reference) - 1
        scale = max(1, len(poses) - 1)
        require(poses == [reference[i * last // scale] for i in range(len(poses))],
                "throw sampling changed")
    else:
        require(actual == expected, "throw pose order changed")
    return actual == expected


def audit_throws(key, binding, anim):
    def poses(g, n):
        return [u32(f, 4) for f in seq(anim, g, n)[1]]

    group = binding["group"]
    indices = binding["sequences"]
    names = ("HK", "HP", "air_HK")
    if key in ("haohmaru", "rugal"):
        names = ("HP", "HK", "air_HP")
    rows = []
    if key == "zero":
        # The native adapter selects the second triplet for back throws.
        # Only the supplied mod timeline is available for comparison.
        for direction, offset in (("forward", 0), ("back", 3)):
            for button, index in zip(names, indices, strict=True):
                cells = poses(group, index + offset)
                rows.append(dict(button=button, direction=direction, sequence=index + offset,
                                 cells=len(cells), kind="mod_adaptation"))
        return rows

    sampled = key in ("rock", "geese", "haohmaru", "rugal")
    for button, index, ref in zip(names, indices, REFERENCES[key], strict=True):
        references = [ref]
        source = poses(*ref)
        if key == "joe" and button == "HK":
            # The last knee cell gives way to a separate release animation.
            references.append((14, 21))
            source = source[:-1] + poses(14, 21)
        target = poses(group, index)
        same = compare_poses(target, source, sampled)
        if key in ("iori", "rock", "haohmaru", "rugal") or (key == "geese" and button == "air_HK"):
            kind = "placeholder"
        elif button == "air_HK":
            kind = "ground_reuse"
        else:
            kind = "ground_throw"
        rows.append(dict(button=button, direction="both", sequence=index, cells=len(target),
                         kind=kind, references=references, sampled=sampled, same_pose_order=same))
    return rows
