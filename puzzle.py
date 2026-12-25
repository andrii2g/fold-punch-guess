"""Unfold an 8×8 sheet using one-based (column, row) coordinates."""

from collections.abc import Set

SIZE = 8
HALF = SIZE // 2
Cell = tuple[int, int]


def unfold_down(holes: Set[Cell]) -> set[Cell]:
    """Undo the bottom-up fold by reflecting across the gap between rows 4 and 5."""
    return set(holes).union((x, SIZE + 1 - y) for x, y in holes)


def unfold_right(holes: Set[Cell]) -> set[Cell]:
    """Undo the right-to-left fold by reflecting across the D/E crease."""
    return set(holes).union((SIZE + 1 - x, y) for x, y in holes)
