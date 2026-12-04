"""
Stress tests
"""

import itertools #комбінації клітинок для перебору
import random

from interface import (
    input_validation,
)

from bot import (
    winning_lines_basic,
    winning_lines_torus,
    verify_bot
)

from config import (
    X,
    O,
    EMPTY
)

from rules import (
    check_game
)

def test_validation():
    """
    Test input validation
    """
    assert input_validation(' 3 ', '4', 3, 'х', ' Torus ') == (True, (3, 4, 3, X,'torus'))
    assert input_validation(5, 5, 4, O, 'звичайна') == (True, (5, 5, 4, O, 'board'))
    bad = [(2, 3, 2, 'x', 'torus'), (3, 3, 4, 'x', 'torus'),
           (3, 5, 4, 'x', 'torus'), (0, 3, 3, 'x', 'board'), (-1, 3, 3, 'x', 'board'),
            ('abc', 3, 3, 'x', 'board'), (3.5, 3, 3, 'x', 'board'),
           (True, 3, 3, 'x', 'board'), ('', 3, 3, 'x', 'board'), (3, 3, 3, 'x', 'chess'),
           (3, 3, 3, 'x', None), (3, 3, 3, 'fdfdf', 'board')]
    for args in bad:
        assert input_validation(*args)[0] is False, args


def test_lines():
    """
    Test input validation
    """
    #звичайна дошка: кількість ліній за формулою
    for m, n, k in itertools.product(range(2, 7), range(2, 7), range(2, 7)):
        if k <= max(m, n):
            h, w = max(0, m - k + 1), max(0, n - k + 1)
            lines = winning_lines_basic(m, n, k)
            assert len(lines) == m * w + n * h + 2 * h * w, (m, n, k)
    #тор: відомі значення і без дублікатів
    for (m, n, k), count in {(3, 3, 3): 12, (4, 4, 3): 64,
                             (4, 4, 4): 16, (3, 4, 3): 40}.items():
        lines = winning_lines_torus(m, n, k)
        assert len(lines) == count, (m, n, k)
        assert len({frozenset(line) for line in lines}) == count
        assert all(len(set(line)) == k for line in lines)
    assert [(0, 1), (1, 2), (2, 0)] in winning_lines_torus(3, 3, 3)


def test_check_game_3x3():
    """
    Test input validation
    """
    lines = winning_lines_basic(3, 3, 3)
    counts = {}
    for cells in itertools.product([X, O, EMPTY], repeat=9):
        board = [list(cells[i:i + 3]) for i in (0, 3, 6)]
        state = check_game(board, lines)
        counts[state] = counts.get(state, 0) + 1
    assert counts == {'invalid': 14205, 'ongoing': 4520, 'x_wins': 626,
                      'o_wins': 316, 'draw': 16}, counts
    #одна й та сама позиція: на торі виграш, на звичайній дошці гра продовжується
    board = [[O, X, EMPTY], [EMPTY, O, X], [X, EMPTY, EMPTY]]
    assert check_game(board, winning_lines_torus(3, 3, 3)) == 'x_wins'
    assert check_game(board, lines) == 'ongoing'


def test_random_games():
    """
    Test input validation
    """
    for (m, n, k), torus in itertools.product([(3, 3, 3), (4, 4, 3), (5, 5, 4)], [False, True]):
        lines = (winning_lines_torus if torus else winning_lines_basic)(m, n, k)
        for _ in range(200):
            board = [[EMPTY] * n for _ in range(m)]
            cells = [(r, c) for r in range(m) for c in range(n)]
            random.shuffle(cells)
            for i, (r, c) in enumerate(cells):
                board[r][c] = X if i % 2 == 0 else O
                state = check_game(board, lines)
                assert state != 'invalid', board
                if state != 'ongoing':
                    break
            assert state in ('x_wins', 'o_wins', 'draw'), board


def test_bot():
    """
    Test bot
    """
    board_3x3 = [[EMPTY] * 3 for _ in range(3)]
    verify_bot(board_3x3, k=3, player=X, torus=False)

    verify_bot(board_3x3, k=3, player=X, torus=True)

    board_2x3 = [[EMPTY] * 3 for _ in range(2)]
    verify_bot(board_2x3, k=3, player=X, torus=False)

    endgame_4x4 = [
        [X, O, X, EMPTY],
        [EMPTY, X, O, EMPTY],
        [O, EMPTY, X, EMPTY],
        [EMPTY, O, EMPTY, EMPTY],
    ]
    verify_bot(endgame_4x4, k=3, player=X, torus=False)


if __name__ == '__main__':
    for test in (test_validation, test_lines, test_check_game_3x3, test_random_games, test_bot):
        test()
        print(test.__name__, 'ok')
