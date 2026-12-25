import unittest
from itertools import combinations, product

from puzzle import unfold_down, unfold_right


class UnfoldTests(unittest.TestCase):
    def test_b1_and_d3_in_reverse_fold_order(self):
        half = unfold_down(frozenset({(2, 1), (4, 3)}))
        self.assertEqual(half, {(2, 1), (4, 3), (4, 6), (2, 8)})
        self.assertEqual(
            unfold_right(half),
            {(2, 1), (7, 1), (4, 3), (5, 3), (4, 6), (5, 6), (2, 8), (7, 8)},
        )

    def test_every_single_punch_and_pair_against_forward_folds(self):
        # Trace each cell of the open sheet to its position in the folded stack.
        axis = (1, 2, 3, 4, 4, 3, 2, 1)
        stack = {
            (x, y): (column, row)
            for x, column in enumerate(axis, start=1)
            for y, row in enumerate(axis, start=1)
        }
        quarter = list(product(range(1, 5), repeat=2))
        for count in (1, 2):
            for punches in combinations(quarter, count):
                with self.subTest(punches=punches):
                    expected = {cell for cell, target in stack.items() if target in punches}
                    folded = set(punches)
                    half = unfold_down(folded)
                    full = unfold_right(half)

                    self.assertEqual(folded, set(punches))
                    self.assertEqual(half, {cell for cell in expected if cell[0] <= 4})
                    self.assertEqual(len(half), 2 * count)
                    self.assertEqual(full, expected)
                    self.assertEqual(len(full), 4 * count)
