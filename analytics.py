"""
Analytical module graphs and other
"""

from bfs import compare_bfs
from counting import polya_legal_sum, burnside
from symmetry_group import symmetry_group
import math
from counting import burnside, polya, polya_legal_sum
from datetime import datetime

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

bfs_cache = {} # saves for a few games
def bfs_stats(m: int, n: int, k: int, torus: bool = False) -> dict | None:
    if m * n > 12: # the limit for less variations
        return None
    key = (m, n, k, torus)
    if key not in bfs_cache:
        bfs_cache[key] = compare_bfs(m, n, k, torus)
    return bfs_cache[key]

def counting_stats(m: int, n: int, torus: bool = False) -> dict:
    group = symmetry_group(m, n, torus)
    n_cells = m * n
    total_raw = 3 ** n_cells
    total_burnside = burnside(group)
    total_polya = polya_legal_sum(group)

    turns = []
    without_sym = []
    with_polya = []

    for t in range(n_cells + 1):
        a = (t + 1) // 2
        b = t // 2
        raw = math.comb(n_cells, a) * math.comb(n_cells - a, b)

        turns.append(t)
        without_sym.append(raw)
        with_polya.append(polya(group, a, b))
    return {
        'total_raw': total_raw,
        'burnside': total_burnside,
        'polya_legal': total_polya,
        'turns': turns,
        'without_symmetry': without_sym,
        'polya_by_turn': with_polya,
    }


def bot_stats(bot_logs: list[dict] | None = None) -> dict:
    """Format bot performance logs per turn for visualization."""
    turns = []
    time_naive = []
    time_opt = []
    nodes_naive = []
    nodes_opt = []

    if bot_logs:
        for entry in bot_logs:
            turns.append(entry.get('turn'))
            time_naive.append(entry.get('time_naive'))
            time_opt.append(entry.get('time_opt'))
            nodes_naive.append(entry.get('nodes_naive'))
            nodes_opt.append(entry.get('nodes_opt'))

    return {
        'turns': turns,
        'time_naive': time_naive,
        'time_opt': time_opt,
        'nodes_naive': nodes_naive,
        'nodes_opt': nodes_opt,
    }


def get_session_analytics(
    m: int,
    n: int,
    k: int,
    torus: bool = False,
    bot_logs: list[dict] | None = None,
) -> dict:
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
