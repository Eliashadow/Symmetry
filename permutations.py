"""
Functions for moving cells on the board.
"""


def cell_number(row: int, col: int, n: int) -> int:
    """
    Gives the number of the cell in this row and column.
    n is the number of columns.

    >>> cell_number(1, 2, 3)
    5
    """
    return row * n + col


def identity(size: int) -> list:
    """
    Makes a list where every cell stays in its place.

    >>> identity(4)
    [0, 1, 2, 3]
    """
    result = []
    for i in range(size):
        result.append(i)
    return result


def is_permutation(perm: list) -> bool:
    """
    Checks that each number from 0 to size - 1 is in the list one time.

    >>> is_permutation([2, 0, 1])
    True
    >>> is_permutation([0, 0, 1])
    False
    >>> is_permutation([0, 3, 1])
    False
    """
    size = len(perm)
    used = []
    for i in range(size):
        used.append(False)

    for value in perm:
        if value < 0 or value >= size:
            return False
        if used[value]:
            return False
        used[value] = True
    return True


def compose(first: list, second: list) -> list:
    """
    Does first, then second, and gives the result as one list.

    >>> compose([1, 2, 0], [0, 2, 1])
    [2, 1, 0]
    >>> compose([1, 2, 0], [0, 1, 2])
    [1, 2, 0]
    """
    result = []
    for i in range(len(first)):
        result.append(second[first[i]])
    return result


def inverse(perm: list) -> list:
    """
    Gives the list that moves every cell back.

    >>> inverse([1, 2, 0])
    [2, 0, 1]
    >>> compose([1, 2, 0], inverse([1, 2, 0]))
    [0, 1, 2]
    """
    result = []
    for i in range(len(perm)):
        result.append(0)

    for i in range(len(perm)):
        result[perm[i]] = i
    return result


def power(perm: list, times: int) -> list:
    """
    Does perm the given number of times.

    >>> power([1, 2, 3, 0], 2)
    [2, 3, 0, 1]
    >>> power([1, 2, 3, 0], 4)
    [0, 1, 2, 3]
    """
    result = identity(len(perm))
    for _ in range(times):
        result = compose(result, perm)
    return result


def apply_to_board(perm: list, board: list) -> list:
    """
    Moves the mark from cell i to cell perm[i].
    Makes a new board and does not change the old one.

    >>> apply_to_board([1, 2, 0], ['x', 'o', ''])
    ['', 'x', 'o']
    """
    result = []
    for i in range(len(board)):
        result.append('')

    for i in range(len(board)):
        result[perm[i]] = board[i]
    return result


def to_flat(board: list) -> list:
    """
    Makes one list from a board with rows.

    >>> to_flat([['x', ''], ['', 'o']])
    ['x', '', '', 'o']
    """
    result = []
    for row in board:
        for cell in row:
            result.append(cell)
    return result


def to_table(board: list, n: int) -> list:
    """
    Makes a board with rows from one list.
    n is the number of columns.

    >>> to_table(['x', '', '', 'o'], 2)
    [['x', ''], ['', 'o']]
    """
    result = []
    row = []
    for cell in board:
        row.append(cell)
        if len(row) == n:
            result.append(row)
            row = []
    return result


if __name__ == '__main__':
    import doctest
    doctest.testmod()