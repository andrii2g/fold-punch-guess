import unittest

from challenges import CHALLENGES
from puzzle import HALF, unfold_down, unfold_right


class ChallengeTests(unittest.TestCase):
    def test_three_unique_playable_sheets(self):
        self.assertEqual(len(CHALLENGES), 3)
        self.assertEqual(len({board.punches for board in CHALLENGES}), 3)
        for board in CHALLENGES:
            with self.subTest(board=board.name):
                self.assertEqual(len(board.punches), 2)
                for x, y in board.punches:
                    self.assertTrue(1 <= x <= HALF and 1 <= y <= HALF)
                self.assertEqual(len(unfold_right(unfold_down(board.punches))), 8)

    def test_diagonal_echo_uses_the_worked_example(self):
        self.assertEqual(CHALLENGES[1].punches, {(2, 1), (4, 3)})
