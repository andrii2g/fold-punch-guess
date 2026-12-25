"""Exercise the real Tk controller without showing a window."""

import tkinter as tk
import unittest
from types import SimpleNamespace

from game import Game
from view import BOTTOM, LEFT, RIGHT, TOP, center


class GameTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        try:
            cls.root = tk.Tk()
        except tk.TclError as error:
            raise unittest.SkipTest(f"No Tk display available ({error})") from error
        cls.root.withdraw()
        cls.addClassCleanup(cls.root.destroy)

    def setUp(self):
        self.game = Game(self.root)
        self.addCleanup(self.game.view.destroy)

    def test_eight_mark_limit_and_reset(self):
        g = self.game
        for col in range(1, 8):
            g.activate((col, 1))
        self.assertNotIn("Reveal", g.view.buttons)
        g.activate("Reveal")
        self.assertEqual(g.phase, "predict")
        g.activate((8, 1))
        self.assertIn("Reveal", g.view.buttons)
        g.activate((1, 2))
        self.assertNotIn((1, 2), g.guesses)
        g.activate((2, 1))
        self.assertNotIn("Reveal", g.view.buttons)
        g.activate((1, 2))
        self.assertIn((1, 2), g.guesses)
        g.activate("Reset")
        self.assertFalse(g.guesses)
        self.assertFalse(g.view.buttons)

    def test_keyboard_moves_and_toggles(self):
        g = self.game
        for key in ("Left", "space", "Down", "Right", "space"):
            g.key(SimpleNamespace(keysym=key))
        self.assertEqual(g.guesses, {(1, 1), (2, 2)})
        g.key(SimpleNamespace(keysym="Escape"))
        self.assertFalse(g.guesses)

    def test_hit_testing_accounts_for_resize_and_margins(self):
        view = self.game.view
        view.scale_factor = 1.5
        view.offset = (40, 20)

        def hit(x, y):
            return view.hit((x + 40) * 1.5, (y + 20) * 1.5)

        self.assertEqual(hit(LEFT, TOP), (1, 1))
        self.assertEqual(hit(*center((8, 8))), (8, 8))
        self.assertIsNone(hit(RIGHT, TOP))
        self.assertIsNone(hit(LEFT, BOTTOM))
