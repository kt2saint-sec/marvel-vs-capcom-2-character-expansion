"""Bounded Mode 1 CD-ROM sector integrity and ISO9660 reads.

Sector layout and coding follow ECMA-130. P/Q geometry is also documented by
libchdr's cdrom.c (https://github.com/rtissera/libchdr/blob/master/src/libchdr_cdrom.c).
This module supports only raw 2352-byte Mode 1 sectors with 2048 user bytes.
"""

import struct


RAW_BYTES = 2352
USER_BYTES = 2048
SYNC = b"\0" + b"\xff" * 10 + b"\0"


def _coding_tables():
    edc = []
    forward = []
    backward = [0] * 256
    for value in range(256):
        crc = value
        for _ in range(8):
            crc = (crc >> 1) ^ (0xD8018001 if crc & 1 else 0)
        edc.append(crc)
        doubled = ((value << 1) ^ (0x11D if value & 0x80 else 0)) & 0xFF
        forward.append(doubled)
        backward[value ^ doubled] = value
    return edc, forward, backward


_EDC, _FORWARD, _BACKWARD = _coding_tables()


def edc_checksum(data):
    value = 0
    for byte in data:
        value = (value >> 8) ^ _EDC[(value ^ byte) & 0xFF]
    return value


def _parity(data, rows, components, row_stride, component_stride):
    size = rows * components
    if len(data) < size:
        raise ValueError("Insufficient parity source bytes")
    result = bytearray(rows * 2)
    for row in range(rows):
        index = (row >> 1) * row_stride + (row & 1)
        first = second = 0
        for _ in range(components):
            byte = data[index]
            index = (index + component_stride) % size
            first = _FORWARD[first ^ byte]
            second ^= byte
        first = _BACKWARD[_FORWARD[first] ^ second]
        result[row] = first
        result[row + rows] = first ^ second
    return bytes(result)


def mode1_header(sector):
    if len(sector) != RAW_BYTES or sector[:12] != SYNC or sector[15] != 1:
        raise ValueError("Expected a raw 2352-byte Mode 1 sector")


def regenerate_mode1(sector):
    """Return a sector with EDC/P/Q rebuilt; preserve header and user payload."""
    mode1_header(sector)
    output = bytearray(sector)
    struct.pack_into("<I", output, 2064, edc_checksum(output[:2064]))
    output[2068:2076] = bytes(8)
    output[2076:2248] = _parity(output[12:2076], 86, 24, 2, 86)
    output[2248:2352] = _parity(output[12:2248], 52, 43, 86, 88)
    return bytes(output)


def verify_mode1(sector):
    if regenerate_mode1(sector) != sector:
        raise ValueError("Mode 1 sector EDC/ECC or reserved bytes are invalid")


class DataTrack:
    def __init__(self, stream, base_lba, byte_length):
        if base_lba < 0 or byte_length <= 0 or byte_length % RAW_BYTES:
            raise ValueError("Invalid raw data-track geometry")
        self.stream = stream
        self.base_lba = base_lba
        self.sectors = byte_length // RAW_BYTES

    def raw_offset(self, lba):
        relative = lba - self.base_lba
        if not 0 <= relative < self.sectors:
            raise ValueError("ISO extent/sector is outside the data track")
        return relative * RAW_BYTES

    def raw(self, lba):
        self.stream.seek(self.raw_offset(lba))
        sector = self.stream.read(RAW_BYTES)
        mode1_header(sector)
        return sector

    def user(self, lba):
        return self.raw(lba)[16:2064]

    def extent(self, lba, size):
        if size < 0:
            raise ValueError("Negative ISO extent size")
        if not size:
            return b""
        self.raw_offset(lba + (size - 1) // USER_BYTES)
        return b"".join(self.user(lba + i) for i in range((size + USER_BYTES - 1) // USER_BYTES))[:size]

    @staticmethod
    def _both_endian(record, offset):
        little = struct.unpack_from("<I", record, offset)[0]
        big = struct.unpack_from(">I", record, offset + 4)[0]
        if little != big:
            raise ValueError("ISO9660 dual-endian values disagree")
        return little

    def root_file(self, expected_name):
        pvd = self.user(self.base_lba + 16)
        if pvd[:7] != b"\x01CD001\x01" or struct.unpack_from("<H", pvd, 128)[0] != USER_BYTES or struct.unpack_from(">H", pvd, 130)[0] != USER_BYTES:
            raise ValueError("Invalid ISO9660 primary volume descriptor")
        root_length = pvd[156]
        if root_length < 34 or 156 + root_length > USER_BYTES:
            raise ValueError("Malformed ISO9660 root directory record")
        root = pvd[156:156 + root_length]
        if not root[25] & 2 or root[1] or root[26] or root[27]:
            raise ValueError("Unsupported ISO9660 root directory layout")
        root_lba = self._both_endian(root, 2)
        root_bytes = self._both_endian(root, 10)
        directory = self.extent(root_lba, root_bytes)
        matches = []
        offset = 0
        while offset < root_bytes:
            length = directory[offset]
            if length == 0:
                offset = (offset // USER_BYTES + 1) * USER_BYTES
                continue
            if length < 34 or offset + length > root_bytes or offset % USER_BYTES + length > USER_BYTES:
                raise ValueError("Malformed ISO9660 directory record bounds")
            record = directory[offset:offset + length]
            name_length = record[32]
            if 33 + name_length > length:
                raise ValueError("Malformed ISO9660 file identifier")
            name = record[33:33 + name_length]
            if name == expected_name.encode("ascii"):
                if record[25] & (2 | 128) or record[1] or record[26] or record[27]:
                    raise ValueError("Unsupported executable ISO9660 layout")
                lba = self._both_endian(record, 2)
                size = self._both_endian(record, 10)
                if not size:
                    raise ValueError("Empty executable ISO extent")
                self.raw_offset(lba)
                self.raw_offset(lba + (size - 1) // USER_BYTES)
                matches.append((lba, size))
            offset += length
        if len(matches) != 1:
            raise ValueError(f"Expected exactly one ISO file {expected_name}")
        return matches[0]
