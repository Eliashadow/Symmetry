'''
something
'''

win_score = 100

def transpose(board: list[list]) -> list[list]:
    """
    Creates new matrix with NxM instead of MxN

    :param board: list[list], A 2D list representing game board

    :return: list[list], A list of lists which represents board reflected by main diagonal

    >>> board = [['0', 'x', '', '0'], ['0', 'x', '', '0'], ['', '', '', '0'], ['0', 'x', 'x', '0']]
    >>> transpose(board)
    [['0', '0', '', '0'], ['x', 'x', '', 'x'], ['', '', '', 'x'], ['0', '0', '0', '0']]
    >>> transpose(board) != board
    True
    >>> board = None
    >>> transpose(board)
    """

    if not board or not board[0]:
        return None

    m, n = len(board), len(board[0])
    transformed_board = [[board[row][col] for row in range(m)] for col in range(n)]

    return transformed_board


def flip(board: list[list], h_axis: bool = False, v_axis: bool = False) -> list[list]:
    """
    Creates new matrix with reflection by horizontal or vertical axis

    :param board: list[list], A 2D list representing game board
    :param h_axis: bool, by default False, A setting to make vertical flip
    :param v_axis: bool, by default False, A setting to make horizontal flip

    :return: list[list], A list with lists which represents board reflected by applied axis

    >>> board = None
    >>> flip(board)
    >>> board = [['0', 'x', '', '0'], ['0', 'x', '', '0'], ['', '', '', '0'], ['0', 'x', 'x', '0']]
    >>> flip(board)
    [['0', 'x', '', '0'], ['0', 'x', '', '0'], ['', '', '', '0'], ['0', 'x', 'x', '0']]
    >>> flip(board, True)
    [['0', 'x', 'x', '0'], ['', '', '', '0'], ['0', 'x', '', '0'], ['0', 'x', '', '0']]
    >>> flip(board, True) != board
    True
    >>> flip(board, v_axis = True)
    [['0', '', 'x', '0'], ['0', '', 'x', '0'], ['0', '', '', ''], ['0', 'x', 'x', '0']]
    >>> flip(board, True, True)
    [['0', 'x', 'x', '0'], ['0', '', '', ''], ['0', '', 'x', '0'], ['0', '', 'x', '0']]
    """

    if not board or not board[0]:
        return None

    transformed_board = board[::]

    m, n = len(board), len(board[0])
    if v_axis and h_axis:
        transformed_board = [[board[row][j-1] for j in range(n, 0, -1)] for row in range(m)]
        transformed_board = [transformed_board[i-1] for i in range(m, 0, -1)]
    elif h_axis:
        transformed_board = [board[i-1] for i in range(m, 0, -1)]
    elif v_axis:
        transformed_board = [[board[row][j-1] for j in range(n, 0, -1)] for row in range(m)]

    return transformed_board


def create_numbered_board(board: list[list]) -> list[list]:
    """
    Creates numbered board

    :param board: list[list], A 2D list representing game board

    :return: list[list], A list of lists with numbered cells
    >>> board = [['0', 'x', '', '0'], ['0', 'x', '', '0'], ['', '', '', '0'], ['0', 'x', 'x', '0']]
    >>> create_numbered_board(board)
    [[0, 1, 2, 3], [4, 5, 6, 7], [8, 9, 10, 11], [12, 13, 14, 15]]

    """

    m, n = len(board), len(board[0])
    numbered_board = []

    counter = 0
    for _ in range(m):
        row = []
        for _ in range(n):
            row.append(counter)
            counter += 1
        numbered_board.append(row)

    return numbered_board


def permutation(board: list[list]) -> list[tuple[list, str]] | None:
    '''
    Generates unique symmetry transformations of the board preserve its dimension

    Applies transformation in the following order:
    1. '0' - identity
    2. '90' -  90-degree clockwise rotation
    3. '180' - 180-degree clockwise rotation
    4. '270' - 270-degree clockwise rotation
    5. 'v' - Flip vertical h-axis
    6. 'h' - Flip horizontal v-axis
    7. 'd1' - Main diagonal reflectiom
    8. 'd2' - Sup diagonal reflection

    :param board: list[list], A 2D list representing game board

    :return: list[tuple[list, str]] | None, A list of tuples with transformed board
    and names of symmetries, or None if the board is empty

    >>> board = [['0', 'x', '', '0'], ['0', 'x', '', '0'], ['', '', '', '0'], ['0', 'x', 'x', '0']]
    >>> permutation(board)
    [([['0', 'x', '', '0'], ['0', 'x', '', '0'], ['', '', '', '0'], ['0', 'x', 'x', '0']], '0'), \
([['0', '', '0', '0'], ['x', '', 'x', 'x'], ['x', '', '', ''], ['0', '0', '0', '0']], '90'), \
([['0', 'x', 'x', '0'], ['0', '', '', ''], ['0', '', 'x', '0'], ['0', '', 'x', '0']], '180'), \
([['0', '0', '0', '0'], ['', '', '', 'x'], ['x', 'x', '', 'x'], ['0', '0', '', '0']], '270'), \
([['0', 'x', 'x', '0'], ['', '', '', '0'], ['0', 'x', '', '0'], ['0', 'x', '', '0']], 'v'), \
([['0', '', 'x', '0'], ['0', '', 'x', '0'], ['0', '', '', ''], ['0', 'x', 'x', '0']], 'h'), \
([['0', '0', '', '0'], ['x', 'x', '', 'x'], ['', '', '', 'x'], ['0', '0', '0', '0']], 'd1'), \
([['0', '0', '0', '0'], ['x', '', '', ''], ['x', '', 'x', 'x'], ['0', '', '0', '0']], 'd2')]
    '''

    if not board or not board[0]:
        return None

    permutations = [(board, '0'),
                    (flip(transpose(board), v_axis=True), '90'),
                    (flip(board, True, True), '180'),
                    (transpose(flip(board, v_axis=True)), '270'),
                    (flip(board, h_axis=True), 'v'),
                    (flip(board, v_axis=True), 'h'),
                    (transpose(board), 'd1'),
                    (transpose(flip(board, True, True)), 'd2')
            ]

    correct_permutations = []

    m, n = len(board), len(board[0])

    for perm, name in permutations:
        # Checking for non-squared boards
        if (len(perm) == m and len(perm[0]) == n):
            # Checking for duplicates
            if all(perm[0] != item[0] for item in correct_permutations):
                correct_permutations.append((perm, name))

    return correct_permutations


def is_invariant(board: list[list]) -> list[tuple[list, str]] | None:
    '''
    Finds all board symmetries under which the current board state remains unchanged

    :param board: list[list], A 2D list representing game board

    :return: list[tuple[list, str]] | None, A list of tuples with numbered boards
    and names of position and leave the board unchanged or None if the board is empty or invalid


    >>> board = [['0', 'x', '', '0'], ['0', 'x', '', '0'], ['', '', '', '0'], ['0', 'x', 'x', '0']]
    >>> len(is_invariant(board)) in (1, 2, 4, 8)
    True
    >>> is_invariant(board)
    [([[0, 1, 2, 3], [4, 5, 6, 7], [8, 9, 10, 11], [12, 13, 14, 15]], '0')]
    >>> board = [['x', '', 'x'], ['', '0', ''], ['x', '', 'x']]
    >>> len(is_invariant(board))
    8
    '''

    if not board or not board[0]:
        return None

    m, n = len(board), len(board[0])
    numbered_board = create_numbered_board(board)
    valid_symmetries = permutation(numbered_board)

    result = []
    for num_board, name in valid_symmetries:
        is_same = True
        for row in range(m):
            for col in range(n):
                pos_num = num_board[row][col]
                orig_row = pos_num // n
                orig_col = pos_num % n
                if board[row][col] != board[orig_row][orig_col]:
                    is_same = False
                    break
            if not is_same:
                break

        if is_same:
            result.append((num_board, name))

    if len(result) in (1, 2, 4, 8):
        return result

    return None


def get_move_orbits(board:list[list],
                    stablizer_list:list[tuple[list, str]]) -> list[tuple[int, int]]:
    '''
    Divides available empty cells into orbits and returns unique moves
    
    :param board: list[list], A 2D list representing game board
    :param stablizer_list: list[tuple[list, str]], A list of board's invariant symmetries
    
    :return: list[tuple[int, int]], A list of unique represantation for each distinct orbit

    >>> board = [['', '', '', ''], ['', '', '', ''], ['', '', '', ''], ['', '', '', '']]
    >>> len(get_move_orbits(board, is_invariant(board)))
    3
    '''
    m, n = len(board), len(board[0])
    visited = set()
    unique_moves = []

    for row in range(m):
        for col in range(n):
            if (row, col) in visited or board[row][col] != '':
                continue
            unique_moves.append((row, col))
            for num_board, _ in stablizer_list:
                pos_num = num_board[row][col]
                orig_row = pos_num // n
                orig_col = pos_num % n
                visited.add((orig_row, orig_col))

    return unique_moves


def get_cell_priority(m: int, n: int,
                      winning_lines: list[list[tuple[int, int]]]) -> list[list[tuple[int, float]]]:
    """
    Calculates priority scores for each cell based on winning lines built onto it
    and center proximity

    :param m: int, The number of rows on the board
    :param n: int, The number of columns on the board
    :param winning_lines: list[list[tuple[int, int]]], A list of winning lines

    :return: list[list[tuple[int, float]]], A 2D list where each cell is priority tuple

    >>> lines = [[(0, 0), (1,1), (2, 2)], [(0, 2), (1, 1), (2,0)]]
    >>> get_cell_priority(3, 3, lines)[1][1]
    (2, -0.0)
    """
    win_in_line = [[0] * n for _ in range(m)]
    for line in winning_lines:
        for row, col in line:
            win_in_line[row][col] += 1

    rows_center = (m-1) / 2
    cols_center = (n-1) / 2

    priorities = []
    for row in range(m):
        row_priority = []
        for col in range(n):
            distance = ((rows_center- row)**2 + (cols_center - col)**2) ** 0.5
            row_priority.append((win_in_line[row][col], -distance,))

        priorities.append(row_priority)

    return priorities


def get_winning_lines(board: list[list]):
    """
    someone owes me a code
    """
    ...


def check_winner(board: list[list],
                winning_lines: list[list[tuple]],
                move: tuple[int, int] = None) -> bool:
    '''
    Checks if there is a winner after move return True for win

    :param board: list[list], A 2D list representing game board
    :param winning_lines: list[list[tuple]], A list of winning lines represented with coordinates
    :param move: tuple[int, int], A move on board represented with tuple,
    at the start of the game is None

    :return: bool, True for win, otherwise False
    
    '''
    if move is None:
        return False

    sorted_wins = []
    for line in winning_lines:
        if move in line:
            sorted_wins.append(line)

    row, col = move

    if any(
        all(board[row][col] == board[win_row][win_col] for win_row, win_col in line)
        for line in sorted_wins):

        return True

    return False

def negamax(board:list[list],
            current_player:str,
            winninng_lines:list[list[tuple]],
            cell_priority:list[tuple],
            move:tuple=None,
            alpha:float=float('-inf'),
            beta:float=float('inf'),
            depth:int = 0) -> int:
    """
    Basic alpha-beta cutting with two scenario end of the game and recursive
    Alpha-beta cuttig allows to shorten the game tree destroying not optimal variation

    :param board: list[list], A 2D list representing game board
    :param current_player: str, A sign of player 'x' or '0'
    :param winning_lines: list[list[tuple]], A list of winning lines represented with coordinates
    :param cell_priority: list[list[tuple[int, float]]], A 2D list where each cell is priority tuple
    :param move: tuple[int, int], A move on board represented with tuple,
    at the start of the game is None
    :param alpha: float, A lower bound of grading, at the start of the game is float('inf')
    :param beta: float, An upper bound of grading, at the start of the game is float('inf')
    :param depth: int, A counter to make wins with less number of turns priority
    or make losing as long as possible

    :return: int, A grade of ideal played game
    """

    if check_winner(board, winninng_lines, move):
        return -(win_score - depth)

    legal_moves = get_move_orbits(board, is_invariant(board))

    if not legal_moves:
        return 0

    legal_moves.sort(key=lambda pos: cell_priority[pos[0]][pos[1]], reverse=True)

    best_grade = float('-inf')
    depth += 1

    next_player = 'x' if current_player == '0' else '0'

    for next_move in legal_moves:
        if alpha >= beta:
            break

        row, col = next_move

        board[row][col] = current_player

        grade = -negamax(board,
                    next_player,
                    winninng_lines,
                    cell_priority,
                    next_move,
                    -beta,
                    -alpha,
                    depth)

        board[row][col] = ''

        alpha = max(alpha, grade)
        best_grade = max(best_grade, grade)

    return best_grade


if __name__ == '__main__':
    import doctest
    print(doctest.testmod())
