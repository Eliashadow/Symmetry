'''
Bot logic module
'''

import time 

from copy import deepcopy

from config import (
    DIRECTIONS,
    X,
    O,
    EMPTY,
)

from permutations import (
    to_flat)

from canonical import canonical_form

from symmetry_group import symmetry_group


def is_invariant(board: list[list],
                 valid_symmetries:list[list]
                 ) -> list[list[int]]:
    '''
    Finds all board symmetries under which the current board state remains unchanged

    :param board: list[list], A 2D list representing game board
    :param numbered_board: list[list], A 2D list with numbered cells

    :return: list[list[int]] A list of flat index permutations

    >>> board = [['0', 'x', '', '0'], ['0', 'x', '', '0'], ['', '', '', '0'], ['0', 'x', 'x', '0']]
    >>> valid_symmetries = symmetry_group(4, 4, False)
    >>> len(is_invariant(board, valid_symmetries)) in (1, 2, 4, 8)
    True
    >>> is_invariant(board, valid_symmetries)
    [[0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15]]
    >>> board = [['x', '', 'x'], ['', '0', ''], ['x', '', 'x']]
    >>> valid_symmetries = symmetry_group(3, 3, False)
    >>> len(is_invariant(board, valid_symmetries))
    8
    '''

    if not board or not board[0]:
        return  []

    flat = to_flat(board)
    length = len(flat)

    return [perm for perm in valid_symmetries
            if all(flat[i] == flat[perm[i]] for i in range(length))]


def get_move_orbits(board:list[list],
                    stablizer_list:list[tuple[list, str]]) -> list[tuple[int, int]]:
    '''
    Divides available empty cells into orbits and returns unique moves
    
    :param board: list[list], A 2D list representing game board
    :param stablizer_list: list[tuple[list, str]], A list of board's invariant symmetries
    
    :return: list[tuple[int, int]], A list of unique represantation for each distinct orbit

    >>> board = [['', '', '', ''], ['', '', '', ''], ['', '', '', ''], ['', '', '', '']]
    >>> valid_symmetries = symmetry_group(4, 4, False)
    >>> len(get_move_orbits(board, is_invariant(board, valid_symmetries)))
    3
    '''

    n = len(board[0])
    flat = to_flat(board)
    visited = set()
    unique_moves = []

    for i, cell in enumerate(flat):
        if i in visited or cell != EMPTY:
            continue

        unique_moves.append((i//n, i%n))
        visited.add(i)

        for perm in stablizer_list:
            visited.add(perm[i])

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


def build_lines_by_cell(m:int,
                        n: int,
                        winning_lines: list[list[tuple[int, int]]]
                    )-> dict[tuple[int, int], list[list[tuple[int, int]]]]:
    """
    Builds dict for each cell with winning lines

    :param m: int, A number of rows
    :param n: int, A number of columns
    :param winning_lines: list[list[tuple[int, int]]], A list of list with winning lines

    :return dict[tuple[int, int], list[list[tuple[int, int]]]]:
    A dict for each cell and their winning lines

    """
    cell_lines = {(row, column): [] for row in range(m) for column in range(n)}
    for line in winning_lines:
        for cell in line:
            cell_lines[cell].append(line)

    return cell_lines


def check_win(board: list[list],
                cell_lines: dict[tuple[int, int], list[list[tuple[int, int]]]],
                move: tuple[int, int] = None) -> bool:
    '''
    Checks if there is a winner after move return True for win

    :param board: list[list], A 2D list representing game board
    :param cell_lines: dict[tuple[int, int], list[list[tuple[int, int]]]],
    A dict for each cell and their winning lines
    :param move: tuple[int, int], A move on board represented with tuple,
    at the start of the game is None

    :return: bool, True for win, otherwise False
    
    >>> winning_lines = [\
    [(0, 0), (0, 1), (0, 2)], [(1, 0), (1, 1), (1, 2)], [(2, 0), (2, 1), (2, 2)],\
    [(0, 0), (1, 0), (2, 0)], [(0, 1), (1, 1), (2, 1)], [(0, 2), (1, 2), (2, 2)],\
    [(0, 0), (1, 1), (2, 2)], [(0, 2), (1, 1), (2, 0)],]
    >>> board = [['x', 'x', 'x'], ['', '0', ''], ['x', '', 'x']]
    >>> move = (0, 1)
    >>> cell_lines = build_lines_by_cell(len(board), len(board[0]), winning_lines)
    >>> check_win(board, cell_lines, move)
    True
    '''
    if not move:
        return False

    row, col = move
    symbol = board[row][col]
    if board[row][col] == EMPTY:
        return False

    if any(
        all(board[row][col] == symbol for row, col in line)
        for line in cell_lines[move]):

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
    flat = [cell if cell else '.' for cell in to_flat(board)]
    canon_board = canonical_form(flat, valid_symmetries)
    return ''.join(canon_board) + current_player


def small_negamax(board:list[list],
            win_score: int,
            current_player:str,
            cell_lines:dict[tuple[int, int], list[list[tuple[int, int]]]],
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
    Only for small board gives. Returns THE best result.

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
    >>> valid_symmetries = symmetry_group(3, 3, False)
    >>> stabilizers = is_invariant(board, valid_symmetries)
    >>> unique_moves = get_move_orbits(board, stabilizers)
    >>> cell_lines = build_lines_by_cell(3, 3, winning_lines)
    >>> priorities = get_cell_priority(3, 3, winning_lines)
    >>> unique_moves.sort(key=lambda pos: priorities[pos[0]][pos[1]], reverse=True)
    >>> midgame_board = [['x', 'x', ''],['0', '0', ''],['', '', '']]
    >>> cache_table = {} 
    >>> cell = build_lines_by_cell(len(board), len(board[0]), winning_lines)
    >>> small_negamax(midgame_board, win_score, 'x', cell_lines,\
    priorities, valid_symmetries, cache_table)
    18
    """

    if check_win(board, cell_lines, move):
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

        grade  = -small_negamax(board,
                    win_score,
                    next_player,
                    cell_lines,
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


def get_move_candidates(board:list[list[str]],
                        torus: bool = False,
                        radius:int = 2) -> list[tuple[int, int]]:
    """
    Get moves within radius of already placed symbol

    :param board: list[list], A 2D list representing game board
    :param torus: bool, If false default else for torus
    :param radius: int, If None 2 else radius

    :return list[tuple[int, int]]: A list of shorten moves within two cells of already places symbol

    >>> empty_board = [['' for _ in range(5)] for _ in range(5)]
    >>> get_move_candidates(empty_board)
    [(2, 2)]
    >>> board = [['' for _ in range(5)] for _ in range(5)]
    >>> board[0][0] = 'x'
    >>> sorted(get_move_candidates(board, torus=False, radius=1))
    [(0, 1), (1, 0), (1, 1)]
    >>> sorted(get_move_candidates(board, torus=True, radius=1))
    [(0, 1), (0, 4), (1, 0), (1, 1), (1, 4), (4, 0), (4, 1), (4, 4)]
    """

    m, n = len(board), len(board[0])

    placed = [
        (row, column)
        for row in range(m)
        for column in range(n)
        if board[row][column] != EMPTY
    ]

    if not placed:
        return [(m//2, n//2)]


    candidates = set()
    for r, c in placed:
        for dir_r in range(-radius, radius+1):
            for dir_c in range(-radius, radius+1):
                corr_r, corr_c = r + dir_r, c + dir_c
                if torus:
                    corr_r %= m
                    corr_c %= n
                elif not (0 <= corr_r < m and 0 <= corr_c < n):
                    continue

                if board[corr_r][corr_c] == EMPTY:
                    candidates.add((corr_r, corr_c))

    return list(candidates)


def evaluate_board(board:list[list],
                winning_lines: list[list[tuple[int, int]]],
                current_player:str) -> int:
    """
    Evaluation of unblocked winning lines for depth-limited search

    :param board: list[list], A 2D list representing game board
    :param winning_lines: list[list[tuple]], A list of winning lines represented with coordinates
    :param current_player: str, A sign of player 'x' or '0'

    :return int: A grade of board

    >>> winning_lines = get_winning_lines(3, 3, 3, False)
    >>> board = [['x', 'x', ''], ['0', '', ''], ['', '', '']]
    >>> evaluate_board(board, winning_lines, 'x')
    110
    >>> evaluate_board(board, winning_lines, '0')
    -110
    """

    next_player = X if current_player == O else O
    grade = 0

    for line in winning_lines:
        curr_counter = 0
        next_counter = 0
        for row, column in line:
            cell = board[row][column]
            if cell == current_player:
                curr_counter += 1
            elif cell == next_player:
                next_counter += 1

        if curr_counter > 0 and next_counter == 0:
            grade += 10 ** curr_counter
        elif next_counter > 0 and curr_counter == 0:
            grade -= 10 ** next_counter

    return grade


def big_negamax(board:list[list],
            win_score: int,
            current_player:str,
            winning_lines: list[list[tuple[int, int]]],
            cell_lines:dict[tuple[int, int], list[list[tuple[int, int]]]],
            cell_priority:list[tuple],
            valid_symmetries:list[tuple[list, str]],
            cache_table:dict[str, tuple[int, str]],
            move:tuple=None,
            alpha:float=float('-inf'),
            beta:float=float('inf'),
            depth:int = 0,
            max_depth:int = 6,
            torus:bool = False,
            pieces_counter: int= 0) -> int:
    """
    Alpha-beta cutting with cache table two scenario end of the game and recursive
    Alpha-beta cuttig allows to shorten the game tree destroying not optimal variation
    For boards that have bigger than 16 cells. Returns just good move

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

    :return: int, A grade of good played game

    >>> winning_lines = get_winning_lines(5, 5, 4, False)
    >>> cell_lines = build_lines_by_cell(5, 5, winning_lines)
    >>> priorities = get_cell_priority(5, 5, winning_lines)
    >>> valid_symmetries = symmetry_group(5, 5, False)
    >>> midgame_board = [
    ...     ['x', 'x', 'x', '', ''],
    ...     ['0', '0', '0', '', ''],
    ...     ['', '', '', '', ''],
    ...     ['', '', '', '', ''],
    ...     ['', '', '', '', ''],
    ... ]
    >>> win_score = 5 * 5 * 1000
    >>> cache_table = {}
    >>> big_negamax(
    ...     midgame_board, win_score, 'x', winning_lines,
    ...     cell_lines, priorities, valid_symmetries, cache_table,
    ...     max_depth=2, pieces_counter=6
    ... )
    24999
    """

    if check_win(board, cell_lines, move):
        return -(win_score - depth)

    if depth >= max_depth:
        return evaluate_board(board, winning_lines, current_player)

    remaining = max_depth - depth

    if pieces_counter < 3:
        canon = cannonizer(board, valid_symmetries, current_player)
    else:
        canon = ''.join(cell if cell else '.' for cell in to_flat(board)) + current_player

    end_threshhold = win_score // 2

    if canon in cache_table:
        cache_grade, flag, cached_remaining = cache_table[canon]
        if cached_remaining >= remaining:
            if cache_grade > end_threshhold:
                cache_grade -= depth
            elif cache_grade < -end_threshhold:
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

    if pieces_counter < 3:
        stabilizer_list = is_invariant(board, valid_symmetries)
        legal_moves = get_move_orbits(board, stabilizer_list)
    else:
        legal_moves = get_move_candidates(board, torus)

    if not legal_moves:
        return 0

    legal_moves.sort(key=lambda pos: cell_priority[pos[0]][pos[1]], reverse=True)
    best_grade = float('-inf')
    next_player = X if current_player == O else O

    for next_move in legal_moves:
        row, col = next_move

        board[row][col] = current_player

        grade  = -big_negamax(board,
                    win_score,
                    next_player,
                    winning_lines,
                    cell_lines,
                    cell_priority,
                    valid_symmetries,
                    cache_table,
                    next_move,
                    -beta,
                    -alpha,
                    depth+1,
                    max_depth,
                    torus,
                    pieces_counter+1)

        board[row][col] = EMPTY

        alpha = max(alpha, grade)
        best_grade = max(best_grade, grade)

        if alpha >= beta:
            break

    copy_grade = best_grade

    if copy_grade > end_threshhold:
        copy_grade += depth
    elif copy_grade < -end_threshhold:
        copy_grade -= depth

    if s_alpha >= best_grade:
        flag = 'UPPERBOUND'
    elif best_grade >= beta:
        flag = 'LOWERBOUND'
    else:
        flag = 'EXACT'

    cache_table[canon] = (copy_grade, flag, remaining)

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
    :param torus: bool, If false default else for torus

    :return: list[tuple], A result of called winning_lines
    """

    if torus:
        return winning_lines_torus(m, n, k)

    return winning_lines_basic(m, n, k)


def get_small_bot_move(board:list[list],
            bot_symbol:str,
            cache_table:dict[str, tuple[int, str]],
            valid_symmetries:list[list],
            cell_lines:dict[tuple[int, int], list[list[tuple[int, int]]]],
            cell_priority:list[list[tuple[int, float]]]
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

    legal_moves.sort(key=lambda pos: cell_priority[pos[0]][pos[1]], reverse=True)

    best_grade = float('-inf')
    alpha = float('-inf')
    beta = float('inf')
    best_move = None

    player_symbol = X if bot_symbol == O else O
    for move in legal_moves:
        r, c = move
        board[r][c] = bot_symbol

        grade = -small_negamax(board,
                win_score,
                player_symbol,
                cell_lines,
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


def get_big_bot_move(board:list[list],
            bot_symbol:str,
            valid_symmetries:list[list],
            winning_lines,
            cell_lines:dict[tuple[int, int], list[list[tuple[int, int]]]],
            cell_priority:list[list[tuple[int, float]]],
            torus:bool,
            time_limit:float=1.5,
            max_depth:int = 6
            ) -> tuple[int, int]:
    """
    Handler of exectution of big negamax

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

    win_score = n * m * 1000
    flatten_board = to_flat(board)
    pieces_counter = flatten_board.count(X) + flatten_board.count(O)

    if pieces_counter < 3:
        stabilizer_list = is_invariant(board, valid_symmetries)
        legal_moves = get_move_orbits(board, stabilizer_list)
    else:
        legal_moves = get_move_candidates(board, torus)

    if not legal_moves:
        return None

    if len(legal_moves) == 1:
        return legal_moves[0]

    legal_moves.sort(key=lambda pos: cell_priority[pos[0]][pos[1]], reverse=True)
    player_symbol = X if bot_symbol == O else O

    for move in legal_moves:
        row, column = move
        board[row][column] = bot_symbol
        if check_win(board, cell_lines, move):
            board[row][column] = EMPTY
            return move
        board[row][column] = EMPTY

    for move in legal_moves:
        row, column = move
        board[row][column] = player_symbol
        if check_win(board, cell_lines, move):
            board[row][column] = EMPTY
            return move
        board[row][column] = EMPTY

    start_time = time.perf_counter()
    best_move = legal_moves[0]

    for limit in range(1, max_depth+1):
        if time.perf_counter() - start_time >= time_limit:
            break

        current = best_move
        best_grade = float('-inf')
        alpha = float('-inf')
        beta = float('inf')

        cache_table = {}
        sort = [best_move] + [move for move in legal_moves if move != best_move]

        for move in sort:
            if time.perf_counter() - start_time >= time_limit:
                return best_move
            r, c = move
            board[r][c] = bot_symbol

            grade = -big_negamax(board,
                    win_score,
                    player_symbol,
                    winning_lines,
                    cell_lines,
                    cell_priority,
                    valid_symmetries,
                    cache_table,
                    move=move,
                    alpha=-beta,
                    beta=-alpha,
                    depth=1,
                    max_depth=limit,
                    torus=torus,
                    pieces_counter=pieces_counter + 1
                    )

            board[r][c] = EMPTY

            if best_grade < grade:
                best_grade = grade
                current = move
            alpha = max(alpha, grade)

        best_move = current
        if best_grade >= win_score - limit:
            break

    return best_move


def get_bot_move(
    board: list[list],
    bot_symbol: str,
    cache_table: dict,
    valid_symmetries: list[list[int]],
    cell_lines: dict,
    cell_priority,
    winning_lines: list[list[tuple[int, int]]],
    torus: bool = False,
) -> tuple[int, int] | None:
    """
    Handler of getting move from bot on different sizes of boards 
    """
    m, n = len(board), len(board[0])

    if m * n <= 16:
        return get_small_bot_move(
            board, bot_symbol, cache_table, valid_symmetries, cell_lines, cell_priority
        )

    return get_big_bot_move(
        board, bot_symbol, valid_symmetries, winning_lines, cell_lines, cell_priority, torus=torus,
    )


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

    if check_win(board, cell_lines, move):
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
    winning_lines = get_winning_lines(m, n, k, torus)
    valid_symmetries = symmetry_group(m, n, torus)
    cell_priority = get_cell_priority(m, n, winning_lines)
    cell_lines = build_lines_by_cell(m, n, winning_lines)
    cache_table = {}

    naive = naive_negamax(deepcopy(board),
                  win_score,
                  player,
                  cell_lines)

    algo = small_negamax(deepcopy(board),
                   win_score,
                   player,
                   cell_lines,
                   cell_priority,
                   valid_symmetries,
                   cache_table,
    )

    assert naive == algo, f"Score mismatch: {algo} != {naive}"

    bot_move = get_small_bot_move(deepcopy(board),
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

if __name__ == '__main__':
    import doctest
    print(doctest.testmod())
