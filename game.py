"""Controller for a single window of Fold Punch Guess."""

from challenges import CHALLENGES
from view import View


class Game:
    def __init__(self, root):
        self.index = 0
        self.view = View(root)
        self.view.bind("<Configure>", self.draw)

    def draw(self, event=None):
        v = self.view
        v.begin()
        v.sidebar(CHALLENGES[self.index].punches)
        v.heading(self.index, "Mark the eight holes on the open sheet.")
        v.board()
        v.finish()
