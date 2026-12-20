"""Compare fixed-width, varint and delta-varint sizes on four kinds of data."""
import random

from varcodec import decode_sequence, encode_sequence, encode_varint, zigzag_encode

rng = random.Random(3)


def fixed8(values):
    return b"".join(int(value).to_bytes(8, "little", signed=True) for value in values)


def varints(values):
    return b"".join(encode_varint(zigzag_encode(value)) for value in values)


def report(name, values):
    fixed = len(fixed8(values))
    raw = len(varints(values))
    delta = len(encode_sequence(values))
    assert decode_sequence(encode_sequence(values)) == values
    count = len(values)
    print(f"{name} ({count} values)")
    print(f"  fixed 8-byte:     {fixed:7d} bytes  {fixed / count:6.2f} per value")
    print(f"  zigzag varint:    {raw:7d} bytes  {raw / count:6.2f} per value")
    print(f"  delta + varint:   {delta:7d} bytes  {delta / count:6.2f} per value  "
          f"({fixed / max(delta, 1):.1f}x smaller than fixed)")
    print()


timestamps = [1_700_000_000 + 60 * index for index in range(1000)]
report("sorted timestamps one minute apart", timestamps)
report("random ids up to one million", [rng.randrange(0, 1_000_000) for _ in range(1000)])
report("small mixed signed values", [rng.randrange(-50, 50) for _ in range(1000)])
report("unsorted timestamps", [1_700_000_000 + rng.randrange(0, 10_000_000) for _ in range(1000)])

print("known encodings:")
for value in (0, 1, 127, 128, 300):
    print(f"  {value:4d} -> {encode_varint(value).hex(' ')}")
