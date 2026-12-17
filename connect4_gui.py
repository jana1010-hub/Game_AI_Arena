"""Connect Four window (Human vs AI) for Game AI Arena.
Opened from main.py with open_connect4(root). Uses connect4.py (Minimax + Alpha-Beta)."""
import tkinter as tk
from tkinter import messagebox, ttk

import connect4 as c4

CELL = 70
BG = "#222831"
PANEL = "#393E46"
BOARD_COLOR = "#1f4e9c"
HUMAN_COLOR = "#f6c945"   # yellow = human
AI_COLOR = "#e8564d"      # red = AI
EMPTY_COLOR = "#222831"
ALGOS = ["Minimax + Alpha-Beta", "Minimax"]


class Connect4Window:
    def __init__(self, parent):
        self.parent = parent
        self.win = tk.Toplevel(parent)
        self.win.title("Game AI Arena - Connect Four")
        self.win.configure(bg=BG)
        self.win.resizable(False, False)

        self.board = c4.new_board()
        self.game_over = False
        self.busy = False

        tk.Label(self.win, text="CONNECT FOUR", font=("Arial", 20, "bold"),
                 fg="white", bg=BG).pack(pady=(10, 0))
        tk.Label(self.win, text="You = Yellow   |   AI = Red   (click a column to drop a disc)",
                 font=("Arial", 10), fg="white", bg=BG).pack()

        # Settings
        settings = tk.Frame(self.win, bg=BG)
        settings.pack(pady=6)

        tk.Label(settings, text="AI Algorithm:", fg="white", bg=BG,
                 font=("Arial", 11, "bold")).grid(row=0, column=0, padx=4)
        self.algo_var = tk.StringVar(value=ALGOS[0])
        tk.OptionMenu(settings, self.algo_var, *ALGOS).grid(row=0, column=1, padx=4)

        tk.Label(settings, text="Depth:", fg="white", bg=BG,
                 font=("Arial", 11, "bold")).grid(row=0, column=2, padx=(12, 4))
        self.depth_var = tk.IntVar(value=4)
        tk.OptionMenu(settings, self.depth_var, 1, 2, 3, 4, 5).grid(row=0, column=3, padx=4)

        # Board
        self.canvas = tk.Canvas(self.win, width=c4.COLS * CELL, height=c4.ROWS * CELL,
                                bg=BOARD_COLOR, highlightthickness=0)
        self.canvas.pack(padx=15, pady=6)
        self.canvas.bind("<Button-1>", self.on_click)

        self.status = tk.Label(self.win, text="Your turn", font=("Arial", 13, "bold"),
                               fg="white", bg=BG)
        self.status.pack(pady=2)

        # Buttons
        buttons = tk.Frame(self.win, bg=BG)
        buttons.pack(pady=6)
        tk.Button(buttons, text="New Game", font=("Arial", 11, "bold"),
                  command=self.new_game).pack(side="left", padx=5)
        tk.Button(buttons, text="Compare Minimax vs Alpha-Beta", font=("Arial", 11, "bold"),
                  bg=PANEL, fg="white", command=self.compare).pack(side="left", padx=5)

        # AI stats
        stats = tk.LabelFrame(self.win, text="AI Results", font=("Arial", 12, "bold"),
                              fg="white", bg=PANEL, padx=15, pady=8)
        stats.pack(pady=8, padx=20, fill="x")
        self.lbl_algo = self._stat_label(stats, "Algorithm: --")
        self.lbl_move = self._stat_label(stats, "Chosen Column: --")
        self.lbl_nodes = self._stat_label(stats, "Expanded Nodes: --")
        self.lbl_time = self._stat_label(stats, "Execution Time: --")

        self.draw()

    @staticmethod
    def _stat_label(parent, text):
        lbl = tk.Label(parent, text=text, font=("Arial", 11), fg="white", bg=PANEL)
        lbl.pack(anchor="w")
        return lbl

    # ---------- drawing ----------
    def draw(self, win_cells=None):
        self.canvas.delete("all")
        win_cells = set(win_cells or [])
        pad = 6
        for r in range(c4.ROWS):
            for col in range(c4.COLS):
                x1, y1 = col * CELL + pad, r * CELL + pad
                x2, y2 = (col + 1) * CELL - pad, (r + 1) * CELL - pad
                v = self.board[r][col]
                color = EMPTY_COLOR if v == 0 else (HUMAN_COLOR if v == c4.HUMAN else AI_COLOR)
                outline = "white" if (r, col) in win_cells else BOARD_COLOR
                width = 4 if (r, col) in win_cells else 1
                self.canvas.create_oval(x1, y1, x2, y2, fill=color, outline=outline, width=width)

    # ---------- game flow ----------
    def new_game(self):
        self.board = c4.new_board()
        self.game_over = False
        self.busy = False
        self.status.config(text="Your turn")
        self.lbl_algo.config(text="Algorithm: --")
        self.lbl_move.config(text="Chosen Column: --")
        self.lbl_nodes.config(text="Expanded Nodes: --")
        self.lbl_time.config(text="Execution Time: --")
        self.draw()

    def on_click(self, event):
        if self.busy or self.game_over:
            return
        col = event.x // CELL
        if not (0 <= col < c4.COLS) or self.board[0][col] != 0:
            return
        self.board = c4.drop(self.board, col, c4.HUMAN)
        self.draw()
        if self.check_end(c4.HUMAN):
            return
        self.busy = True
        self.status.config(text="AI is thinking...")
        self.win.after(50, self.ai_turn)  # let the UI repaint first

    def ai_turn(self):
        use_ab = self.algo_var.get() == "Minimax + Alpha-Beta"
        col, st = c4.ai_move(self.board, self.depth_var.get(), use_ab)
        self.board = c4.drop(self.board, col, c4.AI)
        self.draw()

        self.lbl_algo.config(text=f"Algorithm: {st['algo']} (depth {st['depth']})")
        self.lbl_move.config(text=f"Chosen Column: {col + 1}")
        self.lbl_nodes.config(text=f"Expanded Nodes: {st['nodes']}")
        self.lbl_time.config(text=f"Execution Time: {st['time_ms']:.3f} ms")

        self.busy = False
        if not self.check_end(c4.AI):
            self.status.config(text="Your turn")

    def check_end(self, player):
        cells = c4.winning_cells(self.board, player)
        if cells:
            self.game_over = True
            self.draw(cells)
            msg = "You win!" if player == c4.HUMAN else "AI wins!"
            self.status.config(text=msg)
            messagebox.showinfo("Game Over", msg, parent=self.win)
            return True
        if c4.is_full(self.board):
            self.game_over = True
            self.status.config(text="Draw!")
            messagebox.showinfo("Game Over", "It's a draw!", parent=self.win)
            return True
        return False

    # ---------- comparison ----------
    def compare(self):
        if self.busy:
            return
        if self.game_over:
            messagebox.showinfo("Compare", "The game is over. Start a new game first.", parent=self.win)
            return
        depth = self.depth_var.get()
        self.win.config(cursor="watch")
        self.win.update_idletasks()
        rows = []
        for use_ab in (False, True):
            col, st = c4.ai_move(self.board, depth, use_ab)
            rows.append((st["algo"], col + 1, st["value"], st["nodes"], f"{st['time_ms']:.3f}"))
        self.win.config(cursor="")

        comp = tk.Toplevel(self.win)
        comp.title(f"Minimax vs Alpha-Beta (depth {depth})")
        comp.configure(bg=BG)
        cols = ("Algorithm", "Column", "Value", "Expanded Nodes", "Run Time (ms)")
        tree = ttk.Treeview(comp, columns=cols, show="headings", height=2)
        for c in cols:
            tree.heading(c, text=c)
            tree.column(c, anchor="center", width=130)
        for r in rows:
            tree.insert("", "end", values=r)
        tree.pack(padx=10, pady=10)
        saved = 100 * (1 - rows[1][3] / rows[0][3]) if rows[0][3] else 0
        tk.Label(comp, text=f"Alpha-Beta expanded {saved:.1f}% fewer nodes (same chosen move value).",
                 fg="white", bg=BG, font=("Arial", 10)).pack(pady=(0, 10))


def open_connect4(parent):
    Connect4Window(parent)
