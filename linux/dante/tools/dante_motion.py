"""Provisional, half-open animation spans. Never includes image data.

Given the companion pose map and the current controller index, bind each
special to its own start, contact(s) and recovery. The one-tick mash event
is consumed by Million Dollars and must never replace its animation.
"""

from itertools import groupby

# Startup, contact cycle, recovery. Reuse drawn poses for related weapons.
WEAPONS = {
    "STINGER_2": ("s2 s3", "s4", "s5 thrust_return ready"),
    "MILLION_STAB": ("s3", "s4 thrust_active", "s5 thrust_return ready"),
    "SCATTER_SHOT": (
        "million_draw",
        "million_fire",
        "million_recoil million_lower ready",
    ),
    "WEASEL_SHOT": (
        "million_draw",
        "million_recoil",
        "million_fire million_lower ready",
    ),
    "CLAY_PIGEON": ("w9", "w11", "w12 w9 ready"),
    "COLD_SHOWER": ("crouch million_draw", "million_fire", "million_recoil crouch"),
    "WILD_STOMP": ("kick_load", "m8", "m6 kick_return ready"),
    "PROP_SHREDDER": ("s2 s9", "s10 s11 s12 s9", "s10 s13 heavy_return ready"),
    "RAIN_STORM": ("w13 w14", "w15 w14", "w16 fall"),
    "MULTI_LOCK_RELEASE": ("w2", "w3 w2", "w3 w2 w1 ready"),
    "ACID_RAIN": ("w2 w4", "w4", "w2 w1 ready"),
    "MILLION_CARATS": (
        "crystal_raise crystal_plant",
        "crystal_burst crystal_plant",
        "crystal_rise ready",
    ),
    "HYSTERIC": ("w5 w6", "w7 w6", "w7 w8 ready"),
    "GRAPPLE": ("w5 w6", "w7", "w6 w8 ready"),
    "DRIVE": ("s13 s14", "s15", "s16 heavy_return ready"),
    "REVERB_SHOCK": ("w9 w10", "w11", "w12 w9 ready"),
    "JET_STREAM": ("s13 s14", "s15 s16 s13 s14", "s15 s16 heavy_return ready"),
    "REVOLVER_LIGHT": ("m1", "m2 m3 m4", "m1 kick_return ready"),
    "REVOLVER_HEAVY": ("m1 m2", "m3 m4 m2 m3", "m4 m1 kick_return ready"),
    "FIREWORKS": ("w9 w10", "w11 w12", "w12 w9 ready"),
    "CRAZY_DANCE": ("s1 s2", "s13 s14 s15 s16 s11 s12", "s5 heavy_return ready"),
    "TWISTER": ("m9", "m10 m11 m12", "m9 heavy_return ready"),
    "TEMPEST": ("m12 m9", "m10 m11 m12 m9", "m10 m12 heavy_return ready"),
    "VOLCANO_LIGHT": ("m5", "m6", "m5 crouch ready"),
    "VOLCANO_HEAVY": ("m5 m7", "m6", "m5 crouch ready"),
    "BEEHIVE": ("m5 m7", "m8 m7 m8", "m6 m5 ready"),
    "KILLER_BEE": (
        "air_dive_tuck air_dive_load",
        "air_dive_active",
        "air_dive_return fall",
    ),
    "HAMMER": ("m15", "m16", "air_slash_follow fall"),
    "SKY_DANCE": ("m9", "m10 m11 m12 m9 m10", "m11 m12 fall"),
    "AIR_PLAY_RELEASE": ("m13", "m14", "m13 fall"),
    "THUNDER_BOLT": ("d9 d10", "d11", "d12 d8"),
    "VORTEX": ("d13 d14", "d15 d16 d14 d15", "d16 d7 d8"),
}

# Cut on these ticks, including the zero-hit locomotion tracks.
CUTS = {
    "SUPER_JUMP": [(0, "jump_load"), (2, "takeoff")],
    "AIR_HIKE": [(0, "takeoff"), (2, "rise")],
    "BOLD_MOVE": [(0, "jump_load"), (2, "takeoff"), (4, "rise"), (8, "apex")],
    "MULTI_LOCK": [(0, "w1"), (5, "w2")],
    "AIR_PLAY": [(0, "m13"), (8, "m14"), (16, "m13")],
    "AIR_TRICK": [
        (0, "jump_load"),
        (3, "takeoff"),
        (5, "rise"),
        (12, "apex"),
        (16, "fall"),
    ],
    "DEVIL_TRIGGER": [
        (0, "trigger_cross"),
        (5, "trigger_open"),
        (10, "trigger_change"),
        (13, "d1"),
        (16, "d2"),
        (19, "d3"),
        (22, "d4"),
    ],
    "AIR_RAID": [(0, "d5"), (3, "d6"), (6, "d7"), (8, "d8")],
    "END_AIR_RAID": [(0, "d8"), (2, "d7"), (4, "d5")],
    "PUSHBLOCK": [(0, "guard"), (4, "jab_extend"), (8, "guard")],
    "TECH": [(0, "guard"), (3, "hit_body"), (6, "guard")],
}


def track(move):
    name, end = move["name"], move["end"]
    if name in CUTS:
        cuts = CUTS[name]
        assert cuts[0][0] == 0 and cuts[-1][0] < end
        return [max((t, k) for t, k in cuts if t <= i)[1] for i in range(end)]
    start, count = move["startup"], move["hits"]
    step = move["period"] or move["active"]
    stop = end - move["recovery"]
    if name == "DEVIL_MUST_DIE":
        assert (start, step, count, stop, end) == (10, 6, 11, 72, 100)
        # Slash, brake, pass behind, turn. Charge during the final brake.
        seq = ["s1"] * 4 + ["s2"] * 3 + ["s3"] * 3
        for i in range(10):
            seq += ["s4"] * 2 + (
                ["s5", "s5", "s3", "s3"] if i < 9 else ["s6", "s7", "s7", "s7"]
            )
        return seq + ["s8"] * 11 + ["s6"] * 7 + ["s5"] * 6 + ["ready"] * 6
    if name not in WEAPONS:
        return None
    wind, contact, recover = (part.split() for part in WEAPONS[name])

    def spread(keys, n):
        return [keys[t * len(keys) // n] for t in range(n)]

    seq = spread(wind, start)
    for i in range(count):
        n = step if i + 1 < count else move["active"]
        seq += [contact[i % len(contact)]] * (
            n if name != "MILLION_STAB" else move["active"]
        )
        if name == "MILLION_STAB":
            seq += ["s3"] * (n - move["active"])
    return seq + spread(recover, end - stop)


def bind(index, poses):
    actions = poses["actions"]
    for move in index["moves"]:
        name, n = move["name"], move["id"]
        seq = track(move)
        if seq is not None:
            spans, t = [], 0
            for key, run in groupby(seq):
                last = t + len(list(run))
                spans.append([t, last, key])
                t = last
            actions[name] = dict(request_id=n, spans=spans)
        if n in [0, 65, 73, 74, 75, 76, 79]:
            continue
        a = actions[name]
        assert a["request_id"] == n
        t = 0
        for first, last, key in a["spans"]:
            assert first == t < last and key in poses["frames"], (n, key, first, t)
            t = last
        assert t == move["end"], (name, t, move["end"])
    return poses
