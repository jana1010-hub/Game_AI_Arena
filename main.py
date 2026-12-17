import tkinter as tk
from tkinter import messagebox, ttk
from solver import bfs, dfs, ids, ucs, greedy_best_first, a_star
from maze import ROWS, COLS, START, GOAL, WALLS, create_grid
from connect4_gui import open_connect4

root = tk.Tk()
root.title("Game AI Arena - Maze Solver")
root.geometry("1080x700")
root.configure(bg="#222831")

CELL_SIZE = 34
current_start = START
current_goal = GOAL
current_walls = set(WALLS)
maze = create_grid(ROWS, COLS, current_walls)

main_container = tk.Frame(root, bg="#222831")
main_container.pack(expand=True, fill="both", padx=15, pady=10)

left_frame = tk.Frame(main_container, bg="#222831")
left_frame.pack(side="left", padx=15, anchor="n")

right_frame = tk.Frame(main_container, bg="#222831")
right_frame.pack(side="right", expand=True, fill="both", padx=15, anchor="n")

canvas = tk.Canvas(
    left_frame,
    width=COLS * CELL_SIZE,
    height=ROWS * CELL_SIZE,
    bg="white"
)
canvas.pack(pady=10)


def draw_grid(visited_set=None, path_set=None):
    visited_set = visited_set or set()
    path_set = path_set or set()
    canvas.delete("all")

    for row in range(ROWS):
        for col in range(COLS):
            x1 = col * CELL_SIZE
            y1 = row * CELL_SIZE
            x2 = x1 + CELL_SIZE
            y2 = y1 + CELL_SIZE

            color = "white"

            if maze[row][col] == 1:
                color = "black"
            elif (row, col) == current_start:
                color = "green"
            elif (row, col) == current_goal:
                color = "red"
            elif (row, col) in path_set:
                color = "gold"
            elif (row, col) in visited_set:
                color = "skyblue"

            canvas.create_rectangle(
                x1, y1, x2, y2,
                fill=color,
                outline="gray"
            )

def handle_canvas_click(event):
    global maze, current_start, current_goal
    col = event.x // CELL_SIZE
    row = event.y // CELL_SIZE

    if 0 <= row < ROWS and 0 <= col < COLS:
        clicked = (row, col)
        mode = edit_mode.get()

        if mode == "WALL":
            if clicked != current_start and clicked != current_goal:
                if clicked in current_walls:
                    current_walls.remove(clicked)
                else:
                    current_walls.add(clicked)
                maze = create_grid(ROWS, COLS, current_walls)

        elif mode == "START":
            if clicked != current_goal:
                current_walls.discard(clicked)
                current_start = clicked
                maze = create_grid(ROWS, COLS, current_walls)

        elif mode == "GOAL":
            if clicked != current_start:
                current_walls.discard(clicked)
                current_goal = clicked
                maze = create_grid(ROWS, COLS, current_walls)

        draw_grid()


canvas.bind("<Button-1>", handle_canvas_click)

legend_frame = tk.LabelFrame(
    left_frame,
    text="Color Guide",
    font=("Arial", 10, "bold"),
    fg="white",
    bg="#393E46",
    padx=8,
    pady=6
)
legend_frame.pack(pady=8, fill="x")

legend_items = [
    ("Start", "green"),
    ("Goal", "red"),
    ("Wall", "black"),
    ("Empty", "white"),
    ("Visited", "skyblue"),
    ("Path", "gold"),
]

for item, color in legend_items:
    legend_label = tk.Label(
        legend_frame,
        text=f" {item} ",
        bg=color,
        fg="white" if color not in ("white", "skyblue", "gold") else "black",
        font=("Arial", 9, "bold")
    )
    legend_label.pack(side="left", padx=4, expand=True)

title = tk.Label(
    right_frame,
    text="GAME AI ARENA",
    font=("Arial", 20, "bold"),
    fg="white",
    bg="#222831"
)
title.pack(pady=(5, 8))

connect4_button = tk.Button(
    right_frame,
    text="Play Connect Four (Minimax / Alpha-Beta)",
    font=("Arial", 11, "bold"),
    bg="#00ADB5",
    fg="white",
    command=lambda: open_connect4(root)
)
connect4_button.pack(pady=4, fill="x")

edit_mode = tk.StringVar(value="WALL")

mode_frame = tk.Frame(right_frame, bg="#222831")
mode_frame.pack(pady=10)

tk.Radiobutton(
    mode_frame, text="Toggle Wall", variable=edit_mode, value="WALL",
    indicatoron=0, width=12, font=("Arial", 10, "bold"),
    bg="#393E46", fg="white", selectcolor="#00ADB5"
).pack(side="left", padx=4)

tk.Radiobutton(
    mode_frame, text="Set Start", variable=edit_mode, value="START",
    indicatoron=0, width=12, font=("Arial", 10, "bold"),
    bg="#393E46", fg="white", selectcolor="green"
).pack(side="left", padx=4)

tk.Radiobutton(
    mode_frame, text="Set Goal", variable=edit_mode, value="GOAL",
    indicatoron=0, width=12, font=("Arial", 10, "bold"),
    bg="#393E46", fg="white", selectcolor="red"
).pack(side="left", padx=4)


def reset_maze():
    global current_start, current_goal, current_walls, maze

    current_start = START
    current_goal = GOAL
    current_walls = set()
    maze = create_grid(ROWS, COLS, current_walls)

    algorithm_result.config(text="Algorithm: --")
    path_result.config(text="Path Length: --")
    expanded_result.config(text="Expanded Nodes: --")
    time_result.config(text="Execution Time: --")

    draw_grid()


reset_button = tk.Button(
    right_frame,
    text="Reset Maze",
    font=("Arial", 11, "bold"),
    command=reset_maze
)
reset_button.pack(pady=4, fill="x")

# Algorithm selection
algorithm_label = tk.Label(
    right_frame,
    text="Choose Search Algorithm:",
    font=("Arial", 11, "bold"),
    fg="white",
    bg="#222831"
)
algorithm_label.pack(pady=(10, 2))

algorithms = [
    "BFS",
    "DFS",
    "IDS",
    "UCS",
    "Greedy Best-First",
    "A*"
]

selected_algorithm = tk.StringVar()
selected_algorithm.set("BFS")

algorithm_menu = tk.OptionMenu(
    right_frame,
    selected_algorithm,
    *algorithms
)
algorithm_menu.config(
    font=("Arial", 11),
    width=22
)
algorithm_menu.pack(pady=4, fill="x")

ALGO_FUNCTIONS = {
    "BFS": bfs,
    "DFS": dfs,
    "IDS": ids,
    "UCS": ucs,
    "Greedy Best-First": greedy_best_first,
    "A*": a_star,
}


def solve_maze():
    algorithm = selected_algorithm.get()
    solver_fn = ALGO_FUNCTIONS.get(algorithm)

    if solver_fn is None:
        messagebox.showwarning("Unsupported Algorithm", f"No solver linked for: {algorithm}")
        return

    result = solver_fn(maze, current_start, current_goal)

    visited_set = set(result.get("visited", []))
    path_list = result.get("path", [])
    path_set = set(path_list)

    draw_grid(visited_set=visited_set, path_set=path_set)

    algorithm_result.config(text=f"Algorithm: {algorithm}")
    expanded_result.config(text=f"Expanded Nodes: {result.get('expanded_nodes', 0)}")
    time_result.config(text=f"Execution Time: {result.get('run_time', 0.0) * 1000:.3f} ms")

    if result.get("found"):
        path_result.config(text=f"Path Length: {result.get('path_length', 0)}")
    else:
        path_result.config(text="Path Length: No path found")
        messagebox.showinfo("No Path", "No valid path was found from Start to Goal.")


def compare_all_algorithms():
    comp_win = tk.Toplevel(root)
    comp_win.title("Algorithms Comparison Table")
    comp_win.geometry("620x250")
    comp_win.configure(bg="#222831")

    columns = ("Algorithm", "Path Length", "Expanded Nodes", "Run Time (ms)", "Optimal")
    tree = ttk.Treeview(comp_win, columns=columns, show="headings", height=7)

    for col in columns:
        tree.heading(col, text=col)
        tree.column(col, anchor="center", width=115)

    for name, fn in ALGO_FUNCTIONS.items():
        res = fn(maze, current_start, current_goal)
        path_len = res.get("path_length", 0) if res.get("found") else "No Path"
        exp_nodes = res.get("expanded_nodes", 0)
        run_ms = f"{res.get('run_time', 0.0) * 1000:.3f}"
        is_opt = "Yes" if res.get("optimal") else "No"

        tree.insert("", "end", values=(name, path_len, exp_nodes, run_ms, is_opt))

    tree.pack(expand=True, fill="both", padx=10, pady=10)


solve_button = tk.Button(
    right_frame,
    text="Solve Maze",
    font=("Arial", 12, "bold"),
    bg="#00ADB5",
    fg="white",
    command=solve_maze
)
solve_button.pack(pady=(10, 4), fill="x")

compare_button = tk.Button(
    right_frame,
    text="Compare All Algorithms",
    font=("Arial", 11, "bold"),
    bg="#393E46",
    fg="white",
    command=compare_all_algorithms
)
compare_button.pack(pady=4, fill="x")

results_frame = tk.LabelFrame(
    right_frame,
    text="Maze Results",
    font=("Arial", 12, "bold"),
    fg="white",
    bg="#393E46",
    padx=15,
    pady=10
)
results_frame.pack(pady=12, fill="x")

algorithm_result = tk.Label(
    results_frame,
    text="Algorithm: --",
    font=("Arial", 11),
    fg="white",
    bg="#393E46"
)
algorithm_result.pack(anchor="w", pady=2)

path_result = tk.Label(
    results_frame,
    text="Path Length: --",
    font=("Arial", 11),
    fg="white",
    bg="#393E46"
)
path_result.pack(anchor="w", pady=2)

expanded_result = tk.Label(
    results_frame,
    text="Expanded Nodes: --",
    font=("Arial", 11),
    fg="white",
    bg="#393E46"
)
expanded_result.pack(anchor="w", pady=2)

time_result = tk.Label(
    results_frame,
    text="Execution Time: --",
    font=("Arial", 11),
    fg="white",
    bg="#393E46"
)
time_result.pack(anchor="w", pady=2)

draw_grid()
root.mainloop()