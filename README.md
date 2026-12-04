# $m \times n \times k$ Game Engine & Symmetry-Pruned Negamax Solver

A modular Python CLI game and AI engine for generalized $m \times n \times k$ grid games Tic-Tac-Toe. It combines symmetry orbit reduction, canonical transposition table caching, heuristic move ordering, and alpha-beta Negamax search.

## Project Structure

```text
.
├── main.py         # CLI game loop orchestrating human vs. bot turns
├── config.py       # Shared constants (board markers and scan direction vectors)
├── interface.py    # CLI argument parsing, input validation, and console I/O
├── rules.py        # Winning-line completion checks and terminal game-state detection
├── bot.py          # Symmetry transforms, orbit pruning, winning-line generators, and Negamax solver
├── tests.py        # Exhaustive, randomized, and oracle-verified stress tests
└── README.md       # Project documentation
```

## Overview

1. **CLI Configuration & Game Loop (`main.py`, `interface.py`):** Parse command-line flags for grid dimensions ($m \times n$), win length $k$, player symbol (`'x'` or `'0'`), and board topology (`'default'` or `'torus'`).
2. **Board State Detection (`rules.py`):** Verify board legality and detect `'ongoing'`, `'x_wins'`, `'o_wins'`, `'draw'`, or `'invalid'` states.
3. **Board Transformations & Symmetries (`bot.py`):** Apply dihedral transformations (`'0'`, `'90'`, `'180'`, `'270'`, `'v'`, `'h'`, `'d1'`, `'d2'`), detect stabilizer symmetries, and group empty cells into equivalence orbits.
4. **Canonical Transposition Table (`bot.py`):** Map symmetric orientations to a single canonical string key (`cannonizer`) to reuse alpha-beta bounds across branches.
5. **Move Ordering & Search (`bot.py`):** Prioritize cells by winning-line coverage and center proximity, then select optimal moves via `get_bot_move` and `negamax`.

## CLI Usage

Start an interactive game against the bot from the terminal:

```bash
python main.py
```

### Command-Line Options

| Flag | Long Flag | Default | Description |
| :--- | :--- | :--- | :--- |
| `-m` | `--rows` | `3` | Number of rows on the board |
| `-n` | `--columns` | `3` | Number of columns on the board |
| `-k` | `--line` | `3` | Number of consecutive markers required to win |
| `-p` | `--player` | `x` | Human player's marker (`x` or `0`; `x` always moves first) |
| `-b` | `--board` | `default` | Board topology (`default` for flat grid, `torus` for wrap-around edges) |

## API Reference

### `config.py`

* `DIRECTIONS = [(0, 1), (1, 0), (1, 1), (1, -1)]` — Direction vectors for horizontal, vertical, main-diagonal, and anti-diagonal line scans.
* `X = 'x'`, `O = '0'`, `EMPTY = ''` — Cell marker constants.

### `interface.py`

| Function | Signature | Description |
| :--- | :--- | :--- |
| `clear_screen` | `() -> None` | Clears the terminal screen cross-platform|
| `input_validation` | `(m: int \| str, n: int \| str, k: int \| str, player: str, board_type: str) -> tuple[bool, str \| tuple[int, int, int, str, str]]` | Validates and normalizes grid dimensions, win length `k`, player marker, and board topology. |
| `get_input` | `() -> tuple[bool, tuple[int, int, int, str, str] \| str]` | Parses CLI flags via `argparse` and validates them with `input_validation`. |
| `get_move` | `(board: list[list[str]]) -> tuple[bool, tuple[int, int]]` | Prompts the user for `(row, column)` coordinates and verifies the cell is in bounds and empty. |
| `create_board` | `(m: int, n: int) -> list[list[str]]` | Initializes an $m \times n$ 2D list filled with `EMPTY` strings. |
| `settings` | `() -> tuple[bool, str \| tuple[int, int, int, bool, list[list[str]], str]]` | Parses CLI settings and returns `(m, n, k, torus, board, player_symbol)` for the game loop. |
| `print_board` | `(board: list[list[str]]) -> None` | Prints the current board state row by row to standard output. |

### `rules.py`

| Function | Signature | Description |
| :--- | :--- | :--- |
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
| `negamax` | `(board, win_score, current_player, winninng_lines, cell_priority, valid_symmetries, cache_table, move=None, alpha=-inf, beta=inf, depth=0) -> int` | Recursively evaluates the game tree using alpha-beta pruning, orbit reduction, and transposition table bounds. |
| `get_bot_move` | `(board, bot_symbol, cache_table, valid_symmetries, winning_lines) -> tuple[int, int] \| None` | Evaluates candidate orbit moves with `negamax` and returns the optimal `(row, col)` move. |
| `naive_negamax` | `(board, win_score, current_player, winninng_lines, move=None, depth=0) -> int` | Brute-force DFS Negamax solver without pruning or caching, used as a reference for testing. |
| `verify_bot` | `(board: list[list], k: int, player: str, torus: bool = False) -> None` | Asserts that `negamax` and `get_bot_move` match `naive_negamax` in score and move optimality. |

## Running Tests

Run the unit, doctest, and stress test suites:

```bash
python tests.py
python bot.py
python interface.py
python rules.py
```
