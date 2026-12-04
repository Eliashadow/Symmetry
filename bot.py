'''
Bot logic module
'''

from copy import deepcopy

from config import (
    DIRECTIONS,
    X,
    O,
    EMPTY,
)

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
            if all(perm != item[0] for item in correct_permutations):
                correct_permutations.append((perm, name))

    return correct_permutations


def is_invariant(board: list[list],
                 valid_symmetries:list[list]
                 ) -> list[tuple[list, str]] | None:
    '''
    Finds all board symmetries under which the current board state remains unchanged

    :param board: list[list], A 2D list representing game board
    :param numbered_board: list[list], A 2D list with numbered cells

    :return: list[tuple[list, str]] | None, A list of tuples with numbered boards
    and names of position and leave the board unchanged or None if the board is empty or invalid


    >>> board = [['0', 'x', '', '0'], ['0', 'x', '', '0'], ['', '', '', '0'], ['0', 'x', 'x', '0']]
    >>> valid_symmetries = permutation(create_numbered_board(board))
    >>> len(is_invariant(board, valid_symmetries)) in (1, 2, 4, 8)
    True
    >>> is_invariant(board, valid_symmetries)
    [([[0, 1, 2, 3], [4, 5, 6, 7], [8, 9, 10, 11], [12, 13, 14, 15]], '0')]
    >>> board = [['x', '', 'x'], ['', '0', ''], ['x', '', 'x']]
    >>> valid_symmetries = permutation(create_numbered_board(board))
    >>> len(is_invariant(board, valid_symmetries))
    8
    '''

    if not board or not board[0]:
        return None

    m, n = len(board), len(board[0])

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
    >>> valid_symmetries = permutation(create_numbered_board(board))
    >>> len(get_move_orbits(board, is_invariant(board, valid_symmetries)))
    3
    '''
    m, n = len(board), len(board[0])
    visited = set()
    unique_moves = []

    for row in range(m):
        for col in range(n):
            if (row, col) in visited or board[row][col] != EMPTY:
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
            row_priority.append((win_in_line[row][col], -distance))

        priorities.append(row_priority)

    return priorities


def check_win(board: list[list],
                winning_lines: list[list[tuple]],
                move: tuple[int, int] = None) -> bool:
    '''
    Checks if there is a winner after move return True for win

    :param board: list[list], A 2D list representing game board
    :param winning_lines: list[list[tuple]], A list of winning lines represented with coordinates
    :param move: tuple[int, int], A move on board represented with tuple,
    at the start of the game is None

    :return: bool, True for win, otherwise False
    
    >>> winning_lines = [\
    [(0, 0), (0, 1), (0, 2)], [(1, 0), (1, 1), (1, 2)], [(2, 0), (2, 1), (2, 2)],\
    [(0, 0), (1, 0), (2, 0)], [(0, 1), (1, 1), (2, 1)], [(0, 2), (1, 2), (2, 2)],\
    [(0, 0), (1, 1), (2, 2)], [(0, 2), (1, 1), (2, 0)],]
    >>> board = [['x', 'x', 'x'], ['', '0', ''], ['x', '', 'x']]
    >>> move = (0, 1)
    >>> check_win(board, winning_lines, move)
    True
    '''
    if not move:
        return False


    sorted_wins = []
    for line in winning_lines:
        if move in line:
            sorted_wins.append(line)

    row, col = move
    if board[row][col] == EMPTY:
        return False

    if any(
        all(board[row][col] == board[win_row][win_col] for win_row, win_col in line)
        for line in sorted_wins):

        return True

    return False


def cannonizer(board:list[list], valid_symmetries:list[list], current_player:str) -> str:
    """
    Finds canon postion for given board

    :param board: list[list], A 2D list representing game board
    :param valid_symmetries: list[list], A list of tuples with transformed board
    and names of symmetries

    :return: str, A canon postion on a board represented with string
    """
    m, n = len(board), len(board[0])

    str_boards = []
    for num_board, _ in valid_symmetries:
        str_board = ''
        for i in range(m):
            for j in range(n):
                pos_num = num_board[i][j]
                orig_row = pos_num // n
                orig_col = pos_num % n
                cell = board[orig_row][orig_col]
                str_board += cell if cell else '.'

        str_boards.append(str_board)

    return min(str_boards) + current_player


def negamax(board:list[list],
            win_score: int,
            current_player:str,
            winninng_lines:list[list[tuple]],
            cell_priority:list[tuple],
            valid_symmetries:list[tuple[list, str]],
            cache_table:dict[str, tuple[int, str]],
            move:tuple=None,
            alpha:float=float('-inf'),
            beta:float=float('inf'),
            depth:int = 0) -> int:
    """
    Alpha-beta cutting with cache table two scenario end of the game and recursive
    Alpha-beta cuttig allows to shorten the game tree destroying not optimal variation

    :param board: list[list], A 2D list representing game board
    :param win_score, int, A max grade for turn
    :param current_player: str, A sign of player 'x' or '0'
    :param winning_lines: list[list[tuple]], A list of winning lines represented with coordinates
    :param cell_priority: list[list[tuple[int, float]]], A 2D list where each cell is priority tuple
    :param valid_symmetries: list[list], A list of lists with transformed board
    :param cache_table: dict[str, tuple[int, str]], A dict with canon positon as key
    and tuple of limit and grade as value
    :param move: tuple[int, int], A move on board represented with tuple,
    at the start of the game is None
    :param alpha: float, A lower bound of grading, at the start of the game is float('-inf')
    :param beta: float, An upper bound of grading, at the start of the game is float('inf')
    :param depth: int, A counter to make wins with less number of turns priority
    or make losing as long as possible

    :return: int, A grade of ideal played game

    >>> board = [['' for _ in range(3)] for _ in range(3)]
    >>> win_score = len(board) * len(board[0]) + 10
    >>> winning_lines = [\
    [(0, 0), (0, 1), (0, 2)], [(1, 0), (1, 1), (1, 2)], [(2, 0), (2, 1), (2, 2)],\
    [(0, 0), (1, 0), (2, 0)], [(0, 1), (1, 1), (2, 1)], [(0, 2), (1, 2), (2, 2)],\
    [(0, 0), (1, 1), (2, 2)], [(0, 2), (1, 1), (2, 0)]]
    >>> valid_symmetries = permutation(create_numbered_board(board))
    >>> stabilizers = is_invariant(board, valid_symmetries)
    >>> unique_moves = get_move_orbits(board, stabilizers)
    >>> priorities = get_cell_priority(3, 3, winning_lines)
    >>> unique_moves.sort(key=lambda pos: priorities[pos[0]][pos[1]], reverse=True)
    >>> midgame_board = [['x', 'x', ''],['0', '0', ''],['', '', '']]
    >>> cache_table = {} 
    >>> negamax(midgame_board, win_score, 'x', winning_lines,\
    priorities, valid_symmetries, cache_table)
    18
    """

    if check_win(board, winninng_lines, move):
        return -(win_score - depth)

    canon = cannonizer(board, valid_symmetries, current_player)

    if canon in cache_table:
        cache_grade, flag = cache_table[canon]

        if cache_grade > 0:
            cache_grade -= depth
        elif cache_grade < 0:
            cache_grade += depth

        if flag == 'UPPERBOUND':
            beta = min(beta, cache_grade)
        if flag == 'LOWERBOUND':
            alpha = max(alpha, cache_grade)
        if flag == 'EXACT':
            return cache_grade

        if alpha >= beta:
            return cache_grade

    s_alpha = alpha

    stabilizer_list = is_invariant(board, valid_symmetries)
    legal_moves = get_move_orbits(board, stabilizer_list)

    if not legal_moves:
        return 0

    legal_moves.sort(key=lambda pos: cell_priority[pos[0]][pos[1]], reverse=True)

    best_grade = float('-inf')

    next_player = X if current_player == O else O

    for next_move in legal_moves:
        row, col = next_move

        board[row][col] = current_player

        grade  = -negamax(board,
                    win_score,
                    next_player,
                    winninng_lines,
                    cell_priority,
                    valid_symmetries,
                    cache_table,
                    next_move,
                    -beta,
                    -alpha,
                    depth+1)

        board[row][col] = EMPTY

        alpha = max(alpha, grade)
        best_grade = max(best_grade, grade)

        if alpha >= beta:
            break

    copy_grade = best_grade

    if copy_grade > 0:
        copy_grade += depth
    elif copy_grade < 0:
        copy_grade -= depth


    if s_alpha >= best_grade:
        cache_table[canon] = (copy_grade, 'UPPERBOUND')
    elif best_grade >= beta:
        cache_table[canon] = (copy_grade, 'LOWERBOUND')
    else:
        cache_table[canon] = (copy_grade, 'EXACT')

    return best_grade


def winning_lines_basic(m:int, n:int, k:int) -> list[list[tuple[int, int]]]:
    '''
    Generation winning lines for default board m x n.

    Cell is setted with tuple (r, c): r - number of row(0, m-1),
    c - number of column (0, n-1). Rows goes from top to down,
    columns - from left to right. Cell is board[r][c].

    Direction - tuple (dr, dc):
        dr - how much row is changed in one step,
        dc - how much column is change in one step.

    Using DIRECTIONS:
        (0, 1)  - right:                 horizontal line
        (1, 0)  - down:                  vertical line
        (1, 1)  - diagonal right-down: main diagonal
        (1, -1) - diagonal left-down:  sub diagonal

    Scheme (X - start, digits - order of steps):

        right      down        right-down     left-down
        X 1 2       X           X               . . X
                    1             1             . 1 .
                    2               2           2 . .

    Opposite directions are not needed:
    they give same 

    Args:
        m: number of rows.
        n: number of columns.
        k: length of winning line.

    Returns:
        List of lines. Each line - list of k tuples (r, c).
        Example for 3x3, k=3: [(0, 0), (1, 1), (2, 2)].
    '''

    lines = []
    for r in range(m): #рядок з якого починаємо
        for c in range(n): #стовпець з якого починаємо
            for dr, dc in DIRECTIONS: #напрямок: зміна рядка і стовпця за 1 крок
                line = []
                valid = True
                for t in range(k): #номер кроку
                    rr = r + dr * t #рядок у якому ми опинились після кроку t
                    cc = c + dc * t #стовпець у якому ми опинились після кроку t
                    if rr < 0 or rr >= m or cc < 0 or cc >= n: #клітинка поза дошкою
                        valid = False
                        break
                    line.append((rr, cc))
                if valid and line not in lines:
                    lines.append(line)
    return lines


def winning_lines_torus(m:int, n:int, k:int) -> list[list[tuple[int, int]]]:
    '''
    Generates all winning lines for torus board m x n.

    Cell is setted with tuple (r, c): r - row (0, m-1),
    c - column (0, n-1). Directions (dr, dc) are the same.

    Coordinates on step t are counted with remainder of division:
        rr = (r + dr * t) % m
        cc = (c + dc * t) % n
    Remainder "returns" cell, which ended up out of bound,
    on other side of the board.
    Example for 3x3: column 3 becomes column 3 % 3 = 0.

    Same lines can start from diffrent cells.
    Example on 3x3 lines [(0,0),(0,1),(0,2)] і [(0,1),(0,2),(0,0)]
    are made with same cells. So cells in each line are sorted
    with method sorted, іn order to avoid duplicates.

    Args:
        m: number of rows.
        n: number of columns.
        k: length of winning line.

    Returns:
        List of lines without duplicates. Each line is sorted list
        with k tuples (r, c).
        Example for 3x3, k=3: [(0, 1), (1, 2), (2, 0)] - diagonal,
        which crosses bounds.
    '''
    lines = []
    for r in range(m): #рядок з якого починаємо
        for c in range(n): #стовпець з якого починаємо
            for dr, dc in DIRECTIONS: #напрямок: зміна рядка і стовпця за 1 крок
                line = []
                for t in range(k):
                    rr = (r + dr * t) % m # % повертає клітинку, яка вийшла за межі дошки на протилежний бік
                    cc = (c + dc * t) % n
                    line.append((rr, cc))
                line = sorted(line)
                if line not in lines:
                    lines.append(line)
    return lines


def get_winning_lines(m:int, n:int, k:int, torus:bool) -> list[tuple]:
    """
    Handles calling winning lines function universally for torus and default board

    :param m: int, A height of a board
    :param n: int, A width of a board
    :param k: int, A number of signs to win
    :param torus, bool, If false default else for torus

    :return: list[tuple], A result of called winning_lines
    """

    if torus:
        return winning_lines_torus(m, n, k)

    return winning_lines_basic(m, n, k)


def get_bot_move(board:list[list],
            bot_symbol:str,
            cache_table:dict[str, tuple[int, str]],
            valid_symmetries:list[list],
            winning_lines:list[list[tuple]]
            ) -> tuple[int, int]:
    """
    Handler of exectution of negamax

    :param board: list[list], A 2D list representing game board
    :param bot_symbol: str, A sign of bot 'x' or '0'
    :param cache_table: dict[str, tuple[int, str]], A dict with a key as string
    of smallest lexographical position and tuple as value
    with grade of the position and type of the grading 
    :param valid_symmetries: list[list], A list of lists with transformed board
    :param winning_lines: list[list[tuple]], A list of winning lines represented with coordinates

    :return: int, A result of negamax

    """
    m, n = len(board), len(board[0])

    win_score = n * m + 10

    stabilizer_list = is_invariant(board, valid_symmetries)
    legal_moves = get_move_orbits(board, stabilizer_list)

    if not legal_moves:
        return None

    cell_priority = get_cell_priority(m, n, winning_lines)
    legal_moves.sort(key=lambda pos: cell_priority[pos[0]][pos[1]], reverse=True)

    best_grade = float('-inf')
    alpha = float('-inf')
    beta = float('inf')
    best_move = None

    player_symbol = X if bot_symbol == O else O
    for move in legal_moves:
        r, c = move
        board[r][c] = bot_symbol

        grade = -negamax(board,
                win_score,
                player_symbol,
                winning_lines,
                cell_priority,
                valid_symmetries,
                cache_table,
                move=move,
                alpha=-beta,
                beta=-alpha,
                depth=1,
                )

        board[r][c] = EMPTY

        if best_grade < grade:
            best_grade = grade
            best_move = move

        alpha = max(alpha, grade)

    return best_move


def naive_negamax(board:list[list],
            win_score: int,
            current_player:str,
            winninng_lines:list[list[tuple]],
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

    if check_win(board, winninng_lines, move):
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
                    winninng_lines,
                    next_move,
                    depth+1)

        board[row][col] = EMPTY

        best_grade = max(best_grade, grade)

    return best_grade


def verify_bot(board:list[list],
            k: int,
            player:str,
            torus:bool = False) -> None:

    m, n = len(board), len(board[0])

    win_score = m * n + 10
    winning_lines = get_winning_lines(m, n, k, torus)
    valid_symmetries = permutation(create_numbered_board(board))
    cell_priority = get_cell_priority(m, n, winning_lines)
    cache_table = {}

    naive = naive_negamax(deepcopy(board),
                  win_score,
                  player,
                  winning_lines)

    algo = negamax(deepcopy(board),
                   win_score,
                   player,
                   winning_lines,
                   cell_priority,
                   valid_symmetries,
                   cache_table,
    )

    assert naive == algo, f"Score mismatch: {algo} != {naive}"

    bot_move = get_bot_move(deepcopy(board),
                            player,
                            cache_table,
                            valid_symmetries,
                            winning_lines)

    assert bot_move is not None, "Bot returned on not finished board"

    r, c = bot_move

    test_board = deepcopy(board)
    test_board[r][c] = player

    next_player = O if player == X else O

    score = -naive_negamax(test_board,
                           win_score,
                           next_player,
                           winning_lines,
                           bot_move,
                           1
                           )

    assert score == naive, f"Suboptimal move {bot_move}: {score} != {naive}"

if __name__ == '__main__':
    import doctest
    print(doctest.testmod())
