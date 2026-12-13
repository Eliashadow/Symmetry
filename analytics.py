"""
Analytical module graphs and other
"""
import math
from datetime import datetime
import time
import random
import os
import matplotlib
import matplotlib.pyplot as plt

from config import X, O, EMPTY
from rules import check_game, build_lines_by_cell, get_cell_priority, get_winning_lines
import bfs
from counting import burnside, cycle_index
from symmetry_group import symmetry_group
from bot import get_bot_move, check_win

matplotlib.use('Agg')
FOLDER = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'plots')
bfs_cache = {} # saves for a few games

def symmetry_stats(m, n, torus=False):
    symm_torr = None
    if m >= 3 and n >= 3:
        symm_torr = len(symmetry_group(m, n, True))
    symm = len(symmetry_group(m, n, False))
    return {
        'board_order': symm,
        'torus_order': symm_torr,
        'is_torus': torus,
    }


def bfs_stats(m: int, n: int, k: int, torus: bool = False) -> dict | None:
    if m * n > 12: # the limit because the universe will end faster than bfs will finish
        return None
    key = (m, n, k, torus)
    if key not in bfs_cache:
        bfs_cache[key] = bfs.compare_bfs(m, n, k, torus)
    return bfs_cache[key]


def counting_stats(m: int, n: int, torus: bool = False) -> dict:
    group = symmetry_group(m, n, torus)
    orbits = orbits_table(group)
    n_cells = m * n
    total_raw = 3 ** n_cells
    total_burnside = burnside(group)

    turns = []
    without_sym = []
    with_polya = []
    total_polya_legal = 0

    for t in range(n_cells + 1):
        a = (t + 1) // 2
        b = t // 2
        raw = math.comb(n_cells, a) * math.comb(n_cells - a, b)
        polya_t = orbits.get((a, b), 0)

        turns.append(t)
        without_sym.append(raw)
        with_polya.append(polya_t)
        total_polya_legal += polya_t
    return {
        'total_raw': total_raw,
        'burnside': total_burnside,
        'polya_legal': total_polya_legal,
        'orbits': orbits,
        'turns': turns,
        'without_symmetry': without_sym,
        'polya_by_turn': with_polya,
    }


def orbits_table(group: list[list[int]]) -> dict[tuple[int, int], int]:
    """
    Number of different boards for every pair (a crosses, b noughts).
    Polya: every cycle of length L is replaced with (x^L + y^L + 1),
    then the sum over the group is divided by |G|.
    """
    total = {}
    for cycle_type, times in cycle_index(group).items():
        poly = {(0, 0): 1}
        for length in cycle_type:
            new = {}
            for (a, b), count in poly.items():
                for key in ((a + length, b), (a, b + length), (a, b)):
                    new[key] = new.get(key, 0) + count
            poly = new
        for key, count in poly.items():
            total[key] = total.get(key, 0) + count * times
    return {key: value // len(group) for key, value in total.items()}


def bot_stats(bot_logs: list[dict] | None = None) -> dict:
    """Format bot performance logs per turn for visualization."""
    turns = []
    time_naive = []
    time_diff = []
    nodes_naive = []
    nodes_opt = []

    if bot_logs:
        for entry in bot_logs:
            turns.append(entry.get('turn'))
            time_naive.append(entry.get('time_naive'))
            time_diff.append(entry.get('time_diff'))
            nodes_naive.append(entry.get('nodes_naive'))
            nodes_opt.append(entry.get('nodes_opt'))

    return {
        'turns': turns,
        'time_naive': time_naive,
        'time_diff': time_diff,
        'nodes_naive': nodes_naive,
        'nodes_opt': nodes_opt,
    }


def get_session_analytics(m: int, n: int, k: int, torus: bool = False,
    bot_logs: list[dict] | None = None) -> dict:
    """Aggregate all analytics metrics for a game session."""
    session_id = datetime.now().strftime('%Y-%m-%d_%H-%M-%S')
    return {
        'session_id': session_id,
        'board': {'m': m, 'n': n, 'k': k, 'torus': torus},
        'symmetry': symmetry_stats(m, n, torus),
        'bfs': bfs_stats(m, n, k, torus),
        'counting': counting_stats(m, n, torus),
        'bot': bot_stats(bot_logs),
    }


def save(fig, number: int, name: str, session: str) -> str:
    """
    Saves the figure as plots/plot<number>_<name>_<session>.png
    """
    os.makedirs(FOLDER, exist_ok=True)
    path = os.path.join(FOLDER, f'plot{number}_{name}_{session}.png')
    fig.tight_layout()
    fig.savefig(path, dpi=150, facecolor='white')
    plt.close(fig)
    return path


# ---------- plot 1: dumb bot vs smart bot ----------

def naive_negamax(board:list[list],
            win_score: int,
            current_player:str,
            cell_lines:list[list[tuple]],
            move:tuple=None,
            depth:int = 0) -> int:
    """
    Just full dfs negamax without shortcuts

    :param board: list[list], A 2D list representing game board
    :param win_score, int, A max grade for turn
    :param current_player: str, A sign of player 'x' or '0'
    :param winning_lines: list[list[tuple]], A list of winning lines represented with coordinates
    :param move: tuple[int, int], A move on board represented with tuple,
    at the start of the game is None
    :param depth: int, A counter to make wins with less number of turns priority
    or make losing as long as possible

    :return: int, A grade of ideal played game
    """

    if check_win(board, cell_lines, move):
        return -(win_score - depth)

    legal_moves = [
        (r, c)
        for r in range(len(board))
        for c in range(len(board[0]))
        if board[r][c] == EMPTY
    ]

    if not legal_moves:
        return 0

    best_grade = float('-inf')

    next_player = X if current_player == O else O

    for next_move in legal_moves:
        row, col = next_move

        board[row][col] = current_player

        grade = -naive_negamax(board,
                    win_score,
                    next_player,
                    cell_lines,
                    next_move,
                    depth+1)

        board[row][col] = EMPTY

        best_grade = max(best_grade, grade)

    return best_grade


def get_naive_bot_move(board: list[list[str]], bot_symbol: str, cell_lines: dict,
) -> tuple[int, int] | None:
    """Handler for naive"""

    legal_moves = [
        (r, c)
        for r in range(len(board))
        for c in range(len(board[0]))
        if board[r][c] == EMPTY
    ]
    if not legal_moves:
        return None

    win_score = len(board) * len(board[0]) + 10
    next_player = X if bot_symbol == O else O
    best_grade = float('-inf')
    best_move = legal_moves[0]

    for move in legal_moves:
        r, c = move
        board[r][c] = bot_symbol
        grade = -naive_negamax(board,
                            win_score,
                            next_player,
                            cell_lines,
                            move,
                            1)
        
        board[r][c] = EMPTY

        if grade > best_grade:
            best_grade = grade
            best_move = move

    return best_move

def average_times(m: int, n: int, k: int) -> tuple[float, float]:
    """
    Plays one game (smart bot is X, dumb bot is O) on a normal board
    and returns the average move time of the smart and the dumb bot.
    """
    board = [[EMPTY] * n for _ in range(m)]
    lines = get_winning_lines(m, n, k, False)
    cell_lines = build_lines_by_cell(m, n, lines)
    priority = get_cell_priority(m, n, lines)
    symmetries = symmetry_group(m, n, False)
    cache = {}

    smart, dumb = [], []
    turn = X
    while check_game(board, lines) == 'ongoing':
        start = time.perf_counter()
        if turn == X:
            r, c = get_bot_move(board, X, cache, symmetries,
                                cell_lines, priority, lines, False)
            smart.append(time.perf_counter() - start)
        else:
            if m * n < 12:
                r, c = get_naive_bot_move(board, O, cell_lines)
            else:
                empty = [
                    (row, col)
                    for row in range(m)
                    for col in range(n)
                    if board[row][col] == EMPTY
                ]
                r, c = random.choice(empty)
            dumb.append(time.perf_counter() - start)
        board[r][c] = turn
        turn = O if turn == X else X

    smart_avg = sum(smart) / len(smart) if smart else 0.0
    dumb_avg = sum(dumb) / len(dumb) if dumb else 0.0
    return smart_avg, dumb_avg


def plot_bot_time(stats: dict) -> None:
    """
    Plot 1: average time of one move, dumb bot vs smart bot.
    """
    session = stats['session_id']
    bot_data = stats['bot']
    fig, ax = plt.subplots(figsize=(8, 5))

    if bot_data['turns']:
        turns = bot_data['turns']
        if any(t is not None for t in bot_data['time_naive']):
            naive_safe = [max(t, 1e-6) if t is not None else None for t in bot_data['time_naive']]
            ax.plot(turns, naive_safe, marker='o', label='Naive bot')

        opt_safe = [max(t, 1e-6) for t in bot_data['time_diff']]
        ax.plot(turns, opt_safe, marker='o', label='Smart bot')
        ax.set_yscale('log')
        ax.set_xlabel('Turn')
        ax.set_ylabel('Move time, s (log scale)')
        ax.set_title('Session: Bot move time per turn')
    else:
        boards = [(3, 3, 3), (3, 4, 3), (5, 5, 4)]
        labels, smart_times, dumb_times = [], [], []
        for bm, bn, bk in boards:
            smart, dumb = average_times(bm, bn, bk)
            labels.append(f'{bm}x{bn}, k={bk}')
            smart_times.append(smart)
            dumb_times.append(dumb)

        x = range(len(boards))
        ax.bar([i - 0.2 for i in x], dumb_times, 0.4, label='Naive / baseline bot')
        ax.bar([i + 0.2 for i in x], smart_times, 0.4, label='Smart symmetry bot')
        ax.set_yscale('log')
        ax.set_xticks(list(x))
        ax.set_xticklabels(labels)
        ax.set_ylabel('Average time of one move, s (log scale)')
        ax.set_title('Baseline bot vs smart bot')

    ax.legend()
    return save(fig, 1, 'bot_time', session)


# ---------- plot 2: Polya orbits for all (a, b) ----------

def plot_polya(stats: dict) -> None:
    """
    Plot 2: heatmap of orbits for every (a, b), 3x3 board and 3x3 torus.
    """
    session = stats['session_id']
    m, n = stats['board']['m'], stats['board']['n']
    fallback = False
    if m * n > 16 or m < 3 or n < 3:
        m, n = 3, 3
        fallback = True
    total_cells = m * n

    fig, axes = plt.subplots(1, 2, figsize=(13, 6))
    for ax, torus in zip(axes, (False, True)):
        group = symmetry_group(m, n, torus)
        table = orbits_table(group)

        grid = [[0] * (total_cells + 1) for _ in range(total_cells + 1)]
        for (a, b), value in table.items():
            if a + b <= total_cells:
                grid[b][a] = value

        ax.imshow(grid, origin='lower', cmap='Blues')
        for (a, b), value in table.items():
            if a + b <= total_cells:
                ax.text(a, b, value, ha='center', va='center', fontsize=8)
        ax.set_xlabel('Crosses (a)')
        ax.set_ylabel('Noughts (b)')
        note = ' (scaled)' if fallback else ''
        ax.set_title(('Torus' if torus else 'Normal board') + f' {m}x{n}{note}, |G|={len(group)}')
    return save(fig, 2, 'polya_orbits', session)

# ---------- plot 3: compression of all moves ----------

def positions_per_move(m: int, n: int, k: int, torus:bool, use_symmetry: bool) -> list[int]:
    """
    How many different positions exist after 0, 1, 2... moves (BFS by levels).
    """
    lines = bfs.get_winning_lines(m, n, k, torus)
    symmetries = symmetry_group(m, n, torus)

    level = {'.' * (m * n)}
    counts = []
    while level:
        counts.append(len(level))
        next_level = set()
        for board in level:
            if bfs.define_win(board, lines):
                continue
            for new_board in bfs.whose_move(board):
                if use_symmetry:
                    new_board = bfs.canonical(new_board, symmetries)
                next_level.add(new_board)
        level = next_level
    return counts


def plot_compression(stats: dict) -> None:
    """
    Plot 3: positions after each move with and without symmetry (3x3).
    """
    session = stats['session_id']
    m = stats['board']['m']
    n = stats['board']['n']
    k = stats['board']['k']
    torus = stats['board']['torus']

    if m * n <= 12:
        without = positions_per_move(m, n, k, torus, False)
        with_sym = positions_per_move(m, n, k, torus, True)
        moves = list(range(len(without)))
        subtitle = f'Reachable BFS states ({m}x{n}, k={k})'
    else:
        c_data = stats['counting']
        moves = c_data['turns']
        without = c_data['without_symmetry']
        with_sym = c_data['polya_by_turn']
        subtitle = f'Combinatorial states ({m}x{n})'

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))
    ax1.plot(moves, without, marker='o', label='Without symmetry')
    ax1.plot(moves, with_sym, marker='o', label='With symmetry')
    ax1.set_yscale('log')
    ax1.set_xlabel('Moves made')
    ax1.set_ylabel('Positions (log scale)')
    ax1.set_title(subtitle)
    ax1.legend()

    ax2.bar(moves, [a / b if b else 0 for a, b in zip(without, with_sym)])
    ax2.set_xlabel('Moves made')
    ax2.set_ylabel('Compression (times)')
    ax2.set_title('Without symmetry / with symmetry')
    return save(fig, 3, 'move_compression', session)


# ---------- plot 4: symmetry on torus vs normal board ----------

def plot_torus(stats: dict) -> None:
    """
    Plot 4: normal board vs torus, with and without symmetry.
    """
    session = stats['session_id']
    m, n, k = stats['board']['m'], stats['board']['n'], stats['board']['k']
    if m < 3 or n < 3:
        m, n, k = 3, 3, 3
    names = ['Normal board', 'Torus']

    if m * n <= 12:
        results = [bfs_stats(m, n, k, torus=False), bfs_stats(m, n, k, torus=True)]
        fig, axes = plt.subplots(1, 2, figsize=(12, 5))
        for ax, key, title in (
            (axes[0], 'positions', f'Number of positions ({m}x{n})'),
            (axes[1], 'time', 'BFS time, s'),
        ):
            ax.bar([0 - 0.2, 1 - 0.2], [r['without_symmetry'][key] for r in results],
                   0.4, label='Without symmetry')
            ax.bar([0 + 0.2, 1 + 0.2], [r['with_symmetry'][key] for r in results],
                   0.4, label='With symmetry')
            ax.set_xticks([0, 1])
            ax.set_xticklabels(names)
            ax.set_yscale('log')
            ax.set_title(title)
            ax.legend()
    else:
        raw_total = 3 ** (m * n)
        b_board = burnside(symmetry_group(m, n, False))
        b_torus = burnside(symmetry_group(m, n, True))
        fig, ax = plt.subplots(figsize=(8, 5))
        ax.bar([0 - 0.2, 1 - 0.2], [raw_total, raw_total], 0.4, label='Without symmetry')
        ax.bar([0 + 0.2, 1 + 0.2], [b_board, b_torus], 0.4, label='Burnside orbits')
        ax.set_xticks([0, 1])
        ax.set_xticklabels(names)
        ax.set_yscale('log')
        ax.set_ylabel('States (log scale)')
        ax.set_title(f'Board vs Torus states ({m}x{n})')
        ax.legend()

    return save(fig, 4, 'torus_symmetry', session)


# ---------- run ----------

def generate_all_plots(m: int = 3, n: int = 3, k: int = 3, torus: bool = False,
    bot_logs: list[dict] | None = None ) -> dict[str, str]:
    """
    Makes all four plots of one session.
    """
    stats = get_session_analytics(m, n, k, torus=torus, bot_logs=bot_logs)
    return {
        'bot_time': plot_bot_time(stats),
        'polya': plot_polya(stats),
        'compression': plot_compression(stats),
        'torus': plot_torus(stats),
    }


def cli_analytics() -> None:
    """
    Called from main.py: asks if plots are needed.
    """
    if input('Generate analytics plots? (y/n): ').strip().lower() in ('y', 'yes', 'так'):
        paths = generate_all_plots()
        for path in paths.values():
            print('Saved:', path)


if __name__ == '__main__':
    generate_all_plots()
