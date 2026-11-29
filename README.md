# Board Symmetry & Move Optimization

A lightweight Python utility module for $m \times n$ grid-based board games (such as Tic-Tac-Toe, Gomoku, and Connect-style games). It reduces game-tree search branching by identifying board symmetries, grouping equivalent moves into orbits, ordering moves heuristically, and evaluating positions via Negamax with alpha-beta pruning.

## Overview

In grid-based search algorithms, many board positions are rotations or reflections of one another. This module provides tools to:

1. **Transform Boards:** Apply matrix transpositions, reflections, and rotations while respecting board dimensions.
2. **Detect Board Invariance:** Find the stabilizer symmetries (rotations and flips) under which a board state remains identical.
3. **Prune Symmetric Moves:** Partition empty cells into equivalence classes (*orbits*) so only one representative move per orbit needs to be evaluated.
4. **Score Cell Priority:** Rank board coordinates by winning-line coverage and center proximity to guide move ordering.
5. **Evaluate Game Trees:** Check terminal winning states and compute optimal minimax scores using Negamax with alpha-beta pruning.

## Constants

* `win_score = 100` — Base terminal score for a winning board state (adjusted by `depth` so faster wins score higher).

## API Reference

### Board Transformations

| Function | Signature | Description |
| :--- | :--- | :--- |
| `transpose` | `(board: list[list]) -> list[list] \| None` | Reflects an $m \times n$ board over its main diagonal, returning an $n \times m$ matrix. |
| `flip` | `(board: list[list], h_axis: bool = False, v_axis: bool = False) -> list[list] \| None` | Reflects the board across the horizontal axis (`h_axis=True`, vertical flip) and/or vertical axis (`v_axis=True`, horizontal flip). |
| `create_numbered_board` | `(board: list[list]) -> list[list]` | Generates an $m \times n$ grid filled sequentially with integers from `0` to `m * n - 1` to track cell coordinate mappings. |

### Symmetry & Orbit Reduction

| Function | Signature | Description |
| :--- | :--- | :--- |
| `permutation` | `(board: list[list]) -> list[tuple[list, str]] \| None` | Generates up to 8 dihedral transformations (`'0'`, `'90'`, `'180'`, `'270'`, `'v'`, `'h'`, `'d1'`, `'d2'`) that preserve the original $m \times n$ dimensions and filters out duplicate layouts. |
| `is_invariant` | `(board: list[list]) -> list[tuple[list, str]] \| None` | Returns all `(numbered_board, label)` symmetries under which `board` remains unchanged (valid stabilizer group sizes: `1`, `2`, `4`, or `8`). |
| `get_move_orbits` | `(board: list[list], stablizer_list: list[tuple[list, str]]) -> list[tuple[int, int]]` | Groups empty (`''`) cells into symmetry orbits using `stablizer_list` and returns one unique `(row, col)` move per orbit. |

#### Transformation Labels

* `'0'` — Identity (0° rotation)
* `'90'` — 90° clockwise rotation
* `'180'` — 180° rotation
* `'270'` — 270° clockwise rotation
* `'v'` — Vertical flip (reflection across horizontal axis)
* `'h'` — Horizontal flip (reflection across vertical axis)
* `'d1'` — Main diagonal reflection (transpose)
* `'d2'` — Anti-diagonal reflection

### Heuristic Scoring

| Function | Signature | Description |
| :--- | :--- | :--- |
| `get_cell_priority` | `(m: int, n: int, winning_lines: list[list[tuple[int, int]]]) -> list[list[tuple[int, float]]]` | Returns an $m \times n$ grid of `(winning_line_count, -distance_to_center)` tuples for sorting candidate moves. |

### Game Evaluation & Search

| Function | Signature | Description |
| :--- | :--- | :--- |
| `check_winner` | `(board: list[list], winning_lines: list[list[tuple[int, int]]], move: tuple[int, int] \| None = None) -> bool` | Checks only the winning lines passing through `move` and returns `True` if all cells match the moved player's marker. |
| `negamax` | `(board: list[list], current_player: str, winning_lines: list[list[tuple[int, int]]], cell_priority: list[list[tuple[int, float]]], move: tuple[int, int] \| None = None, alpha: float = float('-inf'), beta: float = float('inf'), depth: int = 0) -> int` | Recursively evaluates the game tree using Negamax with alpha-beta pruning, symmetry orbit filtering, and priority-based move ordering. |

## Usage Example

```python
from main import (
    is_invariant,
    get_move_orbits,
    get_cell_priority,
    check_winner,
    negamax,
)

# 1. Initialize an empty 3x3 board and define winning lines
board = [['' for _ in range(3)] for _ in range(3)]
winning_lines = [
    [(0, 0), (0, 1), (0, 2)], [(1, 0), (1, 1), (1, 2)], [(2, 0), (2, 1), (2, 2)],
    [(0, 0), (1, 0), (2, 0)], [(0, 1), (1, 1), (2, 1)], [(0, 2), (1, 2), (2, 2)],
    [(0, 0), (1, 1), (2, 2)], [(0, 2), (1, 1), (2, 0)],
]

# 2. Find invariant symmetries (all 8 symmetries hold on an empty square board)
stabilizers = is_invariant(board)

# 3. Reduce 9 empty cells down to 3 unique move orbits (corner, edge, center)
unique_moves = get_move_orbits(board, stabilizers)
print(unique_moves)  # [(0, 0), (0, 1), (1, 1)]

# 4. Compute cell priorities and sort candidate moves
priorities = get_cell_priority(3, 3, winning_lines)
unique_moves.sort(key=lambda pos: priorities[pos[0]][pos[1]], reverse=True)

# 5. Evaluate an active position with Negamax
midgame_board = [
    ['x', 'x', ''],
    ['0', '0', ''],
    ['', '', ''],
]
score = negamax(midgame_board, 'x', winning_lines, priorities)
print(score)  # 99 (forced win in 1 ply)
```

## Running Tests

The module uses Python's built-in `doctest` framework. Run the test suite directly from the command line:

```bash
python main.py
```