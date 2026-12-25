"""Drawing and layout in a single, scalable Tk canvas."""

import tkinter as tk
from tkinter import font

from challenges import CHALLENGES
from puzzle import HALF, SIZE

WIDTH, HEIGHT = 1000, 740
SIDEBAR = 368
LEFT, TOP, CELL = 460, 166, 56
SIDE = SIZE * CELL
RIGHT, BOTTOM = LEFT + SIDE, TOP + SIDE

INK = "#14363b"
MUTED = "#506a6c"
DESK = "#edf2ef"
PANEL = "#123e45"
MINT = "#ace1d2"
GOLD = "#ffce65"
PAPER = "#fffef9"
LINE = "#c8d4ce"
CREASE = "#6d9490"
BLUE = "#275dc2"
GREEN = "#128066"
RED = "#bc3944"
ORANGE = "#c96a10"
BUTTON_Y = 674


def cell_name(cell):
    x, y = cell
    return f"{chr(64 + x)}{y}"


def center(cell):
    x, y = cell
    return LEFT + (x - 0.5) * CELL, TOP + (y - 0.5) * CELL


class View(tk.Canvas):
    def __init__(self, root):
        super().__init__(root, bg=DESK, highlightthickness=0)
        self.pack(fill="both", expand=True)
        self.scale_factor = 1
        self.offset = (0, 0)
        self.buttons = {}
        self.family = "Segoe UI" if "Segoe UI" in font.families(root) else "Helvetica"

    def begin(self):
        self.delete("all")
        self.buttons.clear()
        w, h = self.winfo_width(), self.winfo_height()
        self.scale_factor = min(w / WIDTH, h / HEIGHT)
        dx = (w / self.scale_factor - WIDTH) / 2
        dy = (h / self.scale_factor - HEIGHT) / 2
        self.offset = dx, dy
        self.box(-dx, -dy, SIDEBAR, HEIGHT + dy, PANEL)

    def finish(self):
        self.move("all", *self.offset)
        self.scale("all", 0, 0, self.scale_factor, self.scale_factor)

    def hit(self, px, py):
        """Map a pointer to a cell or enabled action in the current layout."""
        x = px / self.scale_factor - self.offset[0]
        y = py / self.scale_factor - self.offset[1]
        if LEFT <= x < RIGHT and TOP <= y < BOTTOM:
            return int((x - LEFT) / CELL) + 1, int((y - TOP) / CELL) + 1
        if abs(y - BUTTON_Y) <= 26:
            for name, (left, right) in self.buttons.items():
                if left <= x <= right:
                    return name
        return None

    def label(self, x, y, text, size=16, color=INK, bold=False, anchor="center"):
        pixels = max(1, round(size * self.scale_factor))
        self.create_text(
            x,
            y,
            text=text,
            anchor=anchor,
            fill=color,
            font=(self.family, -pixels, "bold" if bold else "normal"),
        )

    def box(self, x, y, right, bottom, color, border=""):
        self.create_rectangle(x, y, right, bottom, fill=color, outline=border)

    def circle(self, x, y, radius, color, outline="", width=1):
        self.create_oval(
            x - radius,
            y - radius,
            x + radius,
            y + radius,
            fill=color,
            outline=outline,
            width=width * self.scale_factor,
        )

    def stroke(self, *points, color=INK, width=1, **options):
        self.create_line(*points, fill=color, width=width * self.scale_factor, **options)

    def sidebar(self, punches):
        # A folded corner and two cutouts form the game's paper mark.
        self.create_polygon(37, 35, 65, 35, 79, 49, 79, 78, 37, 78, fill=MINT)
        self.create_polygon(65, 35, 65, 49, 79, 49, fill=GOLD)
        for x, y in ((49, 48), (65, 65)):
            self.circle(x, y, 4, PANEL)
        self.label(95, 55, "Fold Punch Guess", 27, PAPER, True, "w")
        self.stroke(36, 108, 332, 108, color="#396067")
        self.grid_labels(72, HALF, MINT)
        self.folded_sheet(punches)
        a, b = sorted(map(cell_name, punches))
        self.label(184, 435, f"Punches at {a} and {b}", 17, PAPER, True)
        self.stroke(36, 477, 332, 477, color="#396067")
        self.label(184, 519, "HOW THE PAPER WAS FOLDED", 14, MINT, True)
        self.fold_diagrams(punches)

    def folded_sheet(self, punches):
        left, right, bottom = 72, 296, TOP + HALF * CELL
        self.box(left + 6, TOP + 10, right + 8, bottom + 12, "#0b3137")
        for d in (6, 3):
            self.box(left + d, TOP + d, right + d, bottom + d, "#ffe5a2", "#a57432")
        self.box(left, TOP, right, bottom, "#ffda82")
        for i in range(1, HALF):
            self.stroke(left + i * CELL, TOP, left + i * CELL, bottom, color="#d8ad54")
            self.stroke(left, TOP + i * CELL, right, TOP + i * CELL, color="#d8ad54")
        for col, row in punches:
            x, y = left + (col - 0.5) * CELL, TOP + (row - 0.5) * CELL
            self.hole(x, y)

    def hole(self, x, y):
        self.circle(x, y + 2, 15, "#ffeebc")
        self.circle(x, y, 15, "#0b242a")
        self.circle(x, y + 1.5, 13.5, PANEL)

    def fold_diagrams(self, punches):
        # Each successive miniature shows the actual shape of the stack.
        shade = "#64aa9f"
        arrow = dict(color=PANEL, width=3, smooth=True, arrow="last", arrowshape=(8, 9, 5))
        self.box(40, 564, 104, 628, MINT)
        self.box(72, 564, 104, 628, shade)
        self.stroke(72, 564, 72, 628, color=PANEL, dash=(4, 3))
        self.stroke(93, 604, 72, 576, 51, 604, **arrow)
        self.box(168, 564, 200, 628, MINT)
        self.box(168, 596, 200, 628, shade)
        self.stroke(168, 596, 200, 596, color=PANEL, dash=(4, 3))
        self.stroke(181, 616, 202, 596, 181, 576, **arrow)
        self.box(276, 576, 316, 616, GOLD)
        for x, y in punches:
            self.circle(271 + 10 * x, 571 + 10 * y, 3, PANEL)
        for x in (132, 236):
            self.stroke(x - 3, 590, x + 3, 596, x - 3, 602, color="#679a99", width=2)
        for x, text in zip((72, 184, 296), ("Fold left", "Fold up", "Punch twice")):
            self.label(x, 658, text, 15, PAPER, True)

    def heading(self, index, instruction):
        self.label(
            LEFT, 36, f"CHALLENGE  {index + 1:02} / {len(CHALLENGES):02}", 14, "#19776c", True, "w"
        )
        for i in range(len(CHALLENGES)):
            x = LEFT + 154 + 31 * i
            self.box(x, 35, x + 25, 39, "#258c7b" if i <= index else "#cadbd5")
        self.label(LEFT, 71, CHALLENGES[index].name, 31, INK, True, "w")
        self.label(LEFT, 108, instruction, 17, MUTED, anchor="w")

    def grid_labels(self, left, count, color):
        for i in range(count):
            distance = CELL * (i + 0.5)
            self.label(left + distance, TOP - 22, chr(65 + i), 15, color, True)
            self.label(left - 23, TOP + distance, str(i + 1), 15, color, True)

    def board(self):
        self.grid_labels(LEFT, SIZE, MUTED)
        self.box(LEFT + 3, TOP + 5, RIGHT + 4, BOTTOM + 6, "#dce5df")
        self.box(LEFT + 1, TOP + 2, RIGHT + 1, BOTTOM + 3, "#b9ccc3")
        self.box(LEFT, TOP, RIGHT, BOTTOM, PAPER, "#acbfb7")
        for i in range(1, SIZE):
            if i != HALF:
                self.stroke(LEFT + CELL * i, TOP, LEFT + CELL * i, BOTTOM, color=LINE)
                self.stroke(LEFT, TOP + CELL * i, RIGHT, TOP + CELL * i, color=LINE)
        mid_x, mid_y = LEFT + SIDE / 2, TOP + SIDE / 2
        self.stroke(mid_x, TOP, mid_x, BOTTOM, color=CREASE, width=2, dash=(6, 5))
        self.stroke(LEFT, mid_y, RIGHT, mid_y, color=CREASE, width=2, dash=(6, 5))

    def counter(self, count, total):
        self.label(RIGHT, 61, f"{count} / {total} marked", 16, INK, True, "e")
        for i in range(total):
            self.circle(RIGHT - 5 - (total - i - 1) * 14, 87, 4, BLUE if i < count else "#c5d5d0")

    def prediction(self, guesses, cursor, *, overlay=False):
        if cursor:
            x, y = center(cursor)
            d = CELL / 2 - 3
            self.box(x - d, y - d, x + d, y + d, "#e1edff", BLUE)
        for cell in guesses:
            self.circle(*center(cell), 18 if overlay else 16, "" if overlay else "#edf3ff", BLUE, 3)

    def result(self, index, guesses, answer):
        correct = guesses & answer
        score = f"{len(correct)} / {len(answer)} correct"
        self.label(RIGHT, 71, score, 17, GREEN if guesses == answer else INK, True, "e")
        if guesses == answer:
            self.heading(index, "Perfect! All eight holes line up.")
        else:
            self.heading(index, "")
            for x, name in (
                (LEFT + 9, "Correct"),
                (LEFT + 141, "Incorrect"),
                (LEFT + 286, "Missed"),
            ):
                self.symbol(x, 109, name, 9)
                self.label(x + 17, 108, name, 16, MUTED, anchor="w")
        for cells, name in (
            (correct, "Correct"),
            (guesses - answer, "Incorrect"),
            (answer - guesses, "Missed"),
        ):
            for cell in cells:
                self.symbol(*center(cell), name, 17)

    def symbol(self, x, y, name, r):
        pen = max(2, r * 0.19)
        if name == "Correct":
            self.circle(x, y, r, GREEN)
            tick = x - r * 0.48, y, x - r * 0.13, y + r * 0.35, x + r * 0.51, y - r * 0.36
            self.stroke(*tick, width=pen, color=PAPER, capstyle="round")
        elif name == "Incorrect":
            self.circle(x, y, r, "#ffe2df")
            d = r * 0.45
            for dy in (d, -d):
                self.stroke(x - d, y - dy, x + d, y + dy, color=RED, width=pen, capstyle="round")
        else:
            self.circle(x, y, r - 1, "#fff2d8", ORANGE, pen)
            self.circle(x, y, r * 0.34, ORANGE)

    def button(self, name, left, right, active, *, primary=False, enabled=True):
        if enabled:
            self.buttons[name] = left, right
        if not enabled:
            bg, fg, edge = "#dce5e1", "#758883", "#dce5e1"
        elif primary:
            bg, fg = ("#135c57" if active else "#10776b"), PAPER
            edge = bg
        else:
            bg, fg, edge = PAPER, INK, "#97b0aa"
            if active:
                bg, edge = "#d3eee6", "#10776b"
        x, y = (left + right) / 2, BUTTON_Y
        corners = [
            (left, y - 14),
            (left, y - 26),
            (left + 12, y - 26),
            (right - 12, y - 26),
            (right, y - 26),
            (right, y - 14),
            (right, y + 14),
            (right, y + 26),
            (right - 12, y + 26),
            (left + 12, y + 26),
            (left, y + 26),
            (left, y + 14),
        ]
        self.create_polygon(corners, smooth=True, fill=bg, outline=edge)
        if enabled and active:
            self.create_polygon(corners, smooth=True, fill="", outline=INK, width=2)
        self.label(x, y - 1, name, 17, fg, True)
