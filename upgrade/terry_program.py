"""Assembler used by the expansion. Only the patch emitter is needed here."""
import struct
ORIGINAL_LENGTH = 14068
class _SH4Block:
    """Small internal encoder, with per-routine pools and guarded relocations."""

    def __init__(self, base):
        self.base = base + ORIGINAL_LENGTH
        self.data = bytearray()
        self.labels = {}
        self.fixups = []
        self.fields = {}
        self.longs = {}
        self.routine = ""

    def word(self, value):
        self.data.extend(struct.pack("<H", value))

    def label(self, name):
        if name in self.labels:
            raise ValueError("Duplicate Terry authored label")
        self.labels[name] = len(self.data)

    def ref(self, op, target, kind):
        self.fixups.append((len(self.data), op, target, kind))
        self.word(op)

    def begin(self, name):
        self.routine = name
        self.fields = {}
        self.longs = {}
        self.label(name)

    def field(self, value, reg=0):
        name = self.routine + f"_field_{value:x}"
        self.fields[name] = value
        self.ref(0x9000 | reg << 8, name, "word")

    def literal(self, name, value, reg=3):
        target = self.routine + "_literal_" + name
        self.longs[target] = value
        self.ref(0xD000 | reg << 8, target, "long")

    def branch(self, target):
        self.ref(0xA000, target, "far_branch")
        self.word(0x0009)

    def if_false(self, target):
        # Inverted condition skips the BRA and its delay slot. Unconditional
        # BRA's signed 12-bit reach avoids distant 8-bit reject branches.
        self.word(0x8901)
        self.branch(target)

    def if_true(self, target):
        self.word(0x8B01)
        self.branch(target)

    def pool(self):
        for name, value in self.fields.items():
            self.label(name)
            self.word(value)
        while (self.base + len(self.data)) % 4:
            self.word(0x0009)
        for name, value in self.longs.items():
            self.label(name)
            if isinstance(value, str):
                self.fixups.append((len(self.data), 0, value, "absolute"))
                value = 0
            self.data.extend(struct.pack("<I", value))

    def finish(self):
        for position, op, name, kind in self.fixups:
            target = self.base + self.labels[name]
            pc = self.base + position
            if kind == "absolute":
                struct.pack_into("<I", self.data, position, target)
                continue
            if kind == "far_branch":
                delta = target - (pc + 4)
                displacement = delta // 2
                if delta % 2 or not -2048 <= displacement <= 2047:
                    raise ValueError("Terry authored branch out of reach")
                value = op | (displacement & 0xFFF)
            else:
                unit = 2 if kind == "word" else 4
                origin = pc + 4 if kind == "word" else (pc + 4) & ~3
                delta = target - origin
                if delta < 0 or delta % unit or delta // unit > 255:
                    raise ValueError("Terry authored PC literal out of reach")
                value = op | (delta // unit)
            struct.pack_into("<H", self.data, position, value)
        return bytes(self.data), self.labels
