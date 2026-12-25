"""Exercise the real Tk controller without showing a window."""

import tkinter as tk
import unittest
from types import SimpleNamespace
from unittest.mock import patch

from challenges import CHALLENGES
from game import LEAD_IN, PAUSE, TURN, Game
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

    def labels(self):
        view = self.game.view
        return [view.itemcget(i, "text") for i in view.find_all() if view.type(i) == "text"]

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

    def play_reveal(self, action):
        g = self.game
        step = LEAD_IN + TURN + PAUSE + 0.01
        with (
            patch("game.monotonic", return_value=0) as clock,
            patch.object(g.view, "after") as timer,
        ):
            g.activate(action)
            for time in (step, 2 * step):
                clock.return_value = time
                timer.call_args.args[1]()
        self.assertEqual(g.phase, "result")

    def test_missed_hole_replay_and_retry(self):
        g = self.game
        g.guesses = g.answer - {(1, 2)} | {(2, 3)}
        original = g.guesses.copy()
        for action in ("Reveal", "Replay"):
            with patch.object(g.view, "symbol", wraps=g.view.symbol) as symbol:
                self.play_reveal(action)
                symbol.assert_any_call(*center((1, 2)), "Missed", 17)
                symbol.assert_any_call(*center((2, 3)), "Incorrect", 17)
                symbol.assert_any_call(*center((3, 2)), "Correct", 17)
            self.assertEqual(g.guesses, original)
            self.assertIn("7 / 8 correct", self.labels())
        g.key(SimpleNamespace(keysym="Tab", state=0))
        g.click(SimpleNamespace(x=0, y=0))
        self.assertEqual(g.focus, "Try again")
        g.key(SimpleNamespace(keysym="Return"))
        self.assertEqual(g.index, 0)
        self.assertEqual(g.phase, "predict")
        self.assertFalse(g.guesses)

    def test_play_through_and_restart(self):
        g = self.game
        for board in CHALLENGES:
            self.assertEqual(g.punches, board.punches)
            self.assertFalse(g.guesses)
            self.assertNotIn("Next challenge", g.view.buttons)
            g.guesses = g.answer.copy()
            self.play_reveal("Reveal")
            self.assertIn("8 / 8 correct", self.labels())
            g.key(SimpleNamespace(keysym="ISO_Left_Tab"))
            self.assertEqual(g.focus, "Start over" if board == CHALLENGES[-1] else "Next challenge")
            g.key(SimpleNamespace(keysym="space"))
        self.assertEqual(g.index, 0)
        self.assertEqual(g.phase, "predict")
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

    @patch("game.monotonic")
    def test_reveal_draws_each_reflection_and_locks_predictions(self, clock):
        g = self.game
        g.index = 1
        g.start()
        g.guesses = g.answer.copy()
        v = g.view

        def check_holes(cells):
            actual = set()
            for item in v.find_withtag("punch"):
                x1, y1, x2, y2 = v.coords(item)
                x = (x1 + x2) / 2 / v.scale_factor - v.offset[0]
                y = (y1 + y2) / 2 / v.scale_factor - v.offset[1]
                actual.add((round(x), round(y)))
            self.assertEqual(actual, {center(cell) for cell in cells})

        # Run the scheduled frames on a virtual clock, including each pause.
        turn_end = LEAD_IN + TURN + PAUSE / 2
        next_step = LEAD_IN + TURN + PAUSE + 0.01
        with patch.object(v, "after") as schedule:
            clock.return_value = 0
            g.activate("Reveal")
            self.assertEqual(g.phase, "down")
            self.assertIn("B1  →  B8", self.labels())
            check_holes(g.punches)
            g.activate("Reset")
            g.activate((2, 1))
            self.assertEqual(g.guesses, g.answer)
            for time, expected in (
                (turn_end, g.half),
                (next_step, g.half),
                (next_step + turn_end, g.answer),
            ):
                clock.return_value = time
                schedule.call_args.args[1]()
                check_holes(expected)
            self.assertEqual(g.phase, "right")
            self.assertIn("B8  →  G8", self.labels())
            clock.return_value = 2 * next_step
            schedule.call_args.args[1]()
            self.assertEqual(g.phase, "result")
