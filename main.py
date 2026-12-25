"""Start Fold Punch Guess with python main.py."""

import tkinter as tk

from game import Game
from view import HEIGHT, WIDTH


def create_window():
    root = tk.Tk()
    root.title("Fold Punch Guess")
    w, h = root.winfo_screenwidth(), root.winfo_screenheight()
    scale = min(w * 0.94 / WIDTH, (h - 96) / HEIGHT, max(1, root.winfo_fpixels("1i") / 96))
    width, height = round(WIDTH * scale), round(HEIGHT * scale)
    root.geometry(f"{width}x{height}+{(w - width) // 2}+{(h - height) // 2 - 24}")
    root.minsize(700, 518)
    return root


if __name__ == "__main__":
    window = create_window()
    Game(window)
    window.mainloop()
