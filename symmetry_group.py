"""
Symmetry group of the board: generators and closure.
"""

from permutations import cell_number, identity, compose


def rotation(n: int) -> list:
    """
    Turns a square board n x n by 90 degrees clockwise.
    Cell (row, col) goes to (col, n - 1 - row).

    >>> rotation(3)
    [2, 5, 8, 1, 4, 7, 0, 3, 6]
    """
    perm = []
    for row in range(n):
        for col in range(n):
            perm.append(cell_number(col, n - 1 - row, n))
    return perm


def flip_left_right(m: int, n: int) -> list:
    """
    Mirrors the board: left side goes to the right side.
    Cell (row, col) goes to (row, n - 1 - col).

    >>> flip_left_right(2, 3)
    [2, 1, 0, 5, 4, 3]
    """
    perm = []
    for row in range(m):
        for col in range(n):
            perm.append(cell_number(row, n - 1 - col, n))
    return perm


def flip_up_down(m: int, n: int) -> list:
    """
    Mirrors the board: top goes to the bottom.
    Cell (row, col) goes to (m - 1 - row, col).

    >>> flip_up_down(2, 3)
    [3, 4, 5, 0, 1, 2]
    """
    perm = []
    for row in range(m):
        for col in range(n):
            perm.append(cell_number(m - 1 - row, col, n))
    return perm


def generators_board(m: int, n: int) -> list:
    """
    Gives the basic symmetries of a normal board.
    Square board: rotation and one flip.
    Other board: two flips.

    >>> len(generators_board(3, 3))
    2
    >>> generators_board(2, 3)
    [[3, 4, 5, 0, 1, 2], [2, 1, 0, 5, 4, 3]]
    """
    generators = []
    if m == n:
        generators.append(rotation(n))
        generators.append(flip_left_right(m, n))
    else:
        generators.append(flip_up_down(m, n))
        generators.append(flip_left_right(m, n))
    return generators


def shift_right(m: int, n: int) -> list:
    """
    Moves every cell one step to the right on a torus.
    The last column comes back to the first one.

    >>> shift_right(2, 3)
    [1, 2, 0, 4, 5, 3]
    """
    perm = []
    for row in range(m):
        for col in range(n):
            new_col = col + 1
            if new_col == n:
                new_col = 0
            perm.append(cell_number(row, new_col, n))
    return perm


def shift_down(m: int, n: int) -> list:
    """
    Moves every cell one step down on a torus.
    The last row comes back to the first one.

    >>> shift_down(3, 2)
    [2, 3, 4, 5, 0, 1]
    """
    perm = []
    for row in range(m):
        new_row = row + 1
        if new_row == m:
            new_row = 0
        for col in range(n):
            perm.append(cell_number(new_row, col, n))
    return perm


def generators_torus(m: int, n: int) -> list:
    """
    Gives the basic symmetries of a torus.
    It is the same as for a normal board, plus two shifts.

    >>> len(generators_torus(3, 3))
    4
    """
    generators = generators_board(m, n)
    generators.append(shift_right(m, n))
    generators.append(shift_down(m, n))
    return generators


def closure(generators: list, size: int) -> list:
    """
    Finds all symmetries that we can get from the generators.
    We start with identity. Then we combine every symmetry we have
    with every generator and add the new ones.
    We repeat it while something new appears.

    >>> closure([[1, 2, 0]], 3)
    [[0, 1, 2], [1, 2, 0], [2, 0, 1]]
    """
    group = [identity(size)]
    found_new = True

    while found_new:
        found_new = False
        new_perms = []
        for perm in group:
            for gen in generators:
                new_perm = compose(perm, gen)
                if new_perm not in group and new_perm not in new_perms:
                    new_perms.append(new_perm)

        if len(new_perms) > 0:
            found_new = True
            for perm in new_perms:
                group.append(perm)

    return group


def symmetry_group(m: int, n: int, torus: bool) -> list:
    """
    Gives all symmetries of the board m x n.

    >>> len(symmetry_group(3, 3, False))
    8
    >>> len(symmetry_group(3, 4, False))
    4
    >>> len(symmetry_group(3, 3, True))
    72
    >>> len(symmetry_group(3, 4, True))
    48
    """
    if torus:
        generators = generators_torus(m, n)
    else:
        generators = generators_board(m, n)
    return closure(generators, m * n)


if __name__ == '__main__':
    import doctest
    doctest.testmod()
