# $m \times n \times k$ Game Engine & Symmetry-Pruned Negamax Solver

A modular Python engine for generalized $m \times n \times k$ grid games (Tic-Tac-Toe, Gomoku, and wrap-around Torus variants). It combines dihedral symmetry orbit reduction, canonical transposition table caching, heuristic move ordering, and alpha-beta Negamax search.

## Project Structure

```text
.
├── main.py         # Entry point orchestrating validation, game-state checks, and AI evaluation
├── interface.py    # User input validation and terminal board-state detection
├── bot.py          # Symmetry transforms, orbit pruning, winning-line generators, and Negamax solver
└── README.md       # Project documentation
```

## Overview

1. **Input Validation & Game State (`interface.py`):** Normalize board dimensions ($m \times n$), win length $k$, and topology (`'board'` or `'torus'`), and verify whether a position is `'ongoing'`, `'x_wins'`, `'o_wins'`, `'draw'`, or `'invalid'`.
2. **Board Transformations & Symmetries (`bot.py`):** Apply dihedral transformations (`'0'`, `'90'`, `'180'`, `'270'`, `'v'`, `'h'`, `'d1'`, `'d2'`), detect stabilizer symmetries, and group empty cells into equivalence orbits.
3. **Canonical Transposition Table (`bot.py`):** Map symmetric orientations to a single canonical string key (`cannonizer`) to reuse alpha-beta search bounds.
4. **Heuristic Move Ordering & Search (`bot.py`):** Prioritize cells by winning-line coverage and center proximity, then evaluate game trees via `negamax`.

## API Reference

### `interface.py`

| Function | Signature | Description |
| :--- | :--- | :--- |
| `input_validation` | `(m: int \| str, n: int \| str, k: int \| str, board_type: str) -> tuple[bool, str \| tuple[int, int, int, str]]` | Validates and normalizes grid dimensions, win length `k`, and board topology (`'board'` or `'torus'`). |
| `has_line` | `(board: list[list[str]], lines: list[list[tuple[int, int]]], symbol: str) -> bool` | Checks whether `symbol` completely fills at least one line in `lines`. |
| `check_game` | `(board: list[list[str]], lines: list[list[tuple[int, int]]]) -> str` | Evaluates board legality and returns `'invalid'`, `'x_wins'`, `'o_wins'`, `'draw'`, or `'ongoing'`. |

### `bot.py`

#### Board Transformations & Symmetries

| Function | Signature | Description |
| :--- | :--- | :--- |
| `transpose` | `(board: list[list]) -> list[list] \| None` | Reflects an $m \times n$ board over its main diagonal, returning an $n \times m$ matrix. |
| `flip` | `(board: list[list], h_axis: bool = False, v_axis: bool = False) -> list[list] \| None` | Reflects the board across the horizontal axis (`h_axis=True`) and/or vertical axis (`v_axis=True`). |
| `create_numbered_board` | `(board: list[list]) -> list[list]` | Generates an $m \times n$ grid numbered `0` to `m * n - 1` to track cell coordinate mappings. |
| `permutation` | `(board: list[list]) -> list[tuple[list, str]] \| None` | Generates up to 8 dihedral transformations matching the original $m \times n$ dimensions. |
| `is_invariant` | `(board: list[list], valid_symmetries: list[tuple[list, str]]) -> list[tuple[list, str]] \| None` | Returns all `(numbered_board, label)` symmetries under which `board` remains unchanged (group sizes `1`, `2`, `4`, or `8`). |
| `get_move_orbits` | `(board: list[list], stablizer_list: list[tuple[list, str]]) -> list[tuple[int, int]]` | Partitions empty cells into symmetry orbits and returns one representative `(row, col)` move per orbit. |
| `cannonizer` | `(board: list[list], valid_symmetries: list[tuple[list, str]], current_player: str) -> str` | Produces a canonical string key across all symmetric orientations for transposition table caching. |

#### Winning Lines, Scoring & Search

| Function | Signature | Description |
| :--- | :--- | :--- |
| `winning_lines_basic` | `(m: int, n: int, k: int) -> list[list[tuple[int, int]]]` | Generates all winning coordinate lines of length `k` on a standard $m \times n$ board. |
| `winning_lines_torus` | `(m: int, n: int, k: int) -> list[list[tuple[int, int]]]` | Generates all deduplicated winning coordinate lines of length `k` with wrap-around edges. |
| `get_winning_lines` | `(m: int, n: int, k: int, torus: bool) -> list[list[tuple[int, int]]]` | Dispatches winning-line generation for standard or torus boards. |
| `get_cell_priority` | `(m: int, n: int, winning_lines: list[list[tuple[int, int]]]) -> list[list[tuple[int, float]]]` | Scores each cell with `(winning_line_count, -distance_to_center)` for move ordering. |
| `check_win` | `(board: list[list], winning_lines: list[list[tuple[int, int]]], move: tuple[int, int] \| None = None) -> bool` | Fast incremental win check inspecting only lines passing through `move`. |
| `negamax` | `(board, win_score, current_player, winning_lines, cell_priority, valid_symmetries, cache_table, move=None, alpha=-inf, beta=inf, depth=0) -> int` | Recursively evaluates the game tree using alpha-beta pruning, orbit reduction, and transposition table bounds. |
| `initializator_negamax` | `(board: list[list], k: int, current_player: str, torus: bool = False) -> int` | Initializes symmetries, winning lines, priorities, and cache, then runs `negamax`. |

## Running the Project & Tests

Run the main entry point:

```bash
python main.py
```

Run the `doctest` suites for each module:

```bash
python bot.py
```