#!/usr/bin/env python3
"""Оконная заставка с цифровым дождём для Linux."""

import random
import tkinter as tk
from tkinter import messagebox


SYMBOLS = "0123456789ABCDEFGHIJKLMNOPQRSTUVWXYZ:+=<>/|"
COLORS = ("#d5ffe8", "#72ffa0", "#34e97b", "#22c566", "#17974c",
          "#11733b", "#0c572c", "#083e20", "#062e18", "#052212")
STEP = 19


class Rain:
    def __init__(self, root):
        self.root = root
        root.title("Матрица")
        root.geometry("900x560")
        root.minsize(360, 240)
        self.canvas = tk.Canvas(root, bg="#020805", highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        tk.Label(root, text="МАТРИЦА     /     Esc — выход с подтверждением",
                 background="#07170e", foreground="#92dfab",
                 anchor="w", padx=12, pady=6).pack(fill="x")
        self.columns = []
        self.frame = 0
        self.confirming = False
        root.protocol("WM_DELETE_WINDOW", self.close)
        root.bind("<Escape>", self.close)
        self.tick()

    def tick(self):
        width = self.canvas.winfo_width()
        height = self.canvas.winfo_height()
        count = (width + STEP - 1) // STEP
        while len(self.columns) < count:
            x = len(self.columns) * STEP + STEP // 2
            items = [self.canvas.create_text(x, -STEP, fill=color,
                                             font=("monospace", 12, "bold"))
                     for color in COLORS]
            self.columns.append((items, random.randrange(-height, height + 1),
                                 random.randint(3, 10)))
        while len(self.columns) > count:
            items, _, _ = self.columns.pop()
            for item in items:
                self.canvas.delete(item)
        for column, (items, head, speed) in enumerate(self.columns):
            head += speed
            if head > height + len(items) * STEP:
                head = -random.randrange(max(STEP, height // 2))
                speed = random.randint(3, 10)
            for index, item in enumerate(items):
                self.canvas.coords(item, column * STEP + STEP // 2, head - index * STEP)
                if self.frame % 5 == 0 or index == 0:
                    self.canvas.itemconfigure(item, text=random.choice(SYMBOLS))
            self.columns[column] = items, head, speed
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
