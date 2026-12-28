"""Correct a double conversion of the existing 5/3 X offset for type 11.
No projectile lifetime, ownership, attack rectangle or art changes.
R12 private modules in A..F order.
"""
from hashlib import sha256
HASHES = dict(zip("ABCDEF", (
    "9a90118c7e1463144a5c499b1f4083341eaec898ef82ffc1b83e3d24bff5209f",
    "829523a63bbfae2886137611949157255f0dfaab108fdcec7a1f660f68b8cc83",
    "7b713b6f7390a04b1ffa66ea24954d5df00c84f736fdf8d2e0704325b16ae728",
    "3923e938d64c4e8f3f2a4f80322bc56f626fe1ef83b0933439d30073914726d4",
    "9b45ad73dbb13f004ab49d0d38ce5805a24efd9871478e31304c18b2def20b6f",
    "dcf2e7f986e94529d731eff61a316423a561f796a86f5f3d4ccf1fd56629ec22",
)))

def repair(raw, variant):
    if sha256(raw).hexdigest() != HASHES.get(variant):
        raise ValueError("Requires unmodified Joe R12 module")
    if raw[0x5786:0x578c] != bytes.fromhex("23d2 5a42 2df2") or raw[0x5814:0x5818] != bytes.fromhex("5555d53f"):
        raise ValueError("Unexpected X offset load")
    # FSTS FPUL,FR2 loads the literal as float, FLOAT interpreted it as an integer.
    return raw[:0x578a] + b'\x0d' + raw[0x578b:]
