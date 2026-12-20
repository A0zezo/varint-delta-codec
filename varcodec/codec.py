"""Variable-length integers, zigzag for signs, and delta coding for sequences.

LEB128 stores seven bits per byte with the top bit as "more to come", so small numbers take one byte
and large ones take more. Signed numbers are zigzagged first, which maps -1 to 1, 1 to 2 and so on, so
small magnitudes stay small in either direction. Sequences of sorted numbers shrink further when the
differences are stored instead of the values, which is the trick behind posting lists and timestamp
columns.
"""
from __future__ import annotations


def encode_varint(value: int) -> bytes:
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError("value must be an int")
    if value < 0:
        raise ValueError("varints are unsigned; zigzag the value first")
    out = bytearray()
    while True:
        chunk = value & 0x7F
        value >>= 7
        if value:
            out.append(chunk | 0x80)
        else:
            out.append(chunk)
            return bytes(out)


def decode_varint(data: bytes, position: int = 0):
    """Return (value, next_position)."""
    if not isinstance(data, (bytes, bytearray)):
        raise TypeError("data must be bytes")
    if position < 0 or position > len(data):
        raise ValueError("position out of range")
    result = 0
    shift = 0
    index = position
    while True:
        if index >= len(data):
            raise ValueError("truncated varint")
        byte = data[index]
        index += 1
        result |= (byte & 0x7F) << shift
        if not byte & 0x80:
            return result, index
        shift += 7
        if shift > 700:
            raise ValueError("varint is implausibly long")


def zigzag_encode(value: int) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError("value must be an int")
    return value << 1 if value >= 0 else ((-value) << 1) - 1


def zigzag_decode(value: int) -> int:
    if not isinstance(value, int) or isinstance(value, bool):
        raise TypeError("value must be an int")
    if value < 0:
        raise ValueError("zigzag input must be unsigned")
    return value >> 1 if not value & 1 else -((value + 1) >> 1)


def encode_sequence(numbers) -> bytes:
    """Delta then zigzag then varint, which is what makes sorted sequences small."""
    values = list(numbers)
    for value in values:
        if not isinstance(value, int) or isinstance(value, bool):
            raise TypeError("sequence values must be ints")
    out = bytearray()
    previous = 0
    for value in values:
        out += encode_varint(zigzag_encode(value - previous))
        previous = value
    return bytes(out)


def decode_sequence(data: bytes) -> list[int]:
    values = []
    position = 0
    previous = 0
    while position < len(data):
        delta, position = decode_varint(data, position)
        previous += zigzag_decode(delta)
        values.append(previous)
    return values
