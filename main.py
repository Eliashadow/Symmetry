'''
Main module
'''
import sys

from config import (
    X,
    O,
)

from bot import (
    get_bot_move,
)

from symmetry_group import symmetry_group

from interface import (
    clear_screen,
    settings,
    get_move,
    print_board
)

from rules import (
    check_game,
    build_lines_by_cell,
    get_cell_priority,
    get_winning_lines
)

import analytics

def main() -> None:
    """
    Main loop
    """
    success, result = settings()
    if not success:
        print(result)
        return

    m, n, k, torus, board, player_symbol, is_gui = result

    if is_gui:
        sys.argv = [sys.argv[0]]
        import guigui
        guigui.run_gui(m, n, k, player_symbol, torus)
        return

    winning_lines = get_winning_lines(m, n, k, torus)
    cell_lines = build_lines_by_cell(m, n, winning_lines)
    cell_priority = get_cell_priority(m, n, winning_lines)
    valid_symmetries = symmetry_group(m, n, torus)

    bot_symbol = O if player_symbol == X else X
    turn = X
    cache_table = {}
    analytics.cli_analytics()

    while check_game(board, winning_lines) == 'ongoing':
        clear_screen()
        print_board(board)

        if turn == player_symbol:
            result = False
            while not result:
                result, coor = get_move(board)

            r, c = coor
            board[r][c] = player_symbol
        else:
            r_bot, c_bot = get_bot_move(board,
                                        bot_symbol,
                                        cache_table,
                                        valid_symmetries,
                                        cell_lines,
                                        cell_priority,
                                        winning_lines,
                                        torus)

            board[r_bot][c_bot] = bot_symbol

        turn = O if turn == X else X

    clear_screen()
    print_board(board)
    print(check_game(board, winning_lines))

if __name__ == '__main__':
    main()
