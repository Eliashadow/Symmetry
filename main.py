'''
Main module
'''

from bot import (
    get_winning_lines,
    initializator_negamax,
)
from interface import (
    input_validation,
    check_game,
)

DIRECTIONS = [(0, 1), (1, 0), (1, 1), (1, -1)]
X = 'x'
O = '0'
EMPTY = ''

def main() -> None:
    """
    Demonstrative script
    """
    ok, config = input_validation(3, 3, 3, 'torus')
    if not ok:
        print(f'Configuration error {config}')
        return

    m, n, k, board_type = config
    torus = board_type == 'torus'
    lines = get_winning_lines(m, n, k, torus)

    board = [
        ['x', '0', ''],
        ['', 'x', ''],
        ['', '', ''],
    ]

    state = check_game(board, lines)
    if  state == 'ongoing':
        score = initializator_negamax(board, k, current_player=O, torus=torus)
        print(f"Position score for '0': {score}")
    else:
        print(f'Game state {state}')

if __name__ == '__main__':
    main()
