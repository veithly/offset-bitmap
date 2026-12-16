# Offset Bitmap

Search a finite binary event stream for a mixture of present and absent samples at signed offsets. Works on a line or on a circular buffer. Pure Python 3.10+, no installation or dependencies: copy `offset_bitmap.py` next to your code.

For example, find a pulse followed by a quiet sample and another pulse:

```python
from offset_bitmap import matches, pack, positions

bits, width = pack([1, 0, 1, 0, 1, 0])
hits = matches(bits, width, present=[0, 2], absent=[1])
assert list(positions(hits)) == [0, 2]
assert hits.bit_count() == 2
```

The returned bitmap can itself be combined with other matches using bitwise operations. Index zero is the least significant bit, so keep the width even if the final samples are zero.

- Each offset is relative to the anchor. Offset zero has no implicit requirement.
- By default, every requested sample must be inside the stream. A missing sample outside the stream is **not** a confirmed zero.
- With `wrap=True`, offsets reduce modulo the width. Conflicting requirements match nothing, even if only equivalent after wrapping.
- Empty requirements match every anchor. An empty stream has no anchors.
- Inputs are nonnegative integer bitmaps. Samples may be Booleans or 0/1 integers. Offsets are signed integers.

## Method and cost

For each required one, shift the bitmap to align the tested sample with its anchor. For each required zero, shift the width-limited complement instead. Intersect the aligned bitmaps. Circular matching uses rotations instead of shifts. With width W and K distinct requirements the search performs O(K) bulk operations on O(W)-bit integers, with O(W) temporary bits plus the offset sets. This is intended for dense windows, not a sparse timeline with enormous index gaps. Size the width to the available memory.

## Checks

```sh
python -m doctest offset_bitmap.py
python -m unittest -v
```

The scalar oracle covers 20,574 exhaustive stream/pattern/boundary cases and 1,000 deterministic random ones. Separate tests cover validation, multi-byte packing, and very large signed offsets.

MIT licensed.
