"""Unfold an 8×8 sheet using one-based (column, row) coordinates."""

from collections.abc import Set

SIZE = 8
HALF = SIZE // 2
Cell = tuple[int, int]


def mirror_down(cell: Cell) -> Cell:
    x, y = cell
    return x, SIZE + 1 - y


def mirror_right(cell: Cell) -> Cell:
    x, y = cell
    return SIZE + 1 - x, y


def unfold_down(holes: Set[Cell]) -> set[Cell]:
    """Undo the bottom-up fold by reflecting across the gap between rows 4 and 5."""
    return set(holes) | {mirror_down(cell) for cell in holes}


def unfold_right(holes: Set[Cell]) -> set[Cell]:
    """Undo the right-to-left fold by reflecting across the D/E crease."""
    return set(holes) | {mirror_right(cell) for cell in holes}
