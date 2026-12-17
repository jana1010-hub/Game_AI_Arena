
# Maze Grid Settings

ROWS = 10
COLS = 10

# Start and Goal positions
START = (0, 0)
GOAL = (9, 9)

# Wall positions
WALLS = set()

def create_grid(rows, cols, walls=None):
    wall_set = set() if walls is None else set(walls)
    grid = []

    for r in range(rows):
        row = []
        for c in range(cols):
            if (r, c) in wall_set:
                row.append(1)
            else:
                row.append(0)
        grid.append(row)

    return grid
def is_valid_cell(row, col, grid):
    if not grid or not grid[0]:
        return False
    rows = len(grid)
    cols = len(grid[0])
    return 0 <= row < rows and 0 <= col < cols and grid[row][col] == 0
import random


def generate_random_maze(rows, cols, start, goal, wall_prob=0.25, seed=None):
    rng = random.Random(seed)
    walls = set()

    for r in range(rows):
        for c in range(cols):
            pos = (r, c)
            if pos != start and pos != goal and rng.random() < wall_prob:
                walls.add(pos)

    return walls