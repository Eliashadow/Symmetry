'''
Interface
'''

import os
import argparse

from config import (
    X,
    O,
    EMPTY
)

def clear_screen() -> None:
    """
    Identifies system and clears the screen using right command for each system accordingly

    :return: None, Clears console 
    """

    os.system('cls' if os.name == 'nt' else 'clear')


def input_validation(m:int|str,
                     n:int|str,
                     k:int|str,
                     player:str,
                     board_type:str,
                     )-> tuple[bool, str | tuple[int, int, str, str]]:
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

    if player in (X, O):
        pass
    elif player == 'o':
        player = O
    elif player == 'х':
        player = X
    elif player == 'о':
        player = O
    else:
        return False, f'choose only between {X} or {O}'

    player = str(player).strip().lower()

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

    return True, (m, n, k, player, board_type)


def get_input() -> tuple[bool, tuple[int, int, int, str, str] | str]:
    """
    Gets input from user via argparser
    Checked by input validation and returns cleaned values
    If values are not correct raises error

    :return: tuple[bool, tuple[int, int, int, str, bool] | str], A tuple with
    result of validation and cleaned values or error
    """
    parser = argparse.ArgumentParser()

    parser.add_argument('-m', '--rows', type=int, default=3,
                         help='Number of rows by default 3')
    parser.add_argument('-n', '--columns', type=int, default=3,
                         help='Number of columns by default 3')
    parser.add_argument('-k', '--line', type=int, default=3,
                         help='Number of cell to win by default 3')
    parser.add_argument('-p', '--player', type=str, default=X,
                         help=f"Player's sign({X} , {O}) by default {X}")
    parser.add_argument('-b', '--board', type=str, default='default',
                         help='Mode of the game(default, torus) by default default')

    args = parser.parse_args()

    m, n, k = args.rows, args.columns, args.line
    player, board_type = args.player.lower(), args.board.lower()

    success, result = input_validation(m, n, k, player, board_type)

    if not success:
        return (False, result)

    return (True, (m, n, k, board_type, player))


def get_move(board:list[list]) -> tuple[bool, tuple[int, int]]:
    """
    Gets player's move

    :param board: list[list], A 2D list representing game board

    :return: tuple[int, int], A tuple with coordinates of move or error message
    """
    try:
        row = int(input('Enter row: '))
        column = int(input('Enter column: '))
    except ValueError:
        return (False, (0, 0))

    m, n = len(board), len(board[0])

    if not (0 <= row < m and 0 <= column < n):
        return (False, (0, 0))

    if board[row][column] == EMPTY:
        return (True, (row, column))

    return (False, (0, 0))


def create_board(m:int, n:int) -> list[list]:
    """
    Creates empty board mxn

    :param m: A number of rows
    :param n: A number of columns

    :return: list[list], Creates empty board mxn
    """

    board = [[EMPTY for _ in range(n)] for _ in range(m)]
    return board


def settings() -> tuple[bool, str | tuple[int, int, int, bool, list, str]]:
    """
    Handles settings of the game

    :return: tuple[bool, tuple[int, int, int, bool, str]], A tuple with validation result
    and all crucial values for main loop
    """
    success, result = get_input()
    if not success:
        return (False, result)

    m, n, k, player_symbol, board_type = result
    torus = board_type == 'torus'
    board = create_board(m, n)

    return (True, (m, n, k, torus, board, player_symbol))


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


def print_board(board:list[list]) -> None:
    """
    prints board
    CHANGE
    """
    for line in board:
        print(line)
