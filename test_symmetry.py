"""
Tests for tasks 8-11: permutations, symmetry group and canonical form.
"""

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
    from bfs import get_symmetries
    from counting import burnside, polya

    for m, n, torus in [(3, 3, False), (3, 4, False), (4, 4, False),
                        (3, 3, True), (3, 4, True), (4, 4, True)]:
        mine = symmetry_group(m, n, torus)
        theirs = get_symmetries(m, n, torus)
        assert len(mine) == len(theirs), (m, n, torus)
        for perm in mine:
            assert perm in theirs, (m, n, torus)

    group = symmetry_group(3, 3, False)
    assert burnside(group) == 2862
    assert polya(group, 1, 0) == 3


if __name__ == '__main__':
    for test in (test_permutations, test_generators, test_group_order,
                 test_group_rules, test_canonical, test_with_team_code):
        test()
        print(test.__name__, 'ok')
