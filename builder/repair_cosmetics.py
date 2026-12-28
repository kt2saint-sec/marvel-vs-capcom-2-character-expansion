"""Remove Terry cosmetic writes to the next actor's collision team only."""
from hashlib import sha256
PREIMAGE={
'A':'9f83260c839936791265f601e566e93846bfa506006ad16a3b54a5c892eb14d7',
'B':'94721f42827aa30e8c85791ec3ffffc3e49aa2c0673b355db4e4151de4ec85c8',
'C':'28b240d5708a5125b74a3ebcd854927ed8bb9e95047d3641302a0cacd583a88c',
'D':'ed1290ada7bd8229fd57a11277246992d950b1a913d8d29bbe8f26760849cc51',
'E':'45aecd9a23cfd4d186e5754b5d49ae3d4ded87c38705ab8e2dfad3939b402174',
'F':'53c9f93c67869ccc3dc9a63c2d9c6cf1736aaebb8b62e6439e76ba3b019fc85b',
'boot':'feb040e32b04570c6ce9f110569a85b584188e461abfbbb319041cd259aadb7d',
}
TRAIL=bytes.fromhex('34e0 ee01 160d 38e0 ee01 160d 3ce0 ee01 160d 2590 ec02 240d 00e2 5ce0 260d')
ECHO=bytes.fromhex('3290 ee01 160d 3090 ee01 160d 2e90 ee01 160d 2c90 ec02 240d 00e2 2390 240d')
MODULE_SITES={0x62d8:TRAIL,0x6cac:TRAIL}
BOOT_SITES={**{0x34c3d8+i*0x8dc:ECHO for i in range(6)},0x35529c:TRAIL,0x3582e0:ECHO}
def correct(raw,v):
    if sha256(raw).hexdigest()!=PREIMAGE.get(v):
        raise ValueError('Expected unmodified v10r7 Terry program or boot')
    result=bytearray(raw)
    for at,signature in (BOOT_SITES if v=='boot' else MODULE_SITES).items():
        literal=at+2*raw[at-4]
        if raw[at-22:at+8]!=signature or raw[literal:literal+2]!=b'\xd2\x01':
            raise ValueError(f'Unexpected trail assembly at {at:#x}')
        result[at:at+2]=b'\x09\0'
    return bytes(result)
