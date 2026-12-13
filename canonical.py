"""
One board for all boards that are the same up to symmetry.
"""

from permutations import apply_to_board


def canonical_form(board: list, group: list) -> list:
    """
    Applies every symmetry to the board and takes the smallest result.
    Boards that differ only by a symmetry get the same result.

    >>> from symmetry_group import symmetry_group
    >>> group = symmetry_group(3, 3, False)
    >>> canonical_form(['', '', 'x', '', '', '', '', '', ''], group)
    ['', '', '', '', '', '', '', '', 'x']
    >>> canonical_form(['x', '', '', '', '', '', '', '', ''], group)
    ['', '', '', '', '', '', '', '', 'x']
    """
    best = board
    for perm in group:
        new_board = apply_to_board(perm, board)
        if new_board < best:
            best = new_board
    return best


def are_same(board1: list, board2: list, group: list) -> bool:
    """
    Checks if two boards differ only by a symmetry.

    >>> from symmetry_group import symmetry_group
    >>> group = symmetry_group(3, 3, False)
    >>> are_same(['x', '', '', '', '', '', '', '', ''], ['', '', '', '', '', '', '', '', 'x'], group)
    True
    >>> are_same(['x', '', '', '', '', '', '', '', ''], ['', '', '', '', 'x', '', '', '', ''], group)
    False
    """
    return canonical_form(board1, group) == canonical_form(board2, group)


if __name__ == '__main__':
    import doctest
    doctest.testmod()
