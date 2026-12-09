"""
Unit and stress tests for all project modules.
"""
from copy import deepcopy
from contextlib import redirect_stdout
import io
import itertools
import os
import random
import sys
from unittest.mock import patch

import bfs
import bot
from config import DIRECTIONS, EMPTY, O, X
import counting
import interface
import main
import rules
from permutations import (
    identity,
    compose,
    inverse,
    power,
    is_permutation,
    apply_to_board,
    to_flat,
    to_table
)

from symmetry_group import (
    rotation,
    flip_left_right,
    flip_up_down,
    shift_right,
    shift_down,
    generators_board,
    generators_torus,
    symmetry_group
)

from canonical import (
    canonical_form,
    are_same
)


def test_config():
    """
    Test constants in config.py
    """
    assert DIRECTIONS == [(0, 1), (1, 0), (1, 1), (1, -1)]
    assert X == 'x'
    assert O == '0'
    assert EMPTY == ''
    assert len({X, O, EMPTY}) == 3


def test_validation():
    """
    Test input_validation in interface.py
    """
    assert interface.input_validation(' 3 ', '4', 3, 'х', ' Torus ') == (True, (3, 4, 3, X, 'torus'))
    assert interface.input_validation(5, 5, 4, O, 'звичайна') == (True, (5, 5, 4, O, 'board'))
    assert interface.input_validation(3, 3, 3, 'о', 'тор') == (True, (3, 3, 3, O, 'torus'))
    assert interface.input_validation(3, 3, 3, 'o', 'default') == (True, (3, 3, 3, O, 'board'))

    bad = [
        (2, 3, 2, 'x', 'torus'),
        (3, 3, 4, 'x', 'torus'),
        (3, 5, 4, 'x', 'torus'),
        (0, 3, 3, 'x', 'board'),
        (-1, 3, 3, 'x', 'board'),
        ('abc', 3, 3, 'x', 'board'),
        (3.5, 3, 3, 'x', 'board'),
        (True, 3, 3, 'x', 'board'),
        ('', 3, 3, 'x', 'board'),
        (3, 3, 3, 'x', 'chess'),
        (3, 3, 3, 'x', None),
        (3, 3, 3, 'fdfdf', 'board'),
    ]
    for args in bad:
        assert interface.input_validation(*args)[0] is False, args


def test_interface_io():
    """
    Test board creation, CLI parsing, move input, and screen helpers in interface.py
    """
    board = interface.create_board(2, 3)
    assert board == [[EMPTY, EMPTY, EMPTY], [EMPTY, EMPTY, EMPTY]]
    board[0][0] = X
    assert board[1][0] == EMPTY

    with patch.object(sys, 'argv', ['main.py', '-m', '4', '-n', '5', '-k', '3', '-p', '0', '-b', 'torus']):
        assert interface.get_input() == (True, (4, 5, 3, O, 'torus'))
        ok, res = interface.settings()
        assert ok is True
        m, n, k, torus, new_board, player = res
        assert (m, n, k, torus, player) == (4, 5, 3, True, O)
        assert len(new_board) == 4 and len(new_board[0]) == 5

    with patch.object(sys, 'argv', ['main.py', '-m', '2', '-b', 'torus']):
        assert interface.get_input()[0] is False
        assert interface.settings()[0] is False

    test_board = [[X, EMPTY], [EMPTY, EMPTY]]
    with patch('builtins.input', side_effect=['1', '0']):
        assert interface.get_move(test_board) == (True, (1, 0))
    with patch('builtins.input', side_effect=['0', '0']):
        assert interface.get_move(test_board) == (False, (0, 0))
    with patch('builtins.input', side_effect=['2', '0']):
        assert interface.get_move(test_board) == (False, (0, 0))
    with patch('builtins.input', side_effect=['-1', '0']):
        assert interface.get_move(test_board) == (False, (0, 0))
    with patch('builtins.input', side_effect=['abc', '0']):
        assert interface.get_move(test_board) == (False, (0, 0))

    with patch('os.system') as mock_sys:
        interface.clear_screen()
        expected_cmd = 'cls' if os.name == 'nt' else 'clear'
        mock_sys.assert_called_once_with(expected_cmd)

    buf = io.StringIO()
    with redirect_stdout(buf):
        interface.print_board([[X, O], [EMPTY, X]])
    assert buf.getvalue().splitlines() == [str([X, O]), str([EMPTY, X])]


def test_lines():
    """
    Test winning line generators in bot.py
    """
    for m, n, k in itertools.product(range(2, 7), range(2, 7), range(2, 7)):
        if k <= max(m, n):
            h, w = max(0, m - k + 1), max(0, n - k + 1)
            lines = rules.winning_lines_basic(m, n, k)
            assert len(lines) == m * w + n * h + 2 * h * w, (m, n, k)
            assert rules.get_winning_lines(m, n, k, False) == lines

    for (m, n, k), count in {(3, 3, 3): 12, (4, 4, 3): 64, (4, 4, 4): 16, (3, 4, 3): 40}.items():
        lines = rules.winning_lines_torus(m, n, k)
        assert len(lines) == count, (m, n, k)
        assert len({frozenset(line) for line in lines}) == count
        assert all(len(set(line)) == k for line in lines)
        assert rules.get_winning_lines(m, n, k, True) == lines

    assert [(0, 1), (1, 2), (2, 0)] in rules.winning_lines_torus(3, 3, 3)


def test_check_game_3x3():
    """
    Test has_line and check_game in rules.py across all 3^9 boards
    """
    lines = rules.winning_lines_basic(3, 3, 3)
    assert rules.has_line([[X, X, X], [EMPTY, O, EMPTY], [O, EMPTY, EMPTY]], lines, X) is True
    assert rules.has_line([[X, X, EMPTY], [EMPTY, O, EMPTY], [O, EMPTY, EMPTY]], lines, X) is False

    counts = {}
    for cells in itertools.product([X, O, EMPTY], repeat=9):
        board = [list(cells[i:i + 3]) for i in (0, 3, 6)]
        state = rules.check_game(board, lines)
        counts[state] = counts.get(state, 0) + 1
    assert counts == {
        'invalid': 14205,
        'ongoing': 4520,
        'x_wins': 626,
        'o_wins': 316,
        'draw': 16,
    }, counts

    board = [[O, X, EMPTY], [EMPTY, O, X], [X, EMPTY, EMPTY]]
    assert rules.check_game(board, rules.winning_lines_torus(3, 3, 3)) == 'x_wins'
    assert rules.check_game(board, lines) == 'ongoing'

    both_win = [[X, X, X], [O, O, O], [EMPTY, EMPTY, EMPTY]]
    assert rules.check_game(both_win, lines) == 'invalid'


def test_random_games():
    """
    Stress test check_game on random legal playouts
    """
    for (m, n, k), torus in itertools.product([(3, 3, 3), (4, 4, 3), (5, 5, 4)], [False, True]):
        lines = (rules.winning_lines_torus if torus else rules.winning_lines_basic)(m, n, k)
        for _ in range(200):
            board = [[EMPTY] * n for _ in range(m)]
            cells = [(r, c) for r in range(m) for c in range(n)]
            random.shuffle(cells)
            for i, (r, c) in enumerate(cells):
                board[r][c] = X if i % 2 == 0 else O
                state = rules.check_game(board, lines)
                assert state != 'invalid', board
                if state != 'ongoing':
                    break
            assert state in ('x_wins', 'o_wins', 'draw'), board


def test_bot_transformations():
    """
    Test board symmetries, orbits, priorities, canonicalization, and win checks in bot.py
    """
    empty_3x3 = interface.create_board(3, 3)
    syms_3x3 = symmetry_group(3, 3, False)
    assert len(syms_3x3) == 8
    stab_empty = bot.is_invariant(empty_3x3, syms_3x3)
    assert len(stab_empty) == 8
    assert bot.get_move_orbits(empty_3x3, stab_empty) == [(0, 0), (0, 1), (1, 1)]

    b_tl = [[X, EMPTY, EMPTY], [EMPTY, EMPTY, EMPTY], [EMPTY, EMPTY, EMPTY]]
    b_br = [[EMPTY, EMPTY, EMPTY], [EMPTY, EMPTY, EMPTY], [EMPTY, EMPTY, X]]
    assert bot.cannonizer(b_tl, syms_3x3, O) == bot.cannonizer(b_br, syms_3x3, O)

    lines_3x3 = rules.winning_lines_basic(3, 3, 3)
    priorities = rules.get_cell_priority(3, 3, lines_3x3)
    assert priorities[1][1] == (4, -0.0)
    assert priorities[1][1] > priorities[0][0] > priorities[0][1]

    cell_lines = rules.build_lines_by_cell(3, 3, lines_3x3)
    assert bot.check_win(b_tl, cell_lines, None) is False
    assert bot.check_win(b_tl, cell_lines, (0, 1)) is False
    win_board = [[X, X, X], [O, O, EMPTY], [EMPTY, EMPTY, EMPTY]]
    assert bot.check_win(win_board, cell_lines, (0, 2)) is True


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

    if bot.check_win(board, cell_lines, move):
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


def verify_bot(board:list[list],
            k: int,
            player:str,
            torus:bool = False) -> None:
    """
    Verifies alpha-beta symmetry bot with naive version
    """
    m, n = len(board), len(board[0])

    win_score = m * n + 10
    winning_lines = rules.get_winning_lines(m, n, k, torus)
    valid_symmetries = symmetry_group(m, n, torus)
    cell_priority = rules.get_cell_priority(m, n, winning_lines)
    cell_lines = rules.build_lines_by_cell(m, n, winning_lines)
    cache_table = {}

    naive = naive_negamax(deepcopy(board),
                  win_score,
                  player,
                  cell_lines)

    algo = bot.small_negamax(deepcopy(board),
                   win_score,
                   player,
                   cell_lines,
                   cell_priority,
                   valid_symmetries,
                   cache_table,
    )

    assert naive == algo, f"Score mismatch: {algo} != {naive}"

    bot_move = bot.get_small_bot_move(deepcopy(board),
                            player,
                            cache_table,
                            valid_symmetries,
                            cell_lines,
                            cell_priority,
                            )

    assert bot_move is not None, "Bot returned on not finished board"

    r, c = bot_move

    test_board = deepcopy(board)
    test_board[r][c] = player

    next_player = O if player == X else O

    score = -naive_negamax(test_board,
                           win_score,
                           next_player,
                           cell_lines,
                           bot_move,
                           1
                           )

    assert score == naive, f"Suboptimal move {bot_move}: {score} != {naive}"

def test_bot():
    """
    Test negamax, naive_negamax, get_bot_move, and verify_bot
    """
    board_3x3 = [[EMPTY] * 3 for _ in range(3)]
    verify_bot(board_3x3, k=3, player=X, torus=False)
    verify_bot(board_3x3, k=3, player=X, torus=True)

    board_2x3 = [[EMPTY] * 3 for _ in range(2)]
    verify_bot(board_2x3, k=3, player=X, torus=False)

    after_x_center = [[EMPTY, EMPTY, EMPTY], [EMPTY, X, EMPTY], [EMPTY, EMPTY, EMPTY]]
    verify_bot(after_x_center, k=3, player=O, torus=False)

    endgame_4x4 = [
        [X, O, X, EMPTY],
        [EMPTY, X, O, EMPTY],
        [O, EMPTY, X, EMPTY],
        [EMPTY, O, EMPTY, EMPTY],
    ]
    verify_bot(endgame_4x4, k=3, player=X, torus=False)

    full_board = [[X, O, X], [X, O, O], [O, X, X]]
    syms = symmetry_group(3, 3, False)
    lines = rules.winning_lines_basic(3, 3, 3)
    cell_lines = rules.build_lines_by_cell(3, 3, lines)
    priorities = rules.get_cell_priority(3, 3, lines) 
    assert bot.get_bot_move(full_board, X, {}, syms, cell_lines, priorities, lines) is None


def test_big_bot():
    """
    Test bot on boards bigger than 16 cells
    """

    empty_5x5 = interface.create_board(5, 5)

    assert bot.get_move_candidates(empty_5x5) == [(2, 2)]

    corner_board = interface.create_board(5, 5)
    corner_board[0][0] = X

    assert sorted(bot.get_move_candidates(corner_board, radius=1)) == [(0, 1), (1, 0), (1, 1)]

    assert len(bot.get_move_candidates(corner_board, torus=True, radius=1)) == 8

    lines_3x3 = rules.winning_lines_basic(3, 3, 3)
    eval_board = [[X, X, EMPTY], [O, EMPTY, EMPTY], [EMPTY, EMPTY, EMPTY]]
    assert bot.evaluate_board(eval_board, lines_3x3, X) == 110
    assert bot.evaluate_board(eval_board, lines_3x3, O) == -110

    blocked_board = [[X, O, X], [EMPTY, EMPTY, EMPTY], [EMPTY, EMPTY, EMPTY]]
    assert bot.evaluate_board(blocked_board, lines_3x3, X) == 30

    draw_board = [[X, O, X], [O, X, O], [O, X, O]]
    assert bot.evaluate_board(draw_board, lines_3x3, X) == 0


    lines_5x5 = rules.winning_lines_basic(5, 5, 4)
    syms_5x5 = symmetry_group(5, 5, False)
    cell_lines_5x5 = rules.build_lines_by_cell(5, 5, lines_5x5)
    priorities_5x5 = rules.get_cell_priority(5, 5, lines_5x5)

    assert bot.get_bot_move(
        empty_5x5, X, {}, syms_5x5, cell_lines_5x5, priorities_5x5, lines_5x5
    ) == (2, 2)

    win_in_one = interface.create_board(5, 5)
    win_in_one[0][0] = win_in_one[0][1] = win_in_one[0][2] = X
    win_in_one[2][0] = win_in_one[2][1] = O
    assert bot.get_bot_move(
        win_in_one, X, {}, syms_5x5, cell_lines_5x5, priorities_5x5, lines_5x5, torus=False
    ) == (0, 3)

    must_block = interface.create_board(5, 5)
    must_block[2][0] = must_block[2][1] = must_block[2][2] = O
    must_block[0][0] = must_block[4][4] = X
    assert bot.get_bot_move(
        must_block, X, {}, syms_5x5, cell_lines_5x5, priorities_5x5, lines_5x5, torus=False
    ) == (2, 3)

    full_5x5 = [[X if (r + c) % 2 == 0 else O for c in range(5)] for r in range(5)]
    assert bot.get_bot_move(
        full_5x5, X, {}, syms_5x5, cell_lines_5x5, priorities_5x5, lines_5x5, torus=False
    ) is None


def test_counting():
    """
    Test Burnside's lemma and Polya enumeration in counting.py
    """
    syms_3x3 = symmetry_group(3, 3, torus=False)
    assert len(syms_3x3) == 8

    assert counting.cycles(syms_3x3[0]) == [[i] for i in range(9)]
    assert counting.cycle_lengths(syms_3x3[0]) == [1] * 9
    assert all(sum(lengths) == 9 for lengths in counting.group_cycle_lengths(syms_3x3))

    assert sorted(counting.cycle_lengths(syms_3x3[1])) == [1, 4, 4]
    assert sum(counting.cycle_index(syms_3x3).values()) == len(syms_3x3)

    total_3x3 = counting.burnside(syms_3x3, colors=3)
    assert total_3x3 == 2862
    assert counting.polya(syms_3x3, 0, 0) == 1
    assert counting.polya(syms_3x3, 1, 0) == 3  # corner, edge, center
    assert counting.polya(syms_3x3, 5, 5) == 0  # exceeds 9 cells

    polya_sum = sum(
        counting.polya(syms_3x3, a, b)
        for a in range(10)
        for b in range(10 - a)
    )
    assert polya_sum == total_3x3

    syms_2x3 = symmetry_group(2, 3, torus=False)
    all_2x3 = [''.join(cells) for cells in itertools.product(['x', '0', '.'], repeat=6)]
    unique_orbits = {bfs.canonical(b, syms_2x3) for b in all_2x3}
    assert counting.burnside(syms_2x3, colors=3) == len(unique_orbits)
    for a in range(7):
        for b in range(7 - a):
            expected = sum(1 for s in unique_orbits if s.count('x') == a and s.count('0') == b)
            assert counting.polya(syms_2x3, a, b) == expected, (a, b)


def test_bfs():
    """
    Test BFS state exploration and symmetry reduction in bfs.py
    """
    assert symmetry_group(1, 1, torus=False) == [[0]]
    assert symmetry_group(1, 1, torus=True) == [[0]]
    assert len(symmetry_group(2, 3, torus=False)) == 4
    assert len(symmetry_group(2, 3, torus=True)) == 12
    assert len(symmetry_group(3, 3, torus=False)) == 8
    assert len(symmetry_group(3, 3, torus=True)) == 72

    syms_3x3 = symmetry_group(3, 3, torus=False)
    corners = ['x........', '..x......', '......x..', '........x']
    assert len({bfs.canonical(b, syms_3x3) for b in corners}) == 1

    assert bfs.whose_move('x.0.') == ['xx0.', 'x.0x']
    assert not bfs.whose_move('x0x0')

    lines_3x3 = bfs.get_winning_lines(3, 3, 3, torus=False)
    assert len(lines_3x3) == 8
    assert len(bfs.get_winning_lines(3, 3, 3, torus=True)) == 12
    assert bfs.define_win('xxx.0.0..', lines_3x3) is True
    assert bfs.define_win('x.x.0.0..', lines_3x3) is False

    assert bfs.bfs(3, 3, 3, torus=False, use_symmetry=False) == 5478
    assert bfs.bfs(3, 3, 3, torus=False, use_symmetry=True) == 765
    assert bfs.bfs(3, 3, 3, torus=False, use_symmetry=True, symmetries=syms_3x3) == 765

    comp = bfs.compare_bfs(3, 3, 3, torus=False)
    assert comp['without_symmetry']['positions'] == 5478
    assert comp['with_symmetry']['positions'] == 765
    assert comp['without_symmetry']['time'] >= 0
    assert comp['with_symmetry']['time'] >= 0

    assert bfs.convert('..x.0...0', 3, 3) == [['', '', 'x'], ['', '0', ''], ['', '', '0']]


def test_main():
    """
    Test main game loop in main.py
    """
    buf = io.StringIO()
    with patch.object(sys, 'argv', ['main.py', '-m', '0']), redirect_stdout(buf):
        main.main()
    assert 'm, n, k must be positive' in buf.getvalue()

    move_inputs = ['bad_input', '0'] + [str(coord) for r in range(3) for c in range(3) for coord in (r, c)]
    game_out = io.StringIO()
    with (
        patch.object(sys, 'argv', ['main.py', '-m', '3', '-n', '3', '-k', '3', '-p', 'x', '-b', 'default']),
        patch('os.system'),
        patch('builtins.input', side_effect=move_inputs),
        redirect_stdout(game_out),
    ):
        main.main()

    last_line = game_out.getvalue().strip().splitlines()[-1]
    assert last_line in ('x_wins', 'o_wins', 'draw'), last_line


def test_guitest2():
    """
    Test Tkinter GUI callbacks in guitest2.py without blocking on mainloop
    """
    try:
        import tkinter as tk
        from tkinter import messagebox
    except ImportError:
        return

    with (
        patch.object(tk.Tk, 'mainloop', lambda self: None),
        patch.object(messagebox, 'showerror') as mock_err,
        patch.object(messagebox, 'askquestion', return_value='no') as mock_ask,
    ):
        try:
            import guitest2
        except tk.TclError:
            return

        try:
            guitest2.e_m.delete(0, tk.END)
            guitest2.e_m.insert(0, '0')
            guitest2.e_n.delete(0, tk.END)
            guitest2.e_n.insert(0, '3')
            guitest2.e_k.delete(0, tk.END)
            guitest2.e_k.insert(0, '3')
            guitest2.new_game()
            assert mock_err.called

            guitest2.e_m.delete(0, tk.END)
            guitest2.e_m.insert(0, '3')
            guitest2.x_o.set(X)
            guitest2.t_b.set('board')
            guitest2.new_game()

            assert guitest2.state['player'] == X
            assert guitest2.state['bot_symbol'] == O
            assert len(guitest2.state['board']) == 3
            assert guitest2.state['torus'] is False

            guitest2.click_ttt(1, 1)
            assert guitest2.state['board'][1][1] == X
            assert guitest2.state['buts'][1][1].cget('text') == X
            assert sum(row.count(O) for row in guitest2.state['board']) == 1

            guitest2.click_ttt(1, 1)
            assert sum(row.count(O) for row in guitest2.state['board']) == 1

            assert guitest2.game_over() is False
            guitest2.state['board'] = [[X, X, X], [O, O, EMPTY], [EMPTY, EMPTY, EMPTY]]
            assert guitest2.game_over() is True
            assert mock_ask.called

            guitest2.x_o.set(O)
            guitest2.new_game()
            assert sum(row.count(X) for row in guitest2.state['board']) == 1
        finally:
            guitest2.root.destroy()

def test_permutations():
    """
    Test basic functions for permutations
    """
    rot = rotation(3)
    assert is_permutation(rot)
    assert is_permutation([0, 0, 1]) is False
    assert is_permutation([0, 3, 1]) is False

    assert compose(rot, identity(9)) == rot
    assert compose(identity(9), rot) == rot
    assert compose(rot, inverse(rot)) == identity(9)
    assert compose(inverse(rot), rot) == identity(9)

    assert power(rot, 2) == [8, 7, 6, 5, 4, 3, 2, 1, 0]
    assert power(rot, 4) == identity(9)

    board = ['x', 'o', '', '', '', '', '', '', '']
    assert apply_to_board(rot, board) == ['', '', 'x', '', '', 'o', '', '', '']
    assert board == ['x', 'o', '', '', '', '', '', '', '']

    table = [['x', '', 'o'], ['', 'x', '']]
    assert to_table(to_flat(table), 3) == table


def test_generators():
    """
    Test that generators are correct permutations
    """
    for m in range(1, 7):
        for n in range(1, 7):
            for gen in generators_board(m, n):
                assert is_permutation(gen), (m, n)

    for m in range(3, 7):
        for n in range(3, 7):
            for gen in generators_torus(m, n):
                assert is_permutation(gen), (m, n)

    assert power(rotation(4), 4) == identity(16)
    assert power(flip_left_right(3, 4), 2) == identity(12)
    assert power(flip_up_down(3, 4), 2) == identity(12)
    assert power(shift_right(3, 4), 4) == identity(12)
    assert power(shift_down(3, 4), 3) == identity(12)


def test_group_order():
    """
    Test the number of symmetries
    """
    known = [(3, 3, False, 8), (4, 4, False, 8), (3, 4, False, 4),
             (2, 5, False, 4), (1, 4, False, 2),
             (3, 3, True, 72), (3, 4, True, 48), (4, 4, True, 128), (5, 5, True, 200)]
    for m, n, torus, order in known:
        assert len(symmetry_group(m, n, torus)) == order, (m, n, torus)

    for m in range(3, 6):
        for n in range(3, 6):
            if m == n:
                order = 8 * m * n
            else:
                order = 4 * m * n
            assert len(symmetry_group(m, n, True)) == order, (m, n)


def test_group_rules():
    """
    Test that the result is really a group:
    it has identity, inverses and is closed
    """
    for m, n, torus in [(3, 3, False), (3, 4, False), (4, 4, False), (3, 3, True)]:
        group = symmetry_group(m, n, torus)
        assert identity(m * n) in group, (m, n, torus)
        for perm in group:
            assert is_permutation(perm)
            assert inverse(perm) in group, (m, n, torus)
            for other in group:
                assert compose(perm, other) in group, (m, n, torus)


def test_canonical():
    """
    Test canonical form
    """
    group = symmetry_group(3, 3, False)
    board = ['x', 'o', '', '', '', '', '', '', '']
    for perm in group:
        moved = apply_to_board(perm, board)
        assert canonical_form(moved, group) == canonical_form(board, group)

    corner = ['x', '', '', '', '', '', '', '', '']
    center = ['', '', '', '', 'x', '', '', '', '']
    assert are_same(corner, center, group) is False

    forms = []
    for cell in range(9):
        one_x = ['', '', '', '', '', '', '', '', '']
        one_x[cell] = 'x'
        form = canonical_form(one_x, group)
        if form not in forms:
            forms.append(form)
    assert len(forms) == 3

    torus_group = symmetry_group(3, 3, True)
    assert are_same(corner, center, torus_group)


def test_with_team_code():
    """
    Test that our group is the same as in bfs.py
    and works with counting.py
    """
    from counting import burnside, polya

    group = symmetry_group(3, 3, False)
    assert burnside(group) == 2862
    assert polya(group, 1, 0) == 3

if __name__ == '__main__':
    all_tests = (
        test_config,
        test_validation,
        test_interface_io,
        test_lines,
        test_check_game_3x3,
        test_random_games,
        test_bot_transformations,
        test_bot,
        test_big_bot,
        test_counting,
        test_bfs,
        test_main,
        test_guitest2,
        test_permutations,
        test_generators,
        test_group_order,
        test_group_rules,
        test_canonical,
        test_with_team_code
    )
    for test in all_tests:
        test()
        print(test.__name__, 'ok')
