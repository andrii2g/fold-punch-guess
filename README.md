# Fold Punch Guess

Fold an 8×8 sheet twice and punch two holes through the stack. Where will the eight holes appear when you open it?

A single-window Python puzzle with three hand-authored challenges. Each reveal plays the folds backward so you can follow a punch across both creases.

![Diagonal Echo after the first unfold. Four holes appear on the left half of the sheet, with the eight predictions outlined in blue.](docs/first-unfold.png)

## Run

Use desktop Python 3.10 or later with Tkinter. All game code uses the standard library. From the repository root, run

```sh
python main.py
```

If the window doesn't open, run `python -m tkinter` to check that your interpreter has Tk support and access to a display.

## Play

1. Read the yellow 4×4 clue. The right half folded left, then the bottom half folded up. The stack sits in the top-left quarter of the open sheet.
2. Click eight cells on the 8×8 grid, including the two original punches. Click a mark again to remove it.
3. Select **Reveal**. Watch the stack open down, then right. The blue rings stay in place as the holes appear.
4. Compare your marks. A green check means a hit, a red cross marks an incorrect guess, and an orange ring shows a missed hole.
5. **Replay** repeats the animation with your guesses. **Try again** clears this board. **Next challenge** advances to the next sheet. **Start over** returns to the first sheet after the third challenge.

| Key | Action |
| --- | --- |
| Arrow keys | Move around the grid |
| Space | Toggle the current cell or press the focused button |
| Tab / Shift+Tab | Cycle through the grid and enabled buttons |
| Enter | Press the focused button, otherwise reveal or advance |
| Escape | Clear the current challenge |

The game locks predictions and controls during the reveal.

## How the reflection works

Each hole stays the same distance from the crease. The crease lies halfway between positions 4 and 5, so a position `n` reflects to `9 - n`. For the first unfold, change the row. For the second, change the column of every hole on the half sheet.

<details>
<summary>Try a worked example on the second challenge, Diagonal Echo</summary>

Mark **B1, G1, D3, E3, D6, E6, B8, G8** and select **Reveal**.

| Stage | Holes |
| --- | --- |
| Folded stack | B1, D3 |
| Unfold down | B1, D3, D6, B8 |
| Unfold right | B1, G1, D3, E3, D6, E6, B8, G8 |

The score should read **8 / 8 correct**. To check the feedback, try again and replace E6 with F6. Expect **7 / 8 correct**, an orange ring at E6, and a red cross at F6.

</details>

## Tests

```sh
python -m unittest -v
```

The math tests independently fold the full grid forward and compare it with the reverse unfolds for all 16 single punches and 120 distinct pairs. Tk tests check the drawn holes at each stage, input limits, scoring, replay, and navigation. They use a hidden window and skip when Tk cannot connect to a display.
