#!/usr/bin/env python3
"""Оконная заставка с цифровым дождём для Linux."""

import random
import ctypes
import math
import sqlite3
import sys
import webbrowser
from pathlib import Path
import tkinter as tk
from tkinter import messagebox


SYMBOLS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ:+=<>/|"
COLORS = ("#d5ffe8", "#72ffa0", "#34e97b", "#22c566", "#17974c",
          "#11733b", "#0c572c", "#083e20", "#062e18", "#052212")
STEP = 19
BASE = Path(__file__).resolve().parent
ALPHABETS = (SYMBOLS, "01", "ΑΒΓΔΘΛΞΠΣΦΨΩ", "◇◆○●□△▽")
PALETTES = (COLORS, tuple("#%02x%02x%02x" % (int(c[3:5], 16), int(c[1:3], 16),
                 int(c[5:], 16)) for c in COLORS),
            tuple("#" + c[1:3] + c[5:] + c[3:5] for c in COLORS))


def wave_offset(frame, column):
    return 17 * math.sin(frame * 0.09 + column * 0.36)


if sys.platform == "win32":
    try:
        native_wave = ctypes.CDLL(str(BASE / "wave.dll")).wave_offset
        native_wave.argtypes = (ctypes.c_int, ctypes.c_int)
        native_wave.restype = ctypes.c_double
        wave_offset = native_wave
    except OSError:
        pass


class Rain:
    def __init__(self, root):
        self.root = root
        root.title("Матрица")
        root.geometry("900x560")
        root.minsize(360, 240)
        self.canvas = tk.Canvas(root, bg="#020805", highlightthickness=0)
        self.status = tk.StringVar(value="Введите слово   ·   Enter отправить   ·   F1 помощь   ·   Esc выход")
        tk.Label(root, textvariable=self.status,
                 background="#07170e", foreground="#92dfab",
                 anchor="w", padx=12, pady=6).pack(side="bottom", fill="x")
        self.canvas.pack(fill="both", expand=True)
        root.tk.call("source", "-encoding", "utf-8", str(BASE / "effects.tcl"))
        db = sqlite3.connect(":memory:")
        try:
            db.executescript((BASE / "controls.sql").read_text(encoding="utf-8"))
            self.controls = {k: (a, c) for k, a, c in db.execute("SELECT * FROM commands")}
        finally:
            db.close()
        self.reset()
        self.presses = 0
        self.columns = []
        self.words = []
        self.frame = 0
        self.confirming = False
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.bind("<Escape>", self.close)
        root.bind("<KeyPress>", self.key)
        self.tick()

    def reset(self):
        self.tempo = 1.0
        self.direction = 1
        self.paused = False
        self.palette = self.alphabet = 0
        self.draft = ""
        self.typed_symbols = ""
        self.wave = self.mirror = self.storm = False

    def key(self, event):
        if self.confirming:
            return
        if event.keysym == "F1":
            guide = (BASE / "README.md").read_text(encoding="utf-8")
            messagebox.showinfo("Клавиши", guide.split("## Управление\n")[1].strip(), parent=self.root)
            return "break"
        self.presses += 1
        action, caption = self.controls.get(event.keysym, ("echo", "Эхо"))
        if action == "echo" and event.char and event.char.isprintable():
            self.draft += event.char
            if not event.char.isspace():
                self.typed_symbols = (self.typed_symbols + event.char)[-32:]
            caption = "Ввод"
        elif action == "erase":
            self.draft = self.draft[:-1]
        elif action == "burst" and self.draft.strip():
            word = self.canvas.create_text(
                self.canvas.winfo_width() / 2, STEP, text=self.draft,
                width=max(100, self.canvas.winfo_width() - 24),
                fill=PALETTES[self.palette][0], font=("monospace", 17, "bold"))
            self.words.append(word)
            self.draft = ""
            caption = "Отправлено"
        elif action == "pause":
            self.paused = not self.paused
            caption = "На паузе" if self.paused else "Дождь включён"
        elif action in ("faster", "slower"):
            self.tempo = max(0.25, min(4, self.tempo + (0.25 if action == "faster" else -0.25)))
            caption = f"Темп ×{self.tempo:g}"
        elif action in ("backward", "forward"):
            self.direction = -1 if action == "backward" else 1
        elif action == "palette":
            self.palette = (self.palette + 1) % len(PALETTES)
        elif action == "alphabet":
            self.alphabet = (self.alphabet + 1) % len(ALPHABETS)
            self.typed_symbols = ""
        elif action == "reset":
            self.reset()
        elif action in ("wave", "mirror", "storm"):
            enabled = not getattr(self, action)
            setattr(self, action, enabled)
            caption += " ВКЛ" if enabled else " ВЫКЛ"
        elif action == "arcade":
            webbrowser.open((BASE / "arcade.html").as_uri())
        if action in ("reset", "palette"):
            for items, _, _ in self.columns:
                for item, color in zip(items, PALETTES[self.palette]):
                    self.canvas.itemconfigure(item, fill=color)
        glyph = event.char
        if not glyph or not glyph.isprintable() or not glyph.strip():
            glyph = event.keysym if len(event.keysym) == 1 else "✦"
        self.root.tk.call("sparks::burst", str(self.canvas), glyph, PALETTES[self.palette][0],
                          20 if action == "burst" else 6)
        preview = f"❯ {self.draft[-40:]}▏" if self.draft else caption
        self.status.set(f"{preview}   ·   Enter отправить   ·   F1 помощь")
        return "break"

    def tick(self):
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        count = (width + STEP - 1) // STEP
        symbols = self.typed_symbols or ALPHABETS[self.alphabet]
        while len(self.columns) < count:
            x = len(self.columns) * STEP + STEP // 2
            items = [self.canvas.create_text(x, -STEP, fill=color,
                                             font=("monospace", 12, "bold"))
                     for color in PALETTES[self.palette]]
            self.columns.append((items, random.randrange(-height, height + 1),
                                 random.randint(3, 10)))
        while len(self.columns) > count:
            items, _, _ = self.columns.pop()
            for item in items:
                self.canvas.delete(item)
        for column, (items, head, speed) in enumerate(self.columns):
            if self.paused:
                continue
            head += speed * self.direction * self.tempo * (3 if self.storm else 1)
            if self.direction < 0 and head < -STEP:
                head = height + len(items) * STEP
            if head > height + len(items) * STEP:
                head = -random.randrange(max(STEP, height // 2))
                speed = random.randint(3, 10)
            x = column * STEP + STEP // 2
            if self.wave:
                x += wave_offset(self.frame, column)
            if self.mirror:
                x = width - x
            for index, item in enumerate(items):
                self.canvas.coords(item, x, head - index * STEP)
                if self.frame % 5 == 0 or index == 0:
                    self.canvas.itemconfigure(item, text=random.choice(symbols))
            self.columns[column] = items, head, speed
        for word in self.words.copy():
            self.canvas.tag_raise(word)
            if not self.paused:
                self.canvas.move(word, 0, 4 * self.tempo)
            if self.canvas.bbox(word)[1] > height:
                self.canvas.delete(word)
                self.words.remove(word)
        self.frame += 1
        self.root.after(40, self.tick)

    def close(self, event=None):
        if self.confirming:
            return
        self.confirming = True
        leave = messagebox.askyesno("Выход", "Закрыть окно Матрицы?",
                                    parent=self.root, default=messagebox.NO)
        self.confirming = False
        if leave:
            self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    Rain(root)
    root.mainloop()
