"""
=============================================================
  TUGAS REKURSIF - VISUALISASI ANIMASI
  1. N-Queens (N-Ratu)
  2. Knight's Tour (Tur Kuda)
  3. Knapsack Problem (Masalah Knapsack)
=============================================================
  Jalankan: python tugas_rekursif_visualisasi.py
=============================================================
"""

import tkinter as tk
from tkinter import ttk, messagebox
import time
import threading
import random
import math


# ─────────────────────────────────────────────
#  WARNA & TEMA
# ─────────────────────────────────────────────
BG_DARK      = "#0d1117"
BG_PANEL     = "#161b22"
BG_CARD      = "#21262d"
ACCENT_BLUE  = "#58a6ff"
ACCENT_GREEN = "#3fb950"
ACCENT_GOLD  = "#e3b341"
ACCENT_RED   = "#f85149"
ACCENT_PINK  = "#ff7b72"
TEXT_PRIMARY = "#f0f6fc"
TEXT_MUTED   = "#8b949e"
BORDER_COL   = "#30363d"

QUEEN_COLOR  = "#e3b341"
QUEEN_SAFE   = "#3fb950"
QUEEN_ATTACK = "#f85149"
BOARD_LIGHT  = "#f0d9b5"
BOARD_DARK   = "#b58863"

KNIGHT_PATH  = "#58a6ff"
KNIGHT_HEAD  = "#e3b341"
KNIGHT_TRAIL = "#1f4068"

KNAP_ITEM    = "#58a6ff"
KNAP_CHOSEN  = "#3fb950"
KNAP_REJECT  = "#f85149"
KNAP_BAR_BG  = "#21262d"


# ─────────────────────────────────────────────
#  ALGORITMA BACKEND
# ─────────────────────────────────────────────

# ── 1. N-Queens ──────────────────────────────
def solve_nqueens(n):
    """Kembalikan semua solusi N-Queens sebagai list posisi kolom per baris."""
    solutions = []

    def is_safe(board, row, col):
        for r in range(row):
            c = board[r]
            if c == col or abs(c - col) == abs(r - row):
                return False
        return True

    def backtrack(board, row):
        if row == n:
            solutions.append(board[:])
            return
        for col in range(n):
            if is_safe(board, row, col):
                board[row] = col
                backtrack(board, row + 1)
                board[row] = -1

    backtrack([-1] * n, 0)
    return solutions


# ── 2. Knight's Tour ─────────────────────────
KNIGHT_MOVES = [
    (-2, -1), (-2,  1), (-1, -2), (-1,  2),
    ( 1, -2), ( 1,  2), ( 2, -1), ( 2,  1)
]

def solve_knights_tour(n, start_row, start_col):
    """
    Selesaikan Knight's Tour menggunakan Warnsdorff's heuristic + backtracking.
    Kembalikan board (array 2D move order), atau None jika gagal.
    """
    board = [[-1] * n for _ in range(n)]

    def accessibility(r, c):
        count = 0
        for dr, dc in KNIGHT_MOVES:
            nr, nc = r + dr, c + dc
            if 0 <= nr < n and 0 <= nc < n and board[nr][nc] == -1:
                count += 1
        return count

    def backtrack(row, col, move_num):
        if move_num == n * n:
            return True
        moves = []
        for dr, dc in KNIGHT_MOVES:
            nr, nc = row + dr, col + dc
            if 0 <= nr < n and 0 <= nc < n and board[nr][nc] == -1:
                moves.append((accessibility(nr, nc), nr, nc))
        moves.sort()
        for _, nr, nc in moves:
            board[nr][nc] = move_num
            if backtrack(nr, nc, move_num + 1):
                return True
            board[nr][nc] = -1
        return False

    board[start_row][start_col] = 0
    if backtrack(start_row, start_col, 1):
        return board
    return None


# ── 3. Knapsack ──────────────────────────────
def solve_knapsack(weights, target):
    """
    Cari subset weights yang totalnya == target.
    Kembalikan list indeks item yang dipilih, atau None.
    """
    n = len(weights)
    chosen = []

    def backtrack(idx, remaining):
        if remaining == 0:
            return True
        if idx >= n or remaining < 0:
            return False
        # Masukkan item idx
        chosen.append(idx)
        if backtrack(idx + 1, remaining - weights[idx]):
            return True
        chosen.pop()
        # Lewati item idx
        if backtrack(idx + 1, remaining):
            return True
        return False

    if backtrack(0, target):
        return chosen
    return None


# ─────────────────────────────────────────────
#  WIDGET HELPER
# ─────────────────────────────────────────────
def styled_button(parent, text, command, color=ACCENT_BLUE, width=18):
    btn = tk.Button(
        parent, text=text, command=command,
        bg=color, fg=BG_DARK, font=("Consolas", 10, "bold"),
        relief="flat", cursor="hand2", width=width,
        activebackground=TEXT_PRIMARY, activeforeground=BG_DARK,
        bd=0, pady=6
    )
    return btn

def styled_label(parent, text, font_size=10, color=TEXT_PRIMARY, bold=False):
    weight = "bold" if bold else "normal"
    return tk.Label(parent, text=text, bg=BG_PANEL,
                    fg=color, font=("Consolas", font_size, weight))

def styled_entry(parent, width=8, default=""):
    e = tk.Entry(parent, bg=BG_CARD, fg=TEXT_PRIMARY,
                 font=("Consolas", 11), insertbackground=TEXT_PRIMARY,
                 relief="flat", width=width, bd=4)
    if default:
        e.insert(0, default)
    return e

def section_title(parent, text):
    f = tk.Frame(parent, bg=BG_PANEL)
    tk.Label(f, text=text, bg=BG_PANEL, fg=ACCENT_BLUE,
             font=("Consolas", 13, "bold")).pack(side="left")
    tk.Frame(f, bg=BORDER_COL, height=1).pack(side="left", fill="x", expand=True, padx=10)
    return f


# ─────────────────────────────────────────────
#  TAB 1 – N-QUEENS
# ─────────────────────────────────────────────
class NQueensTab:
    CELL = 56

    def __init__(self, parent):
        self.parent = parent
        self.solutions = []
        self.sol_index = 0
        self.anim_running = False
        self._build_ui()

    def _build_ui(self):
        root = tk.Frame(self.parent, bg=BG_PANEL)
        root.pack(fill="both", expand=True, padx=20, pady=15)

        # ── Left Controls ──
        left = tk.Frame(root, bg=BG_PANEL, width=220)
        left.pack(side="left", fill="y", padx=(0, 20))
        left.pack_propagate(False)

        section_title(left, "⚙  Konfigurasi").pack(fill="x", pady=(0, 12))

        tk.Label(left, text="Ukuran Papan (N):", bg=BG_PANEL,
                 fg=TEXT_MUTED, font=("Consolas", 10)).pack(anchor="w")
        self.n_entry = styled_entry(left, width=6, default="8")
        self.n_entry.pack(anchor="w", pady=4)

        self.speed_var = tk.DoubleVar(value=0.4)
        tk.Label(left, text="Kecepatan Animasi:", bg=BG_PANEL,
                 fg=TEXT_MUTED, font=("Consolas", 10)).pack(anchor="w", pady=(10, 0))
        tk.Scale(left, from_=0.05, to=1.5, resolution=0.05,
                 variable=self.speed_var, orient="horizontal",
                 bg=BG_CARD, fg=TEXT_PRIMARY, highlightthickness=0,
                 troughcolor=BG_DARK, length=180).pack(anchor="w")

        tk.Frame(left, bg=BORDER_COL, height=1).pack(fill="x", pady=12)

        styled_button(left, "▶  SOLVE & ANIMASI", self._start_solve, ACCENT_GREEN).pack(fill="x", pady=3)
        styled_button(left, "◀  Solusi Sebelumnya", self._prev_sol, ACCENT_BLUE).pack(fill="x", pady=3)
        styled_button(left, "▶  Solusi Berikutnya", self._next_sol, ACCENT_BLUE).pack(fill="x", pady=3)
        styled_button(left, "⏹  Stop", self._stop, ACCENT_RED).pack(fill="x", pady=3)

        tk.Frame(left, bg=BORDER_COL, height=1).pack(fill="x", pady=12)

        self.info_label = tk.Label(left, text="Siap", bg=BG_PANEL,
                                   fg=TEXT_MUTED, font=("Consolas", 9),
                                   wraplength=200, justify="left")
        self.info_label.pack(anchor="w")

        self.count_label = tk.Label(left, text="", bg=BG_PANEL,
                                    fg=ACCENT_GOLD, font=("Consolas", 11, "bold"))
        self.count_label.pack(anchor="w", pady=4)

        # ── Right Canvas ──
        right = tk.Frame(root, bg=BG_DARK, bd=2, relief="solid",
                         highlightbackground=BORDER_COL)
        right.pack(side="left", fill="both", expand=True)

        self.canvas = tk.Canvas(right, bg=BG_DARK, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

    def _get_n(self):
        try:
            n = int(self.n_entry.get())
            if n < 1 or n > 16:
                raise ValueError
            return n
        except ValueError:
            messagebox.showerror("Input Error", "Masukkan N antara 1 dan 16")
            return None

    def _start_solve(self):
        n = self._get_n()
        if n is None:
            return
        self.info_label.config(text="Mencari solusi...", fg=ACCENT_GOLD)
        self.count_label.config(text="")
        self.solutions = solve_nqueens(n)
        total = len(self.solutions)
        if total == 0:
            self.info_label.config(text="Tidak ada solusi!", fg=ACCENT_RED)
            return
        self.count_label.config(text=f"Total: {total} solusi")
        self.sol_index = 0
        self.info_label.config(text=f"Solusi 1 / {total}", fg=ACCENT_GREEN)
        self.anim_running = True
        t = threading.Thread(target=self._animate_placement, args=(n,), daemon=True)
        t.start()

    def _animate_placement(self, n):
        sol = self.solutions[self.sol_index]
        cell = min(self.CELL, 420 // n)
        self.canvas.delete("all")
        self._draw_empty_board(n, cell)
        for row in range(n):
            if not self.anim_running:
                break
            col = sol[row]
            self._place_queen(n, row, col, cell)
            time.sleep(self.speed_var.get())

    def _draw_empty_board(self, n, cell):
        c = self.canvas
        offset_x = 30
        offset_y = 30
        for row in range(n):
            for col in range(n):
                x1 = offset_x + col * cell
                y1 = offset_y + row * cell
                color = BOARD_LIGHT if (row + col) % 2 == 0 else BOARD_DARK
                c.create_rectangle(x1, y1, x1 + cell, y1 + cell,
                                   fill=color, outline="")
        # koordinat
        for i in range(n):
            c.create_text(offset_x + i * cell + cell // 2, offset_y - 12,
                          text=str(i + 1), fill=TEXT_MUTED, font=("Consolas", 8))
            c.create_text(offset_x - 12, offset_y + i * cell + cell // 2,
                          text=str(i + 1), fill=TEXT_MUTED, font=("Consolas", 8))

    def _place_queen(self, n, row, col, cell):
        offset_x = 30
        offset_y = 30
        sol = self.solutions[self.sol_index]
        # Highlight row & col
        for c2 in range(n):
            x1 = offset_x + c2 * cell
            y1 = offset_y + row * cell
            base = BOARD_LIGHT if (row + c2) % 2 == 0 else BOARD_DARK
            fill = "#4a3520" if c2 != col else base
            self.canvas.create_rectangle(x1, y1, x1 + cell, y1 + cell,
                                         fill=fill, outline="")
        for r2 in range(row):
            x1 = offset_x + col * cell
            y1 = offset_y + r2 * cell
            self.canvas.create_rectangle(x1, y1, x1 + cell, y1 + cell,
                                         fill="#4a3520", outline="")
        # Draw queen symbol
        x = offset_x + col * cell + cell // 2
        y = offset_y + row * cell + cell // 2
        r = cell // 2 - 4
        self.canvas.create_oval(x - r, y - r, x + r, y + r,
                                fill=QUEEN_COLOR, outline=BG_DARK, width=2)
        self.canvas.create_text(x, y, text="♛", font=("Arial", int(r * 1.3)),
                                 fill=BG_DARK)

    def _show_solution(self, idx):
        if not self.solutions:
            return
        n = len(self.solutions[0])
        cell = min(self.CELL, 420 // n)
        self.canvas.delete("all")
        self._draw_empty_board(n, cell)
        sol = self.solutions[idx]
        for row, col in enumerate(sol):
            self._place_queen(n, row, col, cell)
        total = len(self.solutions)
        self.info_label.config(text=f"Solusi {idx + 1} / {total}", fg=ACCENT_GREEN)

    def _prev_sol(self):
        if not self.solutions:
            return
        self.sol_index = (self.sol_index - 1) % len(self.solutions)
        self._show_solution(self.sol_index)

    def _next_sol(self):
        if not self.solutions:
            return
        self.sol_index = (self.sol_index + 1) % len(self.solutions)
        self._show_solution(self.sol_index)

    def _stop(self):
        self.anim_running = False
        self.info_label.config(text="Dihentikan", fg=ACCENT_RED)


# ─────────────────────────────────────────────
#  TAB 2 – KNIGHT'S TOUR
# ─────────────────────────────────────────────
class KnightsTourTab:
    CELL = 60

    def __init__(self, parent):
        self.parent = parent
        self.board_sol = None
        self.anim_running = False
        self._build_ui()

    def _build_ui(self):
        root = tk.Frame(self.parent, bg=BG_PANEL)
        root.pack(fill="both", expand=True, padx=20, pady=15)

        # ── Left Controls ──
        left = tk.Frame(root, bg=BG_PANEL, width=220)
        left.pack(side="left", fill="y", padx=(0, 20))
        left.pack_propagate(False)

        section_title(left, "⚙  Konfigurasi").pack(fill="x", pady=(0, 12))

        tk.Label(left, text="Ukuran Papan (N):", bg=BG_PANEL,
                 fg=TEXT_MUTED, font=("Consolas", 10)).pack(anchor="w")
        self.n_entry = styled_entry(left, width=6, default="6")
        self.n_entry.pack(anchor="w", pady=4)

        tk.Label(left, text="Baris Awal (0-based):", bg=BG_PANEL,
                 fg=TEXT_MUTED, font=("Consolas", 10)).pack(anchor="w", pady=(8, 0))
        self.row_entry = styled_entry(left, width=6, default="0")
        self.row_entry.pack(anchor="w", pady=4)

        tk.Label(left, text="Kolom Awal (0-based):", bg=BG_PANEL,
                 fg=TEXT_MUTED, font=("Consolas", 10)).pack(anchor="w", pady=(4, 0))
        self.col_entry = styled_entry(left, width=6, default="0")
        self.col_entry.pack(anchor="w", pady=4)

        self.speed_var = tk.DoubleVar(value=0.15)
        tk.Label(left, text="Kecepatan Animasi:", bg=BG_PANEL,
                 fg=TEXT_MUTED, font=("Consolas", 10)).pack(anchor="w", pady=(10, 0))
        tk.Scale(left, from_=0.02, to=1.0, resolution=0.02,
                 variable=self.speed_var, orient="horizontal",
                 bg=BG_CARD, fg=TEXT_PRIMARY, highlightthickness=0,
                 troughcolor=BG_DARK, length=180).pack(anchor="w")

        tk.Frame(left, bg=BORDER_COL, height=1).pack(fill="x", pady=12)

        styled_button(left, "▶  SOLVE & ANIMASI", self._start_solve, ACCENT_GREEN).pack(fill="x", pady=3)
        styled_button(left, "⏹  Stop", self._stop, ACCENT_RED).pack(fill="x", pady=3)

        tk.Frame(left, bg=BORDER_COL, height=1).pack(fill="x", pady=12)

        self.info_label = tk.Label(left, text="Siap", bg=BG_PANEL,
                                   fg=TEXT_MUTED, font=("Consolas", 9), wraplength=200)
        self.info_label.pack(anchor="w")

        self.move_label = tk.Label(left, text="", bg=BG_PANEL,
                                   fg=ACCENT_GOLD, font=("Consolas", 11, "bold"))
        self.move_label.pack(anchor="w", pady=4)

        # ── Right Canvas ──
        right = tk.Frame(root, bg=BG_DARK, bd=2, relief="solid",
                         highlightbackground=BORDER_COL)
        right.pack(side="left", fill="both", expand=True)

        self.canvas = tk.Canvas(right, bg=BG_DARK, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

    def _get_params(self):
        try:
            n = int(self.n_entry.get())
            r = int(self.row_entry.get())
            c = int(self.col_entry.get())
            if n < 1 or n > 10:
                raise ValueError("N harus 1-10")
            if not (0 <= r < n and 0 <= c < n):
                raise ValueError("Posisi awal di luar papan")
            return n, r, c
        except ValueError as e:
            messagebox.showerror("Input Error", str(e))
            return None

    def _start_solve(self):
        params = self._get_params()
        if params is None:
            return
        n, sr, sc = params
        self.info_label.config(text="Mencari solusi (Warnsdorff)...", fg=ACCENT_GOLD)
        self.move_label.config(text="")
        self.canvas.delete("all")

        def run():
            self.board_sol = solve_knights_tour(n, sr, sc)
            if self.board_sol is None:
                self.info_label.config(text="Tidak ada solusi ditemukan!", fg=ACCENT_RED)
                return
            self.info_label.config(text="Solusi ditemukan! Animasi...", fg=ACCENT_GREEN)
            self.anim_running = True
            self._animate(n, sr, sc)

        threading.Thread(target=run, daemon=True).start()

    def _animate(self, n, sr, sc):
        cell = min(self.CELL, 430 // n)
        offset_x = 30
        offset_y = 30

        board = self.board_sol
        total_moves = n * n
        # build sorted path
        path = [None] * total_moves
        for r in range(n):
            for c in range(n):
                path[board[r][c]] = (r, c)

        self.canvas.delete("all")
        self._draw_board(n, cell, offset_x, offset_y)

        # draw start square
        r0, c0 = path[0]
        x0 = offset_x + c0 * cell
        y0 = offset_y + r0 * cell
        self.canvas.create_rectangle(x0, y0, x0 + cell, y0 + cell,
                                     fill=KNIGHT_HEAD, outline="")
        self.canvas.create_text(x0 + cell // 2, y0 + cell // 2,
                                text="♞", font=("Arial", int(cell * 0.55)),
                                fill=BG_DARK, tags="knight")

        prev_r, prev_c = r0, c0
        for move in range(1, total_moves):
            if not self.anim_running:
                break
            cur_r, cur_c = path[move]
            # Color previous
            xp = offset_x + prev_c * cell
            yp = offset_y + prev_r * cell
            depth_color = self._lerp_color("#1a3a5c", "#58a6ff", move / total_moves)
            self.canvas.create_rectangle(xp, yp, xp + cell, yp + cell,
                                         fill=depth_color, outline="")
            self.canvas.create_text(xp + cell // 2, yp + cell // 2,
                                    text=str(move - 1), font=("Consolas", int(cell * 0.28)),
                                    fill=TEXT_PRIMARY)
            # Draw line
            x1 = offset_x + prev_c * cell + cell // 2
            y1 = offset_y + prev_r * cell + cell // 2
            x2 = offset_x + cur_c * cell + cell // 2
            y2 = offset_y + cur_r * cell + cell // 2
            self.canvas.create_line(x1, y1, x2, y2,
                                    fill=ACCENT_GOLD, width=2, arrow="last",
                                    arrowshape=(8, 10, 4))
            # Move knight
            self.canvas.delete("knight")
            xn = offset_x + cur_c * cell
            yn = offset_y + cur_r * cell
            self.canvas.create_rectangle(xn, yn, xn + cell, yn + cell,
                                         fill=KNIGHT_HEAD, outline="")
            self.canvas.create_text(xn + cell // 2, yn + cell // 2,
                                    text="♞", font=("Arial", int(cell * 0.55)),
                                    fill=BG_DARK, tags="knight")
            self.move_label.config(text=f"Langkah: {move} / {total_moves - 1}")
            prev_r, prev_c = cur_r, cur_c
            time.sleep(self.speed_var.get())

        # Final cell
        xf = offset_x + prev_c * cell
        yf = offset_y + prev_r * cell
        self.canvas.create_rectangle(xf, yf, xf + cell, yf + cell,
                                     fill=ACCENT_GREEN, outline="")
        self.canvas.create_text(xf + cell // 2, yf + cell // 2,
                                text=str(total_moves - 1), font=("Consolas", int(cell * 0.28)),
                                fill=BG_DARK)
        self.info_label.config(text="Tur Kuda selesai! ✓", fg=ACCENT_GREEN)

    def _lerp_color(self, c1, c2, t):
        r1, g1, b1 = int(c1[1:3], 16), int(c1[3:5], 16), int(c1[5:7], 16)
        r2, g2, b2 = int(c2[1:3], 16), int(c2[3:5], 16), int(c2[5:7], 16)
        r = int(r1 + (r2 - r1) * t)
        g = int(g1 + (g2 - g1) * t)
        b = int(b1 + (b2 - b1) * t)
        return f"#{r:02x}{g:02x}{b:02x}"

    def _draw_board(self, n, cell, ox, oy):
        for r in range(n):
            for c in range(n):
                x1, y1 = ox + c * cell, oy + r * cell
                color = "#2d3748" if (r + c) % 2 == 0 else "#1a202c"
                self.canvas.create_rectangle(x1, y1, x1 + cell, y1 + cell,
                                             fill=color, outline=BORDER_COL, width=1)
        for i in range(n):
            self.canvas.create_text(ox + i * cell + cell // 2, oy - 12,
                                    text=str(i), fill=TEXT_MUTED, font=("Consolas", 8))
            self.canvas.create_text(ox - 14, oy + i * cell + cell // 2,
                                    text=str(i), fill=TEXT_MUTED, font=("Consolas", 8))

    def _stop(self):
        self.anim_running = False
        self.info_label.config(text="Dihentikan", fg=ACCENT_RED)


# ─────────────────────────────────────────────
#  TAB 3 – KNAPSACK
# ─────────────────────────────────────────────
class KnapsackTab:
    def __init__(self, parent):
        self.parent = parent
        self.weights = [2, 5, 6, 9, 12, 14, 20]
        self.solution = None
        self.anim_running = False
        self._build_ui()

    def _build_ui(self):
        root = tk.Frame(self.parent, bg=BG_PANEL)
        root.pack(fill="both", expand=True, padx=20, pady=15)

        # ── Left Controls ──
        left = tk.Frame(root, bg=BG_PANEL, width=250)
        left.pack(side="left", fill="y", padx=(0, 20))
        left.pack_propagate(False)

        section_title(left, "⚙  Konfigurasi").pack(fill="x", pady=(0, 12))

        tk.Label(left, text="Daftar Berat (pisah koma):", bg=BG_PANEL,
                 fg=TEXT_MUTED, font=("Consolas", 10)).pack(anchor="w")
        self.weights_entry = styled_entry(left, width=22, default="2,5,6,9,12,14,20")
        self.weights_entry.pack(anchor="w", pady=4)

        tk.Label(left, text="Target Berat:", bg=BG_PANEL,
                 fg=TEXT_MUTED, font=("Consolas", 10)).pack(anchor="w", pady=(8, 0))
        self.target_entry = styled_entry(left, width=10, default="30")
        self.target_entry.pack(anchor="w", pady=4)

        self.speed_var = tk.DoubleVar(value=0.3)
        tk.Label(left, text="Kecepatan Animasi:", bg=BG_PANEL,
                 fg=TEXT_MUTED, font=("Consolas", 10)).pack(anchor="w", pady=(10, 0))
        tk.Scale(left, from_=0.05, to=2.0, resolution=0.05,
                 variable=self.speed_var, orient="horizontal",
                 bg=BG_CARD, fg=TEXT_PRIMARY, highlightthickness=0,
                 troughcolor=BG_DARK, length=200).pack(anchor="w")

        tk.Frame(left, bg=BORDER_COL, height=1).pack(fill="x", pady=12)

        styled_button(left, "▶  SOLVE & ANIMASI", self._start_solve, ACCENT_GREEN, 22).pack(fill="x", pady=3)
        styled_button(left, "🎲  Berat Acak", self._randomize, ACCENT_PINK, 22).pack(fill="x", pady=3)
        styled_button(left, "⏹  Stop", self._stop, ACCENT_RED, 22).pack(fill="x", pady=3)

        tk.Frame(left, bg=BORDER_COL, height=1).pack(fill="x", pady=12)

        self.info_label = tk.Label(left, text="Siap", bg=BG_PANEL,
                                   fg=TEXT_MUTED, font=("Consolas", 9), wraplength=230)
        self.info_label.pack(anchor="w")

        self.result_label = tk.Label(left, text="", bg=BG_PANEL,
                                     fg=ACCENT_GREEN, font=("Consolas", 10, "bold"),
                                     wraplength=230, justify="left")
        self.result_label.pack(anchor="w", pady=4)

        # ── Right Canvas ──
        right = tk.Frame(root, bg=BG_DARK, bd=2, relief="solid",
                         highlightbackground=BORDER_COL)
        right.pack(side="left", fill="both", expand=True)

        self.canvas = tk.Canvas(right, bg=BG_DARK, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)

    def _parse_inputs(self):
        try:
            weights = [int(x.strip()) for x in self.weights_entry.get().split(",")]
            target = int(self.target_entry.get())
            if not weights or target <= 0:
                raise ValueError
            return weights, target
        except ValueError:
            messagebox.showerror("Input Error", "Format: angka dipisah koma. Target: bilangan bulat positif.")
            return None

    def _start_solve(self):
        parsed = self._parse_inputs()
        if parsed is None:
            return
        self.weights, target = parsed
        self.info_label.config(text="Mencari solusi...", fg=ACCENT_GOLD)
        self.result_label.config(text="")
        self.canvas.delete("all")

        def run():
            sol = solve_knapsack(self.weights, target)
            self.solution = sol
            if sol is None:
                self.info_label.config(text="Tidak ada solusi ditemukan!", fg=ACCENT_RED)
                self._draw_all_items(self.weights, [], target)
            else:
                total = sum(self.weights[i] for i in sol)
                chosen_w = [self.weights[i] for i in sol]
                self.info_label.config(text="Solusi ditemukan! ✓", fg=ACCENT_GREEN)
                self.result_label.config(
                    text=f"Item dipilih: {chosen_w}\nTotal berat: {total} / {target}"
                )
                self.anim_running = True
                self._animate_solution(self.weights, sol, target)

        threading.Thread(target=run, daemon=True).start()

    def _animate_solution(self, weights, chosen_idx, target):
        n = len(weights)
        canvas = self.canvas
        canvas.delete("all")

        W = 680
        H = 460
        BAR_MAX_W = 420
        max_w = max(weights) if weights else 1

        # Title
        canvas.create_text(W // 2, 22, text="KNAPSACK VISUALIZATION",
                            fill=ACCENT_BLUE, font=("Consolas", 12, "bold"))

        # Target bar background
        canvas.create_text(30, 50, text=f"Target: {target}", anchor="w",
                            fill=ACCENT_GOLD, font=("Consolas", 10, "bold"))

        bar_h = 32
        gap = 12
        start_y = 75

        rects = []
        for i, w in enumerate(weights):
            y = start_y + i * (bar_h + gap)
            bw = int(BAR_MAX_W * w / max(weights))
            # background slot
            canvas.create_rectangle(140, y, 140 + BAR_MAX_W, y + bar_h,
                                     fill="#1c2230", outline=BORDER_COL)
            # item label
            canvas.create_text(130, y + bar_h // 2, text=f"Item {i + 1}",
                                anchor="e", fill=TEXT_MUTED, font=("Consolas", 9))
            # bar
            r = canvas.create_rectangle(140, y, 140 + bw, y + bar_h,
                                         fill=KNAP_ITEM, outline="")
            canvas.create_text(140 + bw + 5, y + bar_h // 2,
                                text=str(w), anchor="w",
                                fill=TEXT_PRIMARY, font=("Consolas", 9))
            rects.append((r, y, bw, w))

        # Animate
        chosen_set = set(chosen_idx)
        time.sleep(0.3)

        cumulative = 0
        for i in range(n):
            if not self.anim_running:
                break
            r, y, bw, w = rects[i]
            if i in chosen_set:
                canvas.itemconfig(r, fill=KNAP_CHOSEN)
                # checkmark
                canvas.create_text(560, y + bar_h // 2,
                                   text="✔  DIPILIH", fill=ACCENT_GREEN,
                                   font=("Consolas", 10, "bold"))
                cumulative += w
            else:
                canvas.itemconfig(r, fill=KNAP_REJECT)
                canvas.create_text(560, y + bar_h // 2,
                                   text="✘  LEWAT", fill=ACCENT_RED,
                                   font=("Consolas", 9))
            time.sleep(self.speed_var.get())

        # Draw cumulative progress bar
        if self.anim_running:
            py = start_y + n * (bar_h + gap) + 20
            canvas.create_text(30, py, text="Progress Berat:", anchor="w",
                                fill=TEXT_PRIMARY, font=("Consolas", 10, "bold"))
            canvas.create_rectangle(140, py + 20, 140 + BAR_MAX_W, py + 52,
                                     fill=BG_CARD, outline=BORDER_COL)
            fill_w = int(BAR_MAX_W * cumulative / max(target, cumulative))
            bar_color = ACCENT_GREEN if cumulative <= target else ACCENT_RED
            canvas.create_rectangle(140, py + 20, 140 + fill_w, py + 52,
                                     fill=bar_color, outline="")
            canvas.create_text(140 + BAR_MAX_W // 2, py + 36,
                                text=f"{cumulative} / {target}",
                                fill=BG_DARK, font=("Consolas", 11, "bold"))

    def _draw_all_items(self, weights, chosen_idx, target):
        n = len(weights)
        canvas = self.canvas
        canvas.delete("all")
        BAR_MAX_W = 420
        bar_h = 32
        gap = 12
        start_y = 75
        canvas.create_text(340, 22, text="KNAPSACK VISUALIZATION",
                            fill=ACCENT_BLUE, font=("Consolas", 12, "bold"))
        canvas.create_text(30, 50, text=f"Target: {target}", anchor="w",
                            fill=ACCENT_GOLD, font=("Consolas", 10, "bold"))
        for i, w in enumerate(weights):
            y = start_y + i * (bar_h + gap)
            bw = int(BAR_MAX_W * w / max(weights))
            canvas.create_rectangle(140, y, 140 + BAR_MAX_W, y + bar_h,
                                     fill="#1c2230", outline=BORDER_COL)
            canvas.create_text(130, y + bar_h // 2, text=f"Item {i + 1}",
                                anchor="e", fill=TEXT_MUTED, font=("Consolas", 9))
            canvas.create_rectangle(140, y, 140 + bw, y + bar_h,
                                     fill=KNAP_REJECT, outline="")
            canvas.create_text(140 + bw + 5, y + bar_h // 2,
                                text=str(w), anchor="w",
                                fill=TEXT_PRIMARY, font=("Consolas", 9))

    def _randomize(self):
        n = random.randint(5, 12)
        weights = sorted(random.randint(1, 25) for _ in range(n))
        target = random.randint(sum(weights[:3]), sum(weights[:n // 2 + 1]))
        self.weights_entry.delete(0, "end")
        self.weights_entry.insert(0, ",".join(map(str, weights)))
        self.target_entry.delete(0, "end")
        self.target_entry.insert(0, str(target))

    def _stop(self):
        self.anim_running = False
        self.info_label.config(text="Dihentikan", fg=ACCENT_RED)


# ─────────────────────────────────────────────
#  APLIKASI UTAMA
# ─────────────────────────────────────────────
class App:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Tugas Rekursif – Visualisasi Algoritma")
        self.root.geometry("1000x640")
        self.root.minsize(900, 580)
        self.root.configure(bg=BG_DARK)
        self._build_header()
        self._build_tabs()

    def _build_header(self):
        header = tk.Frame(self.root, bg=BG_PANEL, pady=10)
        header.pack(fill="x")

        tk.Label(header, text="⚡ TUGAS REKURSIF",
                 bg=BG_PANEL, fg=ACCENT_BLUE,
                 font=("Consolas", 16, "bold")).pack(side="left", padx=20)

        subtitle = "N-Queens  ·  Knight's Tour  ·  Knapsack"
        tk.Label(header, text=subtitle,
                 bg=BG_PANEL, fg=TEXT_MUTED,
                 font=("Consolas", 10)).pack(side="left", padx=10)

        tk.Frame(self.root, bg=BORDER_COL, height=1).pack(fill="x")

    def _build_tabs(self):
        style = ttk.Style()
        style.theme_use("default")
        style.configure("Dark.TNotebook",
                         background=BG_DARK, borderwidth=0)
        style.configure("Dark.TNotebook.Tab",
                         background=BG_CARD, foreground=TEXT_MUTED,
                         font=("Consolas", 10, "bold"),
                         padding=[18, 8], borderwidth=0)
        style.map("Dark.TNotebook.Tab",
                  background=[("selected", BG_PANEL)],
                  foreground=[("selected", ACCENT_BLUE)])

        nb = ttk.Notebook(self.root, style="Dark.TNotebook")
        nb.pack(fill="both", expand=True, padx=0, pady=0)

        # Tab 1
        f1 = tk.Frame(nb, bg=BG_PANEL)
        nb.add(f1, text="  ♛  N-Queens  ")
        NQueensTab(f1)

        # Tab 2
        f2 = tk.Frame(nb, bg=BG_PANEL)
        nb.add(f2, text="  ♞  Knight's Tour  ")
        KnightsTourTab(f2)

        # Tab 3
        f3 = tk.Frame(nb, bg=BG_PANEL)
        nb.add(f3, text="  🎒  Knapsack  ")
        KnapsackTab(f3)

    def run(self):
        self.root.mainloop()


if __name__ == "__main__":
    App().run()