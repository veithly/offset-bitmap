"""Find simultaneous present/absent event offsets with Python integer bitmaps.

Column zero is the least significant bit. Pass width separately so that
trailing zero columns are preserved. No third-party dependencies.

>>> bits, width = pack([1, 0, 1, 0, 1, 0])
>>> list(positions(matches(bits, width, [0, 2], [1])))
[0, 2]
>>> list(positions(matches(bits, width, [-1, 1], [0], wrap=True)))
[1, 3, 5]
>>> matches(bits, width, [], [0]).bit_count()
3
"""
from collections.abc import Iterable, Iterator


def _integer(value: int, name: str) -> int:
    if type(value) is not int:
        raise TypeError(f"{name} must be an integer, not {type(value).__name__}")
    return value


def pack(flags: Iterable[int]) -> tuple[int, int]:
    """Pack a stream of integer 0/1 or Boolean samples as (bitmap, width)."""
    data = bytearray()
    width = 0
    for value in flags:
        if type(value) not in (int, bool):
            raise TypeError("sample must be 0, 1, False or True")
        if value not in (0, 1):
            raise ValueError("sample is not a bit")
        if width % 8 == 0:
            data.append(0)
        data[-1] |= value << (width % 8)
        width += 1
    return int.from_bytes(data, "little"), width


def positions(bitmap: int) -> Iterator[int]:
    """Yield the set bit indices in increasing order, using byte-sized chunks."""
    if _integer(bitmap, "bitmap") < 0:
        raise ValueError("negative bitmap")
    for j, byte in enumerate(bitmap.to_bytes((bitmap.bit_length() + 7) // 8, "little")):
        while byte:
            bit = byte & -byte
            yield 8 * j + bit.bit_length() - 1
            byte ^= bit


def matches(
    bitmap: int,
    width: int,
    present: Iterable[int],
    absent: Iterable[int] = (),
    *,
    wrap: bool = False,
) -> int:
    """Return one bit per anchor satisfying every signed offset condition.

    For anchor i, each sample i+d must be 1 for d in present and 0 for
    d in absent. By default every sampled position must lie in [0, width),
    even for absence checks. With wrap=True positions are read modulo width.
    Empty patterns match every anchor. Width zero has no anchors.
    """
    if _integer(width, "width") < 0:
        raise ValueError("negative width")
    if _integer(bitmap, "bitmap") < 0 or bitmap.bit_length() > width:
        raise ValueError("bitmap does not fit the specified width")
    if type(wrap) is not bool:
        raise TypeError("wrap must be Boolean")

    def offsets(values: Iterable[int]) -> set[int]:
        result = {_integer(d, "offset") for d in values}
        return {d % width for d in result} if wrap and width else result

    ones, zeros = offsets(present), offsets(absent)
    if not width or not ones.isdisjoint(zeros):
        return 0
    mask = (1 << width) - 1
    out = mask
    for source, shifts in ((bitmap, ones), (mask ^ bitmap, zeros)):
        for d in shifts:
            if wrap:
                aligned = source if not d else (
                    (source >> d) | ((source << (width - d)) & mask)
                )
            elif abs(d) >= width:
                return 0
            elif d >= 0:
                aligned = source >> d
            else:
                aligned = source << -d
            out &= aligned
            if not out:
                return 0
    return out
