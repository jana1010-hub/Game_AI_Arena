"""Connect Four + Minimax and Minimax with Alpha-Beta pruning (written from scratch).
Board: 6 rows x 7 cols, board[r][c], row 0 = top.  0 empty, 1 = human, 2 = AI.
State = board + player to move.  Action = drop a disc in a non-full column.
Goal test = 4 in a row (or full board = draw)."""
import time

ROWS, COLS = 6, 7
HUMAN, AI = 1, 2
ORDER = [3, 2, 4, 1, 5, 0, 6]  # centre-first move ordering helps pruning
INF = 10 ** 9


def new_board():
    return [[0] * COLS for _ in range(ROWS)]


def valid_moves(b):
    return [c for c in ORDER if b[0][c] == 0]


def drop(b, col, p):
    """Return a NEW board with p's disc dropped in col."""
    nb = [row[:] for row in b]
    for r in range(ROWS - 1, -1, -1):
        if nb[r][col] == 0:
            nb[r][col] = p
            return nb
    return None


def winning_cells(b, p):
    """List of the 4 cells forming a win for p, or None."""
    for r in range(ROWS):
        for c in range(COLS):
            for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                cells = [(r + i * dr, c + i * dc) for i in range(4)]
                if all(0 <= rr < ROWS and 0 <= cc < COLS and b[rr][cc] == p for rr, cc in cells):
                    return cells
    return None


def is_full(b):
    return all(b[0][c] != 0 for c in range(COLS))


def _window_score(w, p):
    """Score of 4 consecutive cells for player p."""
    opp = HUMAN if p == AI else AI
    n_p, n_o, n_e = w.count(p), w.count(opp), w.count(0)
    if n_p == 3 and n_e == 1:
        return 5
    if n_p == 2 and n_e == 2:
        return 2
    if n_o == 3 and n_e == 1:
        return -4
    return 0


def evaluate(b):
    """Heuristic evaluation from the AI's point of view.
    + centre column control, + open 3s/2s for AI, - open 3s for the human."""
    score = sum(3 for r in range(ROWS) if b[r][3] == AI) - sum(3 for r in range(ROWS) if b[r][3] == HUMAN)
    for r in range(ROWS):
        for c in range(COLS):
            for dr, dc in ((0, 1), (1, 0), (1, 1), (1, -1)):
                if 0 <= r + 3 * dr < ROWS and 0 <= c + 3 * dc < COLS:
                    w = [b[r + i * dr][c + i * dc] for i in range(4)]
                    score += _window_score(w, AI)
    return score


class Counter:
    nodes = 0


def _terminal(b, depth):
    """Returns (is_terminal, value) ; wins are scaled by remaining depth (faster win = better)."""
    if winning_cells(b, AI):
        return True, 100000 + depth
    if winning_cells(b, HUMAN):
        return True, -100000 - depth
    if is_full(b):
        return True, 0
    return False, 0


def minimax(b, depth, maximizing, cnt):
    """Plain Minimax (no pruning)."""
    cnt.nodes += 1
    term, val = _terminal(b, depth)
    if term:
        return val, None
    if depth == 0:
        return evaluate(b), None
    best_col = None
    if maximizing:
        best = -INF
        for col in valid_moves(b):
            v, _ = minimax(drop(b, col, AI), depth - 1, False, cnt)
            if v > best:
                best, best_col = v, col
        return best, best_col
    best = INF
    for col in valid_moves(b):
        v, _ = minimax(drop(b, col, HUMAN), depth - 1, True, cnt)
        if v < best:
            best, best_col = v, col
    return best, best_col


def alphabeta(b, depth, alpha, beta, maximizing, cnt):
    """Minimax with Alpha-Beta pruning: stop exploring a node once beta <= alpha."""
    cnt.nodes += 1
    term, val = _terminal(b, depth)
    if term:
        return val, None
    if depth == 0:
        return evaluate(b), None
    best_col = None
    if maximizing:
        best = -INF
        for col in valid_moves(b):
            v, _ = alphabeta(drop(b, col, AI), depth - 1, alpha, beta, False, cnt)
            if v > best:
                best, best_col = v, col
            alpha = max(alpha, best)
            if alpha >= beta:
                break  # beta cut-off
        return best, best_col
    best = INF
    for col in valid_moves(b):
        v, _ = alphabeta(drop(b, col, HUMAN), depth - 1, alpha, beta, True, cnt)
        if v < best:
            best, best_col = v, col
        beta = min(beta, best)
        if alpha >= beta:
            break  # alpha cut-off
    return best, best_col


def ai_move(b, depth, use_ab=True):
    """Returns (column, stats dict). The AI always maximizes."""
    cnt, t0 = Counter(), time.perf_counter()
    if use_ab:
        val, col = alphabeta(b, depth, -INF, INF, True, cnt)
    else:
        val, col = minimax(b, depth, True, cnt)
    return col, dict(value=val, nodes=cnt.nodes, time_ms=(time.perf_counter() - t0) * 1000,
                     algo="Minimax + Alpha-Beta" if use_ab else "Minimax", depth=depth)
