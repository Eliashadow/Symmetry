# $m \times n \times k$ Game Engine & Symmetry-Pruned Negamax Solver

A modular Python AI engine for generalized $m \times n \times k$ grid games (Tic-Tac-Toe, Gomoku, and wrap-around Torus variants). It combines dihedral symmetry orbit reduction, canonical transposition table caching, heuristic move ordering, and alpha-beta Negamax search to compute optimal moves.

## Authors
First-year Computer Science students, Applied Sciences Faculty, Ukrainian Catholic University (UCU)

<table>
  <tr>
    <td align="center">
      <img src="https://github.com/Eliashadow.png" width="120" style="border-radius:50%"><br>
      <a href="https://github.com/Eliashadow"><b>@Eliashadow</b></a><br>
      <b>Author 1</b><br>
      text1
    </td>
    <td align="center">
      <img src="https://github.com/kasha11111010111.png" width="120" style="border-radius:50%"><br>
      <a href="https://github.com/kasha11111010111"><b>@kasha11111010111</b></a><br>
      <b>Author 2</b><br>
      text2
    </td>
  </tr>

  <tr>
    <td align="center">
      <img src="https://github.com/viktoriadudych.png" width="120" style="border-radius:50%"><br>
      <a href="https://github.com/viktoriadudych"><b>@viktoriadudych</b></a><br>
      <b>Author 3</b><br>
      text3
    </td>
    <td align="center">
      <img src="https://github.com/lancenott.png" width="120" style="border-radius:50%"><br>
      <a href="https://github.com/lancenott"><b>@lancenott</b></a><br>
      <b>Author 4</b><br>
      text4
    </td>
    <td align="center">
      <img src="https://github.com/sixzerx.png" width="120" style="border-radius:50%"><br>
      <a href="https://github.com/sixzerx"><b>@sixzerx</b></a><br>
      <b>Author 5</b><br>
      text5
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

This project implements an exact, symmetry-aware game-tree solver and playable CLI client for generalized $m \times n \times k$ board games on both flat grids and wrap-around torus topologies. By exploiting geometric symmetries and caching canonical board states, the engine collapses redundant branches and finds provably optimal moves significantly faster than brute-force minimax search.

## How It Works

1. **CLI Configuration & Validation** — `argparse` parses grid dimensions ($m \times n$), winning streak length $k$, player symbol (`'x'` or `'0'`), and board topology (`'default'` or `'torus'`), normalizing inputs before initializing the board.
2. **Winning-Line & State Detection** — generates all valid horizontal, vertical, and diagonal winning lines (with modular wrap-around for torus mode) and classifies positions as `'ongoing'`, `'x_wins'`, `'o_wins'`, `'draw'`, or `'invalid'`.
3. **Dihedral Symmetry & Orbit Pruning** — computes dimension-preserving rotations and reflections (`'0'`, `'90'`, `'180'`, `'270'`, `'v'`, `'h'`, `'d1'`, `'d2'`), detects stabilizer symmetries, and groups equivalent empty cells into orbits so only one representative move per orbit is searched.
4. **Canonical Transposition Table** — maps symmetric orientations of a position to a single lexicographically minimal string key (`cannonizer`) to reuse `EXACT`, `LOWERBOUND`, and `UPPERBOUND` scores across transposed branches.
5. **Heuristic Move Ordering** — ranks candidate cells by winning-line participation and proximity to the board center to maximize alpha-beta cutoffs.
6. **Depth-Adjusted Negamax Search** — recursively evaluates the game tree with alpha-beta pruning, scoring terminal wins as `-(win_score - depth)` so the bot prefers faster wins and delays losses as long as possible.

## Project Structure

```text
├── main.py          # CLI game loop orchestrating human vs. bot turns
├── config.py        # Shared constants (board markers and scan direction vectors)
├── interface.py     # CLI argument parsing, input validation, and console I/O
├── rules.py         # Winning-line completion checks and terminal game-state detection
├── bot.py           # Symmetry transforms, orbit pruning, winning-line generators, and Negamax solver
├── tests.py         # Exhaustive, randomized, and oracle-verified stress tests
└── README.md        # Project documentation
```

## Requirements

* **Python 3.10+** (uses built-in union type annotations `X | Y`)

## Usage

1. Run with default settings ($3 \times 3$ flat Tic-Tac-Toe, human plays `'x'`):
```bash
python main.py
```

2. Or customize the board size, winning line length, player symbol, and topology via CLI flags:
```bash
python main.py -m 3 -n 3 -k 3 -p 0 -b torus
```

3. During gameplay, enter zero-indexed coordinates when prompted:
```text
Enter row: 1
Enter column: 1
```

## Parameters

| Flag | Long Flag | Default | Description |
| :--- | :--- | :--- | :--- |
| `-m` | `--rows` | `3` | Number of rows on the board |
| `-n` | `--columns` | `3` | Number of columns on the board |
| `-k` | `--line` | `3` | Number of consecutive markers required to win |
| `-p` | `--player` | `x` | Human player's marker (`x` or `0`; `x` always moves first) |
| `-b` | `--board` | `default` | Board topology (`default` for flat grid, `torus` for wrap-around edges) |

## Running Tests

Run the unit, doctest, and stress test suites:

```bash
python tests.py
```