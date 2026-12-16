import itertools
import random
import unittest
from offset_bitmap import matches, pack, positions


def reference(flags, yes, no, wrap):
    expected = []
    n = len(flags)
    for i in range(n):
        ok = True
        for offsets, want in ((yes, True), (no, False)):
            for d in offsets:
                j = (i + d) % n if wrap else i + d
                if not 0 <= j < n or flags[j] != want:
                    ok = False
        if ok:
            expected.append(i)
    return expected


class PatternTests(unittest.TestCase):
    def compare(self, flags, yes, no, wrap):
        b, n = pack(iter(flags))
        got = matches(b, n, iter(yes), iter(no), wrap=wrap)
        self.assertEqual(list(positions(got)), reference(flags, yes, no, wrap))
        self.assertEqual(got >> n, 0)

    def test_pack_boundaries(self):
        self.assertEqual(pack([]), (0, 0))
        self.assertEqual(pack([True, 0, True, 0, False]), (5, 5))
        for i in (0, 7, 8, 19, 63, 64, 99, 1024, 4096):
            self.assertEqual(pack([0]*i+[1, 0]), (1 << i, i+2))
            self.assertEqual(list(positions(1 << i)), [i])

    def test_exhaustive(self):
        axis = (-2, 0, 1, 4)
        for n in range(7):
            for flags in itertools.product((0, 1), repeat=n):
                for signs in itertools.product((-1, 0, 1), repeat=len(axis)):
                    yes = [d for d, s in zip(axis, signs) if s == 1]
                    no = [d for d, s in zip(axis, signs) if s == -1]
                    for wrap in (False, True):
                        self.compare(flags, yes, no, wrap)

    def test_random(self):
        rng = random.Random(9721)
        for _ in range(1000):
            flags = [rng.randrange(2) for _ in range(rng.randrange(200))]
            yes = [rng.randrange(-35, 36) for _ in range(rng.randrange(6))]
            no = [rng.randrange(-35, 36) for _ in range(rng.randrange(6))]
            self.compare(flags, yes, no, rng.choice((False, True)))

    def test_edge_and_wrap(self):
        self.assertEqual(matches(0, 4, [], [-1]), 14)
        self.assertEqual(matches(0, 4, [], [1]), 7)
        self.assertEqual(matches(0, 4, [], [-1], wrap=True), 15)
        self.assertEqual(matches(9, 4, [0], [8], wrap=True), 0)
        self.assertEqual(matches(0, 0, [], [], wrap=True), 0)
        self.assertEqual(matches(1, 2, [0], [0]), 0)
        for d in (10**100, -10**100):
            self.assertEqual(matches(1, 2, [d]), 0)
            self.assertEqual(matches(1, 2, [d], wrap=True), 1)

    def test_validation(self):
        for b, n in ((1, 0), (8, 3), (-1, 2), (0, -1)):
            with self.assertRaises(ValueError):
                matches(b, n, [])
        for b, n in ((True, 2), (0, False), (1.0, 5)):
            with self.assertRaises(TypeError):
                matches(b, n, [])
        for d in (1.0, True, "3"):
            with self.assertRaises(TypeError):
                matches(0, 0, [d])
        with self.assertRaises(TypeError):
            matches(1, 1, [], wrap=1)
        with self.assertRaises(TypeError):
            pack([1.0])
        with self.assertRaises(ValueError):
            pack([2])
        with self.assertRaises(ValueError):
            list(positions(-1))


if __name__ == "__main__":
    unittest.main()
