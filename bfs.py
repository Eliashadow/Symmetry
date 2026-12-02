"""
BFS state space exploration module for generalized Tic-Tac-Toe.
"""

from collections import deque
import time


def transpose(board: list[list]) -> list[list] | None:
    """
    Transposes a 2D board matrix.

    :param board: 2D list representing the game board.
    :return: Transposed 2D list, or None if board is empty.

    >>> transpose([['x', '0'], ['', 'x']])
    [['x', ''], ['0', 'x']]
    """
    if not board or not board[0]:
        return None

    m, n = len(board), len(board[0])
    return [[board[row][col] for row in range(m)] for col in range(n)]


def flip(board: list[list], h_axis: bool = False, v_axis: bool = False) -> list[list] | None:
    """
    Reflects a 2D board matrix along horizontal and/or vertical axes.

    :param board: 2D list representing the game board.
    :param h_axis: Flip vertically (top-to-bottom).
    :param v_axis: Flip horizontally (left-to-right).
    :return: Reflected 2D list, or None if board is empty.

    >>> flip([['x', '0'], ['', 'x']], h_axis=True)
    [['', 'x'], ['x', '0']]
    """
    if not board or not board[0]:
        return None

    transformed_board = board[::]
    m, n = len(board), len(board[0])

    if v_axis and h_axis:
        transformed_board = [[board[row][j - 1] for j in range(n, 0, -1)] for row in range(m)]
        transformed_board = [transformed_board[i - 1] for i in range(m, 0, -1)]
    elif h_axis:
        transformed_board = [board[i - 1] for i in range(m, 0, -1)]
    elif v_axis:
        transformed_board = [[board[row][j - 1] for j in range(n, 0, -1)] for row in range(m)]

    return transformed_board


def create_numbered_board(board: list[list]) -> list[list[int]]:
    """
    Creates an m x n matrix filled with sequential cell indices from 0 to m*n - 1.

    :param board: 2D list defining board dimensions.
    :return: 2D list of integer indices.

    >>> create_numbered_board([['', ''], ['', '']])
    [[0, 1], [2, 3]]
    """
    m, n = len(board), len(board[0])
    numbered_board = []

    counter = 0
    for _ in range(m):
        row = []
        for _ in range(n):
            row.append(counter)
            counter += 1
        numbered_board.append(row)

    return numbered_board


def permutation(board: list[list]) -> list[tuple[list, str]] | None:
    """
    Generates unique rotation and reflection symmetries preserving board dimensions.

    :param board: 2D list representing the game board.
    :return: List of tuples (transformed_board, symmetry_name), or None if empty.

    >>> len(permutation([[0, 1], [2, 3]]))
    8
    """
    if not board or not board[0]:
        return None

    permutations = [
        (board, '0'),
        (flip(transpose(board), v_axis=True), '90'),
        (flip(board, True, True), '180'),
        (transpose(flip(board, v_axis=True)), '270'),
        (flip(board, h_axis=True), 'v'),
        (flip(board, v_axis=True), 'h'),
        (transpose(board), 'd1'),
        (transpose(flip(board, True, True)), 'd2'),
    ]

    correct_permutations = []
    m, n = len(board), len(board[0])

    for perm, name in permutations:
        if len(perm) == m and len(perm[0]) == n:
            if all(perm != item[0] for item in correct_permutations):
                correct_permutations.append((perm, name))

    return correct_permutations


def get_symmetries(m: int, n: int, torus: bool = False) -> list[list[int]]:
    """
    Generates all unique index permutations for an m x n board (standard or torus).

    :param m: Number of rows.
    :param n: Number of columns.
    :param torus: Enable cyclic torus shifts if True.
    :return: List of flat index permutations of length m * n.

    >>> len(get_symmetries(3, 3, torus=False))
    8
    >>> len(get_symmetries(3, 3, torus=True))
    72
    """
    board = [[''] * n for _ in range(m)]
    num_board = create_numbered_board(board)
    perm_board = permutation(num_board)
    if not perm_board:
        return []

    symmetries = []
    if not torus:
        for matrix, _ in perm_board:
            flat = [num for row in matrix for num in row]
            symmetries.append(flat)
    else:
        for matrix, _ in perm_board:
            for dr in range(m):
                for dc in range(n):
                    flat = []
                    for r in range(m):
                        for c in range(n):
                            flat.append(matrix[(r + dr) % m][(c + dc) % n])
                    if flat not in symmetries:
                        symmetries.append(flat)

    return symmetries


def canonical(board: str, symmetries: list[list[int]]) -> str:
    """
    Returns the lexicographically minimal board string among all symmetries.

    :param board: Flat string representation of the board.
    :param symmetries: List of index permutations.
    :return: Canonical board string.

    >>> canonical('...x', get_symmetries(2, 2))
    '...x'
    """
    opt = []
    for item in symmetries:
        opt.append(''.join(board[i] for i in item))
    return min(opt)

def whose_move(board: str) -> list[str]:
    """
    Determines the active player ('x' or '0') and generates all valid next board states.

    :param board: Flat string representation of the board.
    :return: List of board strings after one legal move.

    >>> whose_move('x.0.')
    ['xx0.', 'x.0x']
    """
    res = []
    if (board.count('x') + board.count('0')) % 2 == 0:
        char = 'x'
    else:
        char = '0'

    for i, cell in enumerate(board):
        if cell == '.':
            new_board = board[:i] + char + board[i + 1:]
            res.append(new_board)
    return res


def get_winning_lines(m: int, n: int, k: int, torus: bool = False) -> list[tuple[int, ...]]:
    """
    Generates all winning lines of length k as tuples of flat string indices.

    :param m: Number of rows.
    :param n: Number of columns.
    :param k: Winning line length.
    :param torus: Wrap coordinates around board edges if True.
    :return: List of unique winning index tuples.

    >>> len(get_winning_lines(3, 3, 3, torus=False))
    8
    """
    directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
    lines = []

    for r in range(m):
        for c in range(n):
            for dr, dc in directions:
                line = []
                valid = True
                for step in range(k):
                    rr = r + dr * step
                    cc = c + dc * step
                    if torus:
                        rr = rr % m
                        cc = cc % n
                    elif rr < 0 or rr >= m or cc < 0 or cc >= n:
                        valid = False
                        break

                    line.append(rr * n + cc)

                if valid:
                    line_tuple = tuple(sorted(line))
                    if line_tuple not in lines:
                        lines.append(line_tuple)

    return lines


def define_win(board: str, winning_lines: list[tuple[int, ...]]) -> bool:
    """
    Checks whether either player has completed a winning line on the board.

    :param board: Flat string representation of the board.
    :param winning_lines: Precomputed list of winning index tuples.
    :return: True if a winning line is present, False otherwise.

    >>> define_win('xxx.0.0..', [(0, 1, 2)])
    True
    >>> define_win('x.x.0.0..', [(0, 1, 2)])
    False
    """
    for line in winning_lines:
        first = board[line[0]]
        if first == '.':
            continue

        is_win = True
        for idx in line:
            if board[idx] != first:
                is_win = False
                break

        if is_win:
            return True

    return False


def bfs(
    m: int,
    n: int,
    k: int,
    torus: bool = False,
    use_symmetry: bool = True,
    symmetries: list[list[int]] | None = None,
) -> int:
    """
    Counts all reachable game states via BFS for an m x n board with win length k.

    :param m: Number of rows.
    :param n: Number of columns.
    :param k: Winning line length.
    :param torus: Use torus topology if True.
    :param use_symmetry: Prune symmetric states via canonicalization if True.
    :param symmetries: Optional precomputed symmetry permutations.
    :return: Total number of unique reachable states.

    >>> bfs(3, 3, 3, torus=False, use_symmetry=False)
    5478
    >>> bfs(3, 3, 3, torus=False, use_symmetry=True)
    765
    """
    start = '.' * (m * n)
    winning_lines = get_winning_lines(m, n, k, torus)

    if use_symmetry and symmetries is None:
        symmetries = get_symmetries(m, n, torus)

    queue = deque([start])
    visited = {start}

    while queue:
        current = queue.popleft()
        if define_win(current, winning_lines):
            continue

        for next_board in whose_move(current):
            if use_symmetry:
                state = canonical(next_board, symmetries)
            else:
                state = next_board

            if state not in visited:
                visited.add(state)
                queue.append(state)

    return len(visited)


def compare_bfs(m: int, n: int, k: int, torus: bool = False) -> dict:
    """
    Benchmarks state counts and execution time of BFS with and without symmetries.

    :param m: Number of rows.
    :param n: Number of columns.
    :param k: Winning line length.
    :param torus: Use torus topology if True.
    :return: Dictionary with position counts and elapsed times for both modes.
    """
    t0 = time.perf_counter()
    count_no_sym = bfs(m, n, k, torus=torus, use_symmetry=False)
    time_no_sym = time.perf_counter() - t0

    t1 = time.perf_counter()
    count_sym = bfs(m, n, k, torus=torus, use_symmetry=True)
    time_sym = time.perf_counter() - t1

    return {
        'without_symmetry': {'positions': count_no_sym, 'time': time_no_sym},
        'with_symmetry': {'positions': count_sym, 'time': time_sym},
    }


def convert(board: str, m: int, n: int) -> list[list[str]]:
    """
    Converts a flat board string into a 2D list compatible with bot.py.

    :param board: Flat string representation of the board.
    :param m: Number of rows.
    :param n: Number of columns.
    :return: 2D list with '', 'x', and '0'.

    >>> convert('..x.0...0', 3, 3)
    [['', '', 'x'], ['', '0', ''], ['', '', '0']]
    """
    res = []
    for r in range(m):
        row = []
        for c in range(n):
            cell = board[r * n + c]
            if cell == '.':
                row.append('')
            else:
                row.append(cell)
        res.append(row)
    return res


if __name__ == '__main__':
    import doctest
    print(doctest.testmod(verbose=True))
