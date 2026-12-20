import random

import pytest

from varcodec import (decode_sequence, decode_varint, encode_sequence, encode_varint,
                      zigzag_decode, zigzag_encode)


def test_known_varint_bytes():
    assert encode_varint(0) == b"\x00"
    assert encode_varint(1) == b"\x01"
    assert encode_varint(127) == b"\x7f"
    assert encode_varint(128) == b"\x80\x01"
    assert encode_varint(300) == b"\xac\x02"


def test_varint_round_trip():
    rng = random.Random(5)
    for value in [0, 1, 127, 128, 255, 256, 2 ** 31, 2 ** 63, 2 ** 100] + \
                 [rng.randrange(0, 10 ** 9) for _ in range(50)]:
        encoded = encode_varint(value)
        decoded, position = decode_varint(encoded)
        assert decoded == value
        assert position == len(encoded)


def test_zigzag_maps_small_magnitudes_to_small_numbers():
    assert [zigzag_encode(v) for v in (0, -1, 1, -2, 2)] == [0, 1, 2, 3, 4]
    for value in (-1000, -1, 0, 1, 1000):
        assert zigzag_decode(zigzag_encode(value)) == value


def test_sequence_round_trip():
    sequences = [
        [],
        [0],
        [1, 2, 3, 4],
        [1000, 2000, 3000],
        [5, 5, 5],
        [10, 5, 0, -5],
        [-100, -50, 0, 50],
        list(range(1000)),
    ]
    for sequence in sequences:
        assert decode_sequence(encode_sequence(sequence)) == sequence


def test_sorted_sequence_is_smaller_than_raw_values():
    timestamps = [1_700_000_000 + 60 * index for index in range(500)]
    raw = b"".join(encode_varint(zigzag_encode(value)) for value in timestamps)
    delta = encode_sequence(timestamps)
    assert len(delta) < len(raw) / 4          # about one byte per value instead of five
    assert len(delta) < 500 * 1.5


def test_errors():
    with pytest.raises(ValueError):
        encode_varint(-1)
    with pytest.raises(TypeError):
        encode_varint(True)
    with pytest.raises(TypeError):
        encode_varint("5")
    with pytest.raises(ValueError):
        decode_varint(b"\x80")              # truncated
    with pytest.raises(TypeError):
        decode_varint("not bytes")
    with pytest.raises(ValueError):
        decode_varint(b"\x01", position=5)
    with pytest.raises(ValueError):
        zigzag_decode(-1)
    with pytest.raises(TypeError):
        encode_sequence([1.5])
