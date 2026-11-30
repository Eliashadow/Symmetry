# $m \times n \times k$ Game Engine & Symmetry-Pruned Negamax Solver

A Python engine for generalized $m \times n \times k$ grid games (Tic-Tac-Toe, Gomoku, and wrap-around Torus variants). It combines dihedral symmetry orbit reduction, canonical transposition table caching, heuristic move ordering, and alpha-beta Negamax search to evaluate board positions.

## Overview

1. **Board Validation & Rules:** Validate user grid parameters ($m \times n$, win length $k$, standard vs. torus topology), generate winning lines, and detect terminal game states (`x_wins`, `o_wins`, `draw`, `ongoing`, `invalid`).
2. **Board Transformations:** Apply matrix transpositions, reflections, and rotations while preserving board dimensions.
3. **Symmetry & Orbit Reduction:** Detect board stabilizer symmetries and group equivalent empty cells into orbits so only one representative move per orbit is searched.
4. **Canonical Transposition Table:** Map symmetric positions to a single canonical string key (`cannonizer`) to reuse alpha-beta bounds across transposed branches.
5. **Heuristic Move Ordering & Search:** Prioritize candidate cells by winning-line coverage and center proximity, then evaluate game trees via Negamax.

## Constants

* `DIRECTIONS = [(0, 1), (1, 0), (1, 1), (1, -1)]` — Step vectors for horizontal, vertical, main-diagonal, and anti-diagonal line scans.
* `X = 'x'`, `O = '0'`, `EMPTY = ''` — Cell marker constants.

## API Reference

### Validation & Game State

| Function | Signature | Description |
| :--- | :--- | :--- |
| `input_validation` | `(m: int \| str, n: int \| str, k: int \| str, board_type: str) -> tuple[bool, str \| tuple[int, int, int, str]]` | Validates and normalizes grid dimensions, win length `k`, and topology (`'board'` or `'torus'`). |
| `winning_lines_basic` | `(m: int, n: int, k: int) -> list[list[tuple[int, int]]]` | Generates all winning coordinate lines of length `k` on a flat $m \times n$ board. |
| `winning_lines_torus` | `(m: int, n: int, k: int) -> list[list[tuple[int, int]]]` | Generates all deduplicated winning coordinate lines of length `k` with wrap-around edges. |
| `get_winning_lines` | `(m: int, n: int, k: int, torus: bool) -> list[list[tuple[int, int]]]` | Dispatches winning-line generation for standard or torus boards. |
| `has_line` | `(board: list[list[str]], lines: list[list[tuple[int, int]]], symbol: str) -> bool` | Checks whether `symbol` completely fills any line in `lines`. |
| `check_game` | `(board: list[list[str]], lines: list[list[tuple[int, int]]]) -> str` | Returns `'invalid'`, `'x_wins'`, `'o_wins'`, `'draw'`, or `'ongoing'`. |
| `check_win` | `(board: list[list], winning_lines: list[list[tuple]], move: tuple[int, int] = None) -> bool` | Fast incremental win check inspecting only lines passing through `move`. |

### Board Transformations & Symmetries

| Function | Signature | Description |
| :--- | :--- | :--- |
| `transpose` | `(board: list[list]) -> list[list] \| None` | Reflects an $m \times n$ board over its main diagonal, returning an $n \times m$ matrix. |
| `flip` | `(board: list[list], h_axis: bool = False, v_axis: bool = False) -> list[list] \| None` | Reflects the board across the horizontal axis (`h_axis=True`) and/or vertical axis (`v_axis=True`). |
| `create_numbered_board` | `(board: list[list]) -> list[list]` | Generates an $m \times n$ grid numbered `0` to `m * n - 1` to track cell coordinate mappings. |
| `permutation` | `(board: list[list]) -> list[tuple[list, str]] \| None` | Generates up to 8 dihedral transformations (`'0'`, `'90'`, `'180'`, `'270'`, `'v'`, `'h'`, `'d1'`, `'d2'`) matching the original dimensions. |
| `is_invariant` | `(board: list[list], valid_symmetries: list[list]) -> list[tuple[list, str]] \| None` | Returns all `(numbered_board, label)` symmetries under which `board` remains unchanged (group sizes `1`, `2`, `4`, or `8`). |
| `get_move_orbits` | `(board: list[list], stablizer_list: list[tuple[list, str]]) -> list[tuple[int, int]]` | Partitions empty cells into symmetry orbits and returns one representative `(row, col)` move per orbit. |
| `cannonizer` | `(board: list[list], valid_symmetries: list[list], current_player: str) -> str` | Produces a canonical string key across all symmetric orientations for transposition table caching. |

### Scoring & Search

| Function | Signature | Description |
| :--- | :--- | :--- |
| `get_cell_priority` | `(m: int, n: int, winning_lines: list[list[tuple[int, int]]]) -> list[list[tuple[int, float]]]` | Scores each cell with `(winning_line_count, -distance_to_center)` for move ordering. |
| `negamax` | `(board, win_score, current_player, winninng_lines, cell_priority, valid_symmetries, cache_table, move=None, alpha=-inf, beta=inf, depth=0) -> int` | Recursively evaluates the game tree using alpha-beta pruning, orbit reduction, and transposition table bounds. |
| `initializator_negamax` | `(board: list[list], k: int, current_player: str, torus: bool = False) -> int` | Sets up symmetries, winning lines, priorities, and cache, then runs `negamax`. |

## Usage Example

```python
from bot import (
    get_winning_lines,
    initializator_negamax,
)
from interface import (
    input_validation,
    check_game,
)
# 1. Validate game parameters (3x3 torus board, 3-in-a-row to win)
ok, config = input_validation(3, 3, 3, 'torus')
if ok:
    m, n, k, board_type = config
    torus = board_type == 'torus'
    lines = get_winning_lines(m, n, k, torus)

    board = [
        ['x', '0', ''],
        ['', 'x', ''],
        ['', '', ''],
    ]

    # 2. Verify game is still active before running search
    if check_game(board, lines) == 'ongoing':
        score = initializator_negamax(board, k, current_player='0', torus=torus)
        print(f"Position score for '0': {score}")
```

## Running Tests

Run the built-in `doctest` suite from the command line:

```bash
python main.py
```