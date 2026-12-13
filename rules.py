"""
game
"""

from config import (
    EMPTY,
    X,
    O,
    DIRECTIONS
)

def has_line(board: list[list[str]], lines: list[list[tuple[int, int]]], symbol: str) -> bool:
    '''
    Checks, if player have filled line with signs.

    Args:
        board: list of lists of symbols.
        lines: list of winning lines, every line is list of tuples (r, c).
        symbol: symbol of player: X or O.

    Returns:
        True, if at least one line is filled, otherwise False.
    '''
    for line in lines:
        if all(board[r][c] == symbol for r, c in line):
            return True
    return False


def check_game(board: list[list[str]], lines: list[list[tuple[int, int]]]) -> str:
    '''
    Checks the game state.

    Args:
        board: list of lists of symbols.
        lines: list of winning lines, every line is list of tuples (r, c).

    Returns:
        'invalid' - postion is unreal in a game,
        'x_wins'  - wins X,
        'o_wins'  - wins O,
        'draw'    - draw (board is full, no one wins),
        'ongoing' - game is going.
    '''
    x_count = 0
    o_count = 0
    empty_count = 0

    for row in board:
        x_count += row.count(X)
        o_count += row.count(O)
        empty_count += row.count(EMPTY)

    if not (x_count == o_count or x_count == o_count + 1):
        return 'invalid'

    x_won = has_line(board, lines, X)
    o_won = has_line(board, lines, O)

    if x_won and o_won:
        return 'invalid'

    if x_won and x_count == o_count:
        return 'invalid'

    if x_won:
        return 'x_wins'

    if o_won and x_count == o_count + 1:
        return 'invalid'

    if o_won:
        return 'o_wins'

    if empty_count == 0:
        return 'draw'
    return 'ongoing'


def winning_lines_basic(m:int, n:int, k:int) -> list[list[tuple[int, int]]]:
    '''
    Generation winning lines for default board m x n.

    Cell is setted with tuple (r, c): r - number of row(0, m-1),
    c - number of column (0, n-1). Rows goes from top to down,
    columns - from left to right. Cell is board[r][c].

    Direction - tuple (dr, dc):
        dr - how much row is changed in one step,
        dc - how much column is change in one step.

    Using DIRECTIONS:
        (0, 1)  - right:                 horizontal line
        (1, 0)  - down:                  vertical line
        (1, 1)  - diagonal right-down: main diagonal
        (1, -1) - diagonal left-down:  sub diagonal

    Scheme (X - start, digits - order of steps):

        right      down        right-down     left-down
        X 1 2       X           X               . . X
                    1             1             . 1 .
                    2               2           2 . .

    Opposite directions are not needed:
    they give same 

    Args:
        m: number of rows.
        n: number of columns.
        k: length of winning line.

    Returns:
        List of lines. Each line - list of k tuples (r, c).
        Example for 3x3, k=3: [(0, 0), (1, 1), (2, 2)].
    '''

    lines = []
    for r in range(m): #рядок з якого починаємо
        for c in range(n): #стовпець з якого починаємо
            for dr, dc in DIRECTIONS: #напрямок: зміна рядка і стовпця за 1 крок
                line = []
                valid = True
                for t in range(k): #номер кроку
                    rr = r + dr * t #рядок у якому ми опинились після кроку t
                    cc = c + dc * t #стовпець у якому ми опинились після кроку t
                    if rr < 0 or rr >= m or cc < 0 or cc >= n: #клітинка поза дошкою
                        valid = False
                        break
                    line.append((rr, cc))
                if valid and line not in lines:
                    lines.append(line)
    return lines


def winning_lines_torus(m:int, n:int, k:int) -> list[list[tuple[int, int]]]:
    '''
    Generates all winning lines for torus board m x n.

    Cell is setted with tuple (r, c): r - row (0, m-1),
    c - column (0, n-1). Directions (dr, dc) are the same.

    Coordinates on step t are counted with remainder of division:
        rr = (r + dr * t) % m
        cc = (c + dc * t) % n
    Remainder "returns" cell, which ended up out of bound,
    on other side of the board.
    Example for 3x3: column 3 becomes column 3 % 3 = 0.

    Same lines can start from diffrent cells.
    Example on 3x3 lines [(0,0),(0,1),(0,2)] і [(0,1),(0,2),(0,0)]
    are made with same cells. So cells in each line are sorted
    with method sorted, іn order to avoid duplicates.

    Args:
        m: number of rows.
        n: number of columns.
        k: length of winning line.

    Returns:
        List of lines without duplicates. Each line is sorted list
        with k tuples (r, c).
        Example for 3x3, k=3: [(0, 1), (1, 2), (2, 0)] - diagonal,
        which crosses bounds.
    '''
    lines = []
    for r in range(m): #рядок з якого починаємо
        for c in range(n): #стовпець з якого починаємо
            for dr, dc in DIRECTIONS: #напрямок: зміна рядка і стовпця за 1 крок
                line = []
                for t in range(k):
                    rr = (r + dr * t) % m # % повертає клітинку, яка вийшла за межі дошки на протилежний бік
                    cc = (c + dc * t) % n
                    line.append((rr, cc))
                line = sorted(line)
                if line not in lines:
                    lines.append(line)
    return lines


def get_winning_lines(m:int, n:int, k:int, torus:bool) -> list[tuple]:
    """
    Handles calling winning lines function universally for torus and default board

    :param m: int, A height of a board
    :param n: int, A width of a board
    :param k: int, A number of signs to win
    :param torus: bool, If false default else for torus

    :return: list[tuple], A result of called winning_lines
    """

    if torus:
        return winning_lines_torus(m, n, k)

    return winning_lines_basic(m, n, k)


def build_lines_by_cell(m:int,
                        n: int,
                        winning_lines: list[list[tuple[int, int]]]
                    )-> dict[tuple[int, int], list[list[tuple[int, int]]]]:
    """
    Builds dict for each cell with winning lines

    :param m: int, A number of rows
    :param n: int, A number of columns
    :param winning_lines: list[list[tuple[int, int]]], A list of list with winning lines

    :return dict[tuple[int, int], list[list[tuple[int, int]]]]:
    A dict for each cell and their winning lines

    """
    cell_lines = {(row, column): [] for row in range(m) for column in range(n)}
    for line in winning_lines:
        for cell in line:
            cell_lines[cell].append(line)

    return cell_lines


def get_cell_priority(m: int, n: int,
                      winning_lines: list[list[tuple[int, int]]]) -> list[list[tuple[int, float]]]:
    """
    Calculates priority scores for each cell based on winning lines built onto it
    and center proximity

    :param m: int, The number of rows on the board
    :param n: int, The number of columns on the board
    :param winning_lines: list[list[tuple[int, int]]], A list of winning lines

    :return: list[list[tuple[int, float]]], A 2D list where each cell is priority tuple

    >>> lines = [[(0, 0), (1,1), (2, 2)], [(0, 2), (1, 1), (2,0)]]
    >>> get_cell_priority(3, 3, lines)[1][1]
    (2, -0.0)
    """
    win_in_line = [[0] * n for _ in range(m)]
    for line in winning_lines:
        for row, col in line:
            win_in_line[row][col] += 1

    rows_center = (m-1) / 2
    cols_center = (n-1) / 2

    priorities = []
    for row in range(m):
        row_priority = []
        for col in range(n):
            distance = ((rows_center- row)**2 + (cols_center - col)**2) ** 0.5
            row_priority.append((win_in_line[row][col], -distance))

        priorities.append(row_priority)

    return priorities
