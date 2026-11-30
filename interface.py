'''
Interface
'''

DIRECTIONS = [(0, 1), (1, 0), (1, 1), (1, -1)]
X = 'x'
O = '0'
EMPTY = ''

def input_validation(m:int|str,
                     n:int|str,
                     k:int|str,
                     board_type:str,
                     )-> tuple[bool, str | tuple[int, int, int, str]]:
    '''
    Checks input from user. Returns error or cleaned values

    :param m: int|str, A height of a board
    :param n: int|str, A width of a board
    :param k: int|str, A number of signs to win
    :param board_type: str, A board type or default or torus

    :return: tuple[bool, str | tuple[int, int, int, str]], A tuple with result of validation
    and cleaned values or error
    '''

    m = str(m).strip()
    n = str(n).strip()
    k = str(k).strip()
    board_type = str(board_type).strip().lower()

    if not (m.isdecimal() and n.isdecimal() and k.isdecimal()):
        return False, 'm, n, k must be positive integers'
    m, n, k = int(m), int(n), int(k)

    if m < 1 or n < 1 or k < 1: #не беремо від'ємні значення
        return False, 'm, n, k must be positive'

    if board_type in ('board', 'звичайна', 'default'):
        board_type = 'board'
    elif board_type in ('torus', 'тор'):
        board_type = 'torus'
    else:
        return False, 'choose type of board: board (default) or torus'

    if board_type == 'torus' and (m < 3 or n < 3):
        return False, 'for torus each side must be at least 3.'
    if board_type == 'torus' and k > min(m, n):
        return False, 'for torus k must be lesser than smallest side of the board'

    return True, (m, n, k, board_type)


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
