# varint-delta-codec

Variable-length integers, zigzag for signed values, and delta coding for sequences: the three pieces behind posting lists, timestamp columns and protobuf's wire format, written out and measured against fixed-width storage.

## Layout

```
varcodec/codec.py       encode_varint, decode_varint, zigzag_encode, encode_sequence
tests/test_codec.py     6 tests
demo.py                 the run below
```

## Run it

```
pip install -r requirements.txt
python demo.py
python -m pytest -q
```

## Real output

`python demo.py`:

```
sorted timestamps one minute apart (1000 values)
  fixed 8-byte:        8000 bytes    8.00 per value
  zigzag varint:       5000 bytes    5.00 per value
  delta + varint:      1004 bytes    1.00 per value  (8.0x smaller than fixed)

random ids up to one million (1000 values)
  fixed 8-byte:        8000 bytes    8.00 per value
  zigzag varint:       2993 bytes    2.99 per value
  delta + varint:      2986 bytes    2.99 per value  (2.7x smaller than fixed)

small mixed signed values (1000 values)
  fixed 8-byte:        8000 bytes    8.00 per value
  zigzag varint:       1000 bytes    1.00 per value
  delta + varint:      1118 bytes    1.12 per value  (7.2x smaller than fixed)

unsorted timestamps (1000 values)
  fixed 8-byte:        8000 bytes    8.00 per value
  zigzag varint:       5000 bytes    5.00 per value
  delta + varint:      3804 bytes    3.80 per value  (2.1x smaller than fixed)

known encodings:
     0 -> 00
     1 -> 01
   127 -> 7f
   128 -> 80 01
   300 -> ac 02
```

`python -m pytest -q`:

```
......                                                                   [100%]
6 passed in 0.01s
```

## What the numbers say

- 1000 timestamps one minute apart: 8000 bytes fixed-width, 5000 as zigzag varints, 1004 with delta coding, which is 8.0x smaller than fixed.
- 1000 random ids up to a million: 2993 bytes as varints, 2986 with delta. Delta coding buys almost nothing when the values are not sorted.
- 1000 small mixed signed values: 1000 bytes as varints but 1118 with delta, so delta coding is 12% worse when the values already fit in a byte and jump around.
- 1000 unsorted timestamps: 3804 bytes with delta, better than 5000 raw but far from the 1004 of sorted input.
- Known encodings check out: 127 is `7f`, 128 is `80 01`, 300 is `ac 02`.

## Limits

- Delta coding only pays on sorted or nearly sorted data, and the demo shows it losing on small unsorted values. The encoder does not decide for you.
- `decode_sequence` reads to the end of the buffer, so there is no length prefix and no way to store two sequences back to back without your own framing.
- Python integers are unbounded, so nothing overflows; the decoder does cap implausible varint lengths to avoid a runaway loop.
- Pure Python, byte at a time. A C or numpy implementation would be far faster on large buffers.
- No streaming decoder: each sequence is decoded whole.
