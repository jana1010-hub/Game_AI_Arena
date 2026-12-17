from collections import deque
import time

DIRECTIONS = [(0, 1), (1, 0), (0, -1), (-1, 0)]

def is_valid_cell(grid, cell):
    if not grid or not grid[0]:
        return False

    row, col = cell
    rows = len(grid)
    cols = len(grid[0])

    inside_grid = 0 <= row < rows and 0 <= col < cols
    if not inside_grid:
        return False

    return grid[row][col] == 0

def get_neighbors(grid, cell):
    
    row, col = cell
    neighbors = []

    for delta_row, delta_col in DIRECTIONS:
        next_cell = (row + delta_row, col + delta_col)

        if is_valid_cell(grid, next_cell):
            neighbors.append(next_cell)

    return neighbors


def build_path(parent_map, goal):
    if goal not in parent_map:
        return []

    path = []
    current_cell = goal

    while current_cell is not None:
        path.append(current_cell)
        current_cell = parent_map[current_cell]

    path.reverse()
    return path

def make_result(path, visited, expanded_nodes, start_time, optimal):
    found = len(path) > 0

    if found:
        path_length = len(path) - 1
    else:
        path_length = 0

    return {
        "path": path,
        "visited": visited,
        "expanded_nodes": expanded_nodes,
        "run_time": time.perf_counter() - start_time,
        "path_length": path_length,
        "found": found,
        "optimal": optimal if found else False
    }


def bfs(grid, start, goal):
    
   """ Breadth-First Search"""
   start_time = time.perf_counter()

   if not is_valid_cell(grid, start) or not is_valid_cell(grid, goal):
        return make_result([], [], 0, start_time, True)

   queue = deque([start])

   discovered = {start}
   parent_map = {start: None}

   visited_order = []
   expanded_nodes = 0

   while queue:
        current_cell = queue.popleft()
        visited_order.append(current_cell)

        if current_cell == goal:
            break

        expanded_nodes += 1

        for next_cell in get_neighbors(grid, current_cell):
            if next_cell not in discovered:
                discovered.add(next_cell)
                parent_map[next_cell] = current_cell
                queue.append(next_cell)

   path = build_path(parent_map, goal)
   return make_result(
        path, visited_order, expanded_nodes, start_time, optimal=True
    )


def dfs(grid, start, goal):
    """
    Depth-First Search
    
    """
    start_time = time.perf_counter()

    if not is_valid_cell(grid, start) or not is_valid_cell(grid, goal):
        return make_result([], [], 0, start_time, False)

    stack = [start]

    discovered = {start}
    parent_map = {start: None}

    visited_order = []
    expanded_nodes = 0

    while stack:
        current_cell = stack.pop()
        visited_order.append(current_cell)

        if current_cell == goal:
            break

        expanded_nodes += 1

        neighbors = get_neighbors(grid, current_cell)

        for next_cell in reversed(neighbors):
            if next_cell not in discovered:
                discovered.add(next_cell)
                parent_map[next_cell] = current_cell
                stack.append(next_cell)

    path = build_path(parent_map, goal)

    return make_result(
        path, visited_order, expanded_nodes, start_time, optimal=False
    )

def ids(grid, start, goal, max_depth=None):
    """
    Iterative Deepening Search

    """
    start_time = time.perf_counter()

    if not is_valid_cell(grid, start) or not is_valid_cell(grid, goal):
        return make_result([], [], 0, start_time, True)

    rows = len(grid)
    cols = len(grid[0])


    if max_depth is None:
        max_depth = (rows * cols) - 1

    all_visited = []
    visited_set = set()
    expanded_nodes = 0

    def depth_limited_search(
        current_cell, current_depth, depth_limit,
        path_so_far, best_depth_seen
    ):
        nonlocal expanded_nodes

    
        if current_cell not in visited_set:
            visited_set.add(current_cell)
            all_visited.append(current_cell)

        if current_cell == goal:
            return list(path_so_far)

        if current_depth == depth_limit:
            return None

        previous_depth = best_depth_seen.get(current_cell)

        if previous_depth is not None and previous_depth <= current_depth:
            return None

        best_depth_seen[current_cell] = current_depth
        expanded_nodes += 1

        for next_cell in get_neighbors(grid, current_cell):
            if next_cell not in path_so_far:
                path_so_far.append(next_cell)

                found_path = depth_limited_search(
                    next_cell,
                    current_depth + 1,
                    depth_limit,
                    path_so_far,
                    best_depth_seen
                )

                if found_path is not None:
                    return found_path
                path_so_far.pop()

        return None

    for depth_limit in range(max_depth + 1):
        found_path = depth_limited_search(
            start,
            0,
            depth_limit,
            [start],
            {}
        )

        if found_path is not None:
            return make_result(
                found_path,
                all_visited,
                expanded_nodes,
                start_time,
                optimal=True
            )

    return make_result(
        [],
        all_visited,
        expanded_nodes,
        start_time,
        optimal=False
    )

import heapq
import time

DIRECTIONS = [(0, 1), (1, 0), (0, -1), (-1, 0)]


def is_valid_cell(grid, cell):
    if not grid or not grid[0]:
        return False

    row, col = cell
    rows = len(grid)
    cols = len(grid[0])

    if not (0 <= row < rows and 0 <= col < cols):
        return False

    return grid[row][col] == 0


def get_neighbors(grid, cell):
    row, col = cell
    neighbors = []

    for delta_row, delta_col in DIRECTIONS:
        next_cell = (row + delta_row, col + delta_col)
        if is_valid_cell(grid, next_cell):
            neighbors.append(next_cell)

    return neighbors


def build_path(parent_map, goal):
    if goal not in parent_map:
        return []

    path = []
    current = goal

    while current is not None:
        path.append(current)
        current = parent_map[current]

    path.reverse()
    return path


def make_result(path, visited, expanded_nodes, start_time, optimal):
    found = len(path) > 0
    path_length = len(path) - 1 if found else 0

    return {
        "path": path,
        "visited": visited,
        "expanded_nodes": expanded_nodes,
        "run_time": time.perf_counter() - start_time,
        "path_length": path_length,
        "found": found,
        "optimal": optimal if found else False,
    }


def manhattan_distance(cell, goal):
    """
    Heuristic function h(n): Manhattan distance on a 4-directional grid.
    Admissible and consistent because each valid step has cost 1 and
    never overestimates the remaining grid steps to the goal.
    """
    return abs(cell[0] - goal[0]) + abs(cell[1] - goal[1])


# Search Type: Uniform Cost Search (UCS)

def ucs(grid, start, goal):
    """Uniform Cost Search (each step has cost = 1)."""
    start_time = time.perf_counter()

    if not is_valid_cell(grid, start) or not is_valid_cell(grid, goal):
        return make_result([], [], 0, start_time, optimal=True)

    frontier = [(0, start)]
    cost_so_far = {start: 0}
    parent_map = {start: None}
    closed_set = set()
    visited_order = []
    expanded_nodes = 0

    while frontier:
        current_cost, current_cell = heapq.heappop(frontier)

        if current_cell in closed_set:
            continue

        closed_set.add(current_cell)
        visited_order.append(current_cell)

        if current_cell == goal:
            break

        expanded_nodes += 1

        for next_cell in get_neighbors(grid, current_cell):
            new_cost = current_cost + 1
            if next_cell not in cost_so_far or new_cost < cost_so_far[next_cell]:
                cost_so_far[next_cell] = new_cost
                parent_map[next_cell] = current_cell
                heapq.heappush(frontier, (new_cost, next_cell))

    path = build_path(parent_map, goal)
    return make_result(path, visited_order, expanded_nodes, start_time, optimal=True)


# Search Type: Greedy Best-First Search

def greedy_best_first(grid, start, goal, heuristic=manhattan_distance):
    """Greedy Best-First Search using f(n) = h(n)."""
    start_time = time.perf_counter()

    if not is_valid_cell(grid, start) or not is_valid_cell(grid, goal):
        return make_result([], [], 0, start_time, optimal=False)

    frontier = [(heuristic(start, goal), start)]
    parent_map = {start: None}
    discovered = {start}
    visited_order = []
    expanded_nodes = 0

    while frontier:
        _, current_cell = heapq.heappop(frontier)
        visited_order.append(current_cell)

        if current_cell == goal:
            break

        expanded_nodes += 1

        for next_cell in get_neighbors(grid, current_cell):
            if next_cell not in discovered:
                discovered.add(next_cell)
                parent_map[next_cell] = current_cell
                heapq.heappush(frontier, (heuristic(next_cell, goal), next_cell))

    path = build_path(parent_map, goal)
    return make_result(path, visited_order, expanded_nodes, start_time, optimal=False)

# Search Type: A* Search

def a_star(grid, start, goal, heuristic=manhattan_distance):
    """A* Search using f(n) = g(n) + h(n)."""
    start_time = time.perf_counter()

    if not is_valid_cell(grid, start) or not is_valid_cell(grid, goal):
        return make_result([], [], 0, start_time, optimal=True)

    g_score = {start: 0}
    frontier = [(heuristic(start, goal), 0, start)]
    parent_map = {start: None}
    closed_set = set()
    visited_order = []
    expanded_nodes = 0

    while frontier:
        _, current_g, current_cell = heapq.heappop(frontier)

        if current_cell in closed_set:
            continue

        closed_set.add(current_cell)
        visited_order.append(current_cell)

        if current_cell == goal:
            break

        expanded_nodes += 1

        for next_cell in get_neighbors(grid, current_cell):
            tentative_g = current_g + 1
            if next_cell not in g_score or tentative_g < g_score[next_cell]:
                g_score[next_cell] = tentative_g
                parent_map[next_cell] = current_cell
                f_score = tentative_g + heuristic(next_cell, goal)
                heapq.heappush(frontier, (f_score, tentative_g, next_cell))

    path = build_path(parent_map, goal)
    return make_result(path, visited_order, expanded_nodes, start_time, optimal=True)