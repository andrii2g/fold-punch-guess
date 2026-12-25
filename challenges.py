"""The three folded sheets, in play order."""

from dataclasses import dataclass

from puzzle import Cell


@dataclass(frozen=True)
class Challenge:
    name: str
    punches: frozenset[Cell]


CHALLENGES = (
    Challenge("Parallel Lines", frozenset({(1, 2), (3, 2)})),
    Challenge("Diagonal Echo", frozenset({(2, 1), (4, 3)})),
    Challenge("Close to the Crease", frozenset({(4, 3), (3, 4)})),
)
