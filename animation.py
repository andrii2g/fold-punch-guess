"""Project one rotating paper flap onto the prediction grid."""

from math import cos, pi, sin

from puzzle import HALF, SIZE, mirror_down, mirror_right
from view import CELL, GOLD, GREEN, INK, LEFT, MUTED, PANEL, RIGHT, TOP, cell_name

SPAN = HALF * CELL


def draw_unfold(view, punches, half, down, progress):
    """Draw a stationary stack and turn its top layer through half a rotation."""
    holes = punches if down else half
    rows = HALF if down else SIZE
    # Ease into the motion and settle gently on the other side of the crease.
    angle = pi * progress * progress * (3 - 2 * progress)
    _layer(view, holes, down, rows, 0)
    if angle > 0:
        _layer(view, holes, down, rows, angle)

    # Follow the same punch through both reflections.
    first = min(punches)
    lower = mirror_down(first)
    if down:
        crease = LEFT, TOP + SPAN, LEFT + SPAN, TOP + SPAN
        caption = "Unfold down"
        detail = "Reflect across the crease between rows 4 and 5."
        source, target = first, lower
    else:
        crease = LEFT + SPAN, TOP, LEFT + SPAN, TOP + 2 * SPAN
        caption = "Unfold right"
        detail = "Reflect across the crease between columns D and E."
        source, target = lower, mirror_right(lower)
    view.stroke(*crease, color="#b46017", width=3, dash=(7, 4))
    view.label(LEFT, 654, caption, 19, INK, True, "w")
    view.label(RIGHT, 654, f"{cell_name(source)}  →  {cell_name(target)}", 19, GREEN, True, "e")
    view.label(LEFT, 685, detail, 16, MUTED, anchor="w")


def _layer(view, holes, down, rows, angle):
    # Distance to the hinge foreshortens by cos(angle). Project a fraction of
    # the height along the hinge so the rising edge separates from its shadow.
    c, s = cos(angle), sin(angle)

    def project(x, y, shadow=False):
        distance = SPAN - (y if down else x)
        lift = distance * s
        edge = SPAN - distance * c
        px, py = (x, edge) if down else (edge, y)
        if shadow:
            px += lift * 0.09
            py += lift * 0.13
        elif down:
            px -= lift * 0.06
        else:
            py -= lift * 0.06
        return LEFT + px, TOP + py

    height = rows * CELL
    corners = ((0, 0), (SPAN, 0), (SPAN, height), (0, height))
    if s > 0.01:
        view.create_polygon([project(x, y, True) for x, y in corners], fill="#c4b592")
    view.create_polygon(
        [project(x, y) for x, y in corners], fill="#ffda82" if c >= 0 else GOLD, outline="#c2943d"
    )
    for i in range(1, HALF):
        view.stroke(*project(i * CELL, 0), *project(i * CELL, height), color="#d5a849")
    for j in range(1, rows):
        view.stroke(
            *project(0, j * CELL),
            *project(SPAN, j * CELL),
            color="#b8812f" if j == HALF else "#d5a849",
        )
    rx, ry = (14, 14 * abs(c)) if down else (14 * abs(c), 14)
    for x, y in holes:
        px, py = project((x - 0.5) * CELL, (y - 0.5) * CELL)
        view.create_oval(px - rx, py - ry, px + rx, py + ry, fill=PANEL, outline="", tags="punch")
