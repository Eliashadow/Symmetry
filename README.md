# $m \times n \times k$ Game Engine & Symmetry-Pruned Negamax Solver

A modular Python AI engine, combinatorial state analyzer, and CLI/3D GUI client for generalized $m \times n \times k$ grid games (Tic-Tac-Toe, Gomoku, and wrap-around Torus variants). It combines algebraic symmetry group generation, stabilizer orbit pruning, canonical transposition table caching, two-tier alpha-beta Negamax search, Burnside/Pólya enumeration, and automated `matplotlib` analytics.

## Authors
First-year Computer Science students, Applied Sciences Faculty, Ukrainian Catholic University (UCU)

<table>
  <tr>
    <td align="center" colspan="3">
      <img src="https://github.com/Eliashadow.png" width="120" style="border-radius:50%"><br>
      <a href="https://github.com/Eliashadow"><b>@Eliashadow</b></a><br>
      <b>Marko-Tadei Bobko</b><br>
      Negamax engines
    </td>
    <td align="center" colspan="3">
      <img src="https://github.com/kasha11111010111.png" width="120" style="border-radius:50%"><br>
      <a href="https://github.com/kasha11111010111"><b>@kasha11111010111</b></a><br>
      <b>Viktoriia Hrebeniuk</b><br>
      Polya, Burnside, GUI
    </td>
  </tr>

  <tr>
    <td align="center" colspan="2">
      <img src="https://github.com/viktoriadudych.png" width="120" style="border-radius:50%"><br>
      <a href="https://github.com/viktoriadudych"><b>@viktoriadudych</b></a><br>
      <b>Viktoriia Dudych</b><br>
      Plots, work with input
    </td>
    <td align="center" colspan="2">
      <img src="https://github.com/lancenott.png" width="120" style="border-radius:50%"><br>
      <a href="https://github.com/lancenott"><b>@lancenott</b></a><br>
      <b>Andrii Chaiuk</b><br>
      BFS, math side of analytics.py
    </td>
    <td align="center" colspan="2">
      <img src="https://github.com/sixzerx.png" width="120" style="border-radius:50%"><br>
      <a href="https://github.com/sixzerx"><b>@sixzerx</b></a><br>
      <b>Oleh Tynskii</b><br>
      Generators for torus and default
    </td>
  </tr>
</table>

---

## Mentor

<table>
  <tr>
    <td align="center">
      <img src="https://github.com/MasterDay3.png" width="120" style="border-radius:50%"><br>
      <a href="https://github.com/MasterDay3"><b>@MasterDay3</b></a><br>
      <b>Mykola Zabulskiy</b><br>
      Project Mentor
    </td>
  </tr>
</table>

---

## Overview

This project implements a symmetry-aware game-tree solver, combinatorial board analyzer, and interactive CLI/3D GUI client for generalized $m \times n \times k$ board games on both flat grids and wrap-around torus topologies. By constructing the board's full automorphism group and caching canonical states, the engine collapses redundant search branches, scales to larger grids via iterative deepening and active-zone filtering, benchmarks state-space compression with BFS, and visualizes Burnside/Pólya orbit statistics.

## How It Works

1. **CLI & 3D GUI Configuration (`main.py`, `interface.py`, `guigui.py`)** — parses and validates grid dimensions ($m \times n$), winning streak length $k$, player symbol (`'x'` or `'0'`), board topology (`'default'` or `'torus'`), and interface mode (`-g` / `--gui`), launching either the console game loop or an interactive Ursina 3D client supporting Human vs. Bot and PvP modes, match history replay, and embedded analytics.
2. **Winning-Line Indexing & State Detection (`rules.py`)** — generates all horizontal, vertical, and diagonal winning lines (with modular wrap-around in torus mode), maps each cell to its incident winning lines (`build_lines_by_cell`), scores cell centrality (`get_cell_priority`), and classifies board states (`check_game`).
3. **Algebraic Symmetry Group & Orbit Pruning (`permutations.py`, `symmetry_group.py`, `canonical.py`)** — builds the board's symmetry group via algebraic closure of rotations, reflections, and cyclic row/column torus shifts, partitioning empty cells into stabilizer orbits (`get_move_orbits`) and mapping symmetric positions to lexicographically minimal keys (`canonical_form` / `cannonizer`).
4. **Two-Tier Alpha-Beta Negamax Engine (`bot.py`)**:
* **Exact Solver (`m * n <= 16`, `small_negamax`)** — searches the complete game tree using stabilizer orbit reduction, canonical transposition table bounds (`EXACT`, `LOWERBOUND`, `UPPERBOUND`), heuristic move ordering, and depth-adjusted terminal scores `-(win_score - depth)` to prefer faster wins and delay losses.
* **Heuristic Iterative-Deepening Solver (`m * n > 16`, `big_negamax`)** — combines immediate win/block checks, radius-2 active-zone candidate filtering (`get_move_candidates`), early-ply orbit reduction (`pieces_counter < 3`), depth-aware transposition caching, and unblocked-line heuristic evaluation (`evaluate_board`) up to `max_depth = 6` within a `1.5` s time budget.
5. **Combinatorial Enumeration, BFS & Plot Generation (`counting.py`, `bfs.py`, `analytics.py`)** — computes non-equivalent board counts via Burnside's lemma and Pólya's enumeration theorem, benchmarks reachable BFS state compression for boards up to 12 cells, compares runtime against a naive full-DFS Negamax baseline, and exports four diagnostic `matplotlib` plots (`bot_time`, `polya_orbits`, `move_compression`, `torus_symmetry`) to `plots/`.

## Project Structure

```text
├── main.py             # Entry point dispatching CLI or Ursina 3D GUI game loops
├── config.py           # Shared constants (board markers and scan direction vectors)
├── interface.py        # CLI argument parsing, input validation, and console I/O
├── rules.py            # Winning-line generators, cell-line indexing, priority scoring, and game-state checks
├── permutations.py     # Flat board permutation primitives (compose, inverse, power, apply)
├── symmetry_group.py   # Generators and algebraic closure for flat and torus symmetry groups
├── canonical.py        # Canonical board representation and symmetry equivalence checks
├── bot.py              # Two-tier Negamax solver (exact small-board & iterative-deepening large-board)
├── counting.py         # Burnside's lemma and Pólya enumeration for non-equivalent board counts
├── bfs.py              # Breadth-first state-space exploration and symmetry reduction benchmarks
├── analytics.py        # Session metrics aggregation, naive-bot benchmarking, and matplotlib plot generation
├── guigui.py           # Interactive 3D Ursina GUI (flat & torus 3D boards, PvP/Bot modes, replay & analytics)
├── tests.py            # Exhaustive, randomized, and oracle-verified stress tests
├── requirements.txt    # Python package dependencies
└── README.md           # Project documentation

```

## Requirements

* **Python 3.10+**
* **Third-party packages** (required for analytics plots and the 3D GUI):
* `matplotlib`
* `ursina`

Install third-party dependencies:

```bash
pip install -r requirements.txt
```

## Usage

1. Run with default settings ($3 \times 3$ flat Tic-Tac-Toe, human plays `'x'`):
```bash
python main.py
```

2. Or customize the board size, winning line length, player symbol, and topology via CLI flags:
```bash
python main.py -m 3 -n 3 -k 3 -p 0 -b torus
```
3. Launch the interactive 3D Ursina GUI (via `main.py -g` or directly):

```bash
python main.py -g
```

4. During gameplay, enter zero-indexed coordinates when prompted:
```text
Enter row: 1
Enter column: 1
```

## Parameters

| Flag | Long Flag | Default | Description |
| :--- | :--- | :--- | :--- |
| `-m` | `--rows` | `3` | Number of rows on the board (`>= 3` required for `torus`) |
| `-n` | `--columns` | `3` | Number of columns on the board (`>= 3` required for `torus`) |
| `-k` | `--line` | `3` | Number of consecutive markers required to win (`<= min(m, n)` for `torus`) |
| `-p` | `--player` | `x` | Human player's marker (`x` or `0`; `x` always moves first) |
| `-b` | `--board` | `default` | Board topology (`default` / `board` for flat grid, `torus` for wrap-around edges) |
| `-g` | `--gui` | `False` | Launch the 3D Ursina graphical interface instead of the CLI loop |


## Running Tests

Run the stress test suites:

```bash
python tests.py
```

Generate standalone analytics plots into `plots/`:

```bash
python analytics.py
```
