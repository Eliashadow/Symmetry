"""
game
"""

from config import (
    EMPTY,
    X,
    O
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
