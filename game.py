"""Controller for a single window of Fold Punch Guess."""

from time import monotonic

from animation import draw_unfold
from challenges import CHALLENGES
from puzzle import SIZE, unfold_down, unfold_right
from view import LEFT, RIGHT, View

LEAD_IN, TURN, PAUSE = 0.35, 0.85, 0.65


class Game:
    def __init__(self, root):
        self.view = View(root)
        self.view.bind("<Configure>", self.draw)
        self.view.bind("<Motion>", self.motion)
        self.view.bind("<Leave>", self.motion)
        self.view.bind("<Button-1>", self.click)
        self.view.bind("<Key>", self.key)
        self.view.focus_set()
        self.index = 0
        self.start()

    def start(self):
        self.punches = CHALLENGES[self.index].punches
        self.half = unfold_down(self.punches)
        self.answer = unfold_right(self.half)
        self.next_label = "Start over" if self.index == len(CHALLENGES) - 1 else "Next challenge"
        self.guesses = set()
        self.phase = "predict"
        self.hover = self.focus = None
        self.cursor = (1, 1)
        self.view.configure(cursor="")
        self.draw()

    def draw(self, event=None):
        v = self.view
        v.begin()
        v.sidebar(self.punches)
        v.board()
        active = self.focus or self.hover
        if self.phase == "predict":
            full = self.guesses_ready
            text = (
                "Remove a mark to change it, or reveal the holes."
                if full
                else "Mark the eight holes on the open sheet."
            )
            v.heading(self.index, text)
            v.counter(len(self.guesses), len(self.answer))
            cursor = self.cursor if self.focus == "grid" else self.hover
            v.prediction(self.guesses, cursor if isinstance(cursor, tuple) else None)
            v.button("Reset", LEFT, LEFT + 142, active == "Reset", enabled=bool(self.guesses))
            v.button("Reveal", LEFT + 158, RIGHT, active == "Reveal", primary=True, enabled=full)
        elif self.animating:
            down = self.phase == "down"
            v.heading(
                self.index,
                "First unfold  ·  2 holes become 4"
                if down
                else "Second unfold  ·  4 holes become 8",
            )
            draw_unfold(v, self.punches, self.half, down, self.progress)
            v.prediction(self.guesses, None, overlay=True)
        else:
            v.result(self.index, self.guesses, self.answer)
            v.button("Try again", LEFT, LEFT + 124, active == "Try again")
            v.button("Replay", LEFT + 138, LEFT + 246, active == "Replay")
            v.button(self.next_label, LEFT + 260, RIGHT, active == self.next_label, primary=True)
        v.finish()

    @property
    def animating(self):
        return self.phase in ("down", "right")

    def reveal(self):
        self.focus = self.hover = None
        self.view.configure(cursor="")
        self.phase = "down"
        self.started = monotonic()
        self.animate()

    def animate(self):
        elapsed = monotonic() - self.started
        if elapsed >= LEAD_IN + TURN + PAUSE:
            if self.phase == "right":
                self.phase = "result"
                self.draw()
                return
            self.phase = "right"
            self.started = monotonic()
            elapsed = 0
        self.progress = max(0, min(1, (elapsed - LEAD_IN) / TURN))
        self.draw()
        # Static start and end poses need no intermediate redraws.
        if elapsed < LEAD_IN:
            delay = LEAD_IN - elapsed
        elif self.progress == 1:
            delay = LEAD_IN + TURN + PAUSE - elapsed
        else:
            delay = 0.016
        self.view.after(max(1, round(1000 * delay)), self.animate)

    def target(self, event):
        target = self.view.hit(event.x, event.y)
        if isinstance(target, tuple) and self.phase != "predict":
            return None
        return target

    def motion(self, event):
        target = self.target(event)
        if target != self.hover:
            self.focus = None
            self.hover = target
            self.view.configure(cursor="hand2" if target else "")
            self.draw()

    def click(self, event):
        self.view.focus_set()
        target = self.target(event)
        if target is None:
            return
        self.focus = self.hover = None
        self.activate(target)

    def activate(self, target):
        if self.animating:
            return
        if isinstance(target, tuple) and self.phase == "predict":
            self.cursor = target
            if target in self.guesses:
                self.guesses.remove(target)
            elif not self.guesses_ready:
                self.guesses.add(target)
            self.draw()
        elif target in ("Reset", "Try again"):
            self.start()
        elif target == "Reveal" and self.phase == "predict" and self.guesses_ready:
            self.reveal()
        elif self.phase == "result" and target == "Replay":
            self.reveal()
        elif self.phase == "result" and target == self.next_label:
            self.index = (self.index + 1) % len(CHALLENGES)
            self.start()

    @property
    def guesses_ready(self):
        return len(self.guesses) == len(self.answer)

    def key(self, event):
        key = event.keysym
        self.hover = None
        arrows = {"Left": (-1, 0), "Right": (1, 0), "Up": (0, -1), "Down": (0, 1)}
        if key in arrows and self.phase == "predict":
            dx, dy = arrows[key]
            x, y = self.cursor
            self.cursor = max(1, min(SIZE, x + dx)), max(1, min(SIZE, y + dy))
            self.focus = "grid"
            self.draw()
        elif key in ("Tab", "ISO_Left_Tab"):
            order = (["grid"] if self.phase == "predict" else []) + list(self.view.buttons)
            if order:
                if key == "ISO_Left_Tab" or event.state & 1:
                    order.reverse()
                current = order.index(self.focus) if self.focus in order else -1
                self.focus = order[(current + 1) % len(order)]
                self.draw()
        elif key == "space" and self.focus in self.view.buttons:
            self.activate(self.focus)
        elif key == "space" and self.phase == "predict":
            self.focus = "grid"
            self.activate(self.cursor)
        elif key in ("Return", "KP_Enter"):
            default = "Reveal" if self.phase == "predict" else self.next_label
            self.activate(self.focus if self.focus in self.view.buttons else default)
        elif key == "Escape":
            self.activate("Reset")
        return "break"
