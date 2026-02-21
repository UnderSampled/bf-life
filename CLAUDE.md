# CLAUDE.md

## Project Overview

**bf-life** is a Brainfuck code generator that produces a Brainfuck program implementing one step of Conway's Game of Life on a 5x5 grid. The generated Brainfuck program reads an ASCII grid (`'.'` = dead, `'o'` = alive), computes the next generation according to standard Game of Life rules, and outputs the result.

## Repository Structure

```
bf-life/
└── gol_bf_gen.py    # Single-file project: generator, interpreter, tests
```

This is a single-file Python project with no external dependencies.

## Tech Stack

- **Language:** Python 3 (standard library only, no dependencies)
- **Build system:** None
- **Package manager:** None

## Running the Project

```bash
# Generate the Brainfuck program and run all tests
python3 gol_bf_gen.py
```

This will:
1. Generate the Brainfuck code
2. Save it to `/home/claude/gol.bf`
3. Run 5 built-in test cases comparing Brainfuck output against a Python reference implementation
4. Print pass/fail results for each test

## Testing

There is no separate test framework. Tests are embedded in the `if __name__ == '__main__'` block (lines 250-297). Run them with:

```bash
python3 gol_bf_gen.py
```

**Test cases** (5 total):
1. Blinker (oscillator pattern)
2. Block (stable 2x2 pattern)
3. Glider-ish (top-left movement)
4. All dead (empty grid)
5. Tub (stable pattern)

Each test feeds an input grid to both the generated Brainfuck program (via a built-in interpreter) and a pure Python reference implementation, then compares outputs. The script prints `PASS` or `FAIL` for each test and a summary at the end.

## Code Architecture

`gol_bf_gen.py` contains four distinct components:

### 1. Brainfuck Code Generator (`generate_gol_bf()`, lines 18-159)

The core of the project. Produces a Brainfuck string that implements one Game of Life step. Uses helper functions for pointer movement (`goto`), code emission (`emit`), cell clearing (`clear`), non-destructive copy (`add_copy`), and neighbor computation (`neighbors`).

**Memory layout used by the generated Brainfuck program:**
| Cells | Purpose |
|-------|---------|
| 0-24 | Input grid (0 or 1 after ASCII conversion) |
| 30 | Neighbor sum |
| 31 | Copy of current cell's value |
| 32 | Flag: neighbor count == 2 |
| 33 | Flag: neighbor count == 3 |
| 34-35 | Temporary workspace |
| 36 | Result / output character |

**Algorithm in two phases:**
- **Phase 1 (lines 61-87):** Read 25 ASCII characters, convert to 0/1, handle newline separators (including `\r\n`)
- **Phase 2 (lines 89-157):** For each cell, sum neighbors, compute flags for count==2 and count==3, apply GoL rules, output ASCII result

### 2. Brainfuck Interpreter (`run_bf()`, lines 164-214)

A simple tape-based interpreter used for verification. Supports all 8 Brainfuck commands with:
- 256-value wrapping cells
- Auto-expanding tape
- 50M step execution limit

### 3. Reference Implementation (`python_gol_step()`, lines 219-240)

Pure Python Game of Life on a 5x5 grid. Used as the ground truth for test comparisons.

### 4. Test Runner (lines 250-297)

Generates the Brainfuck code, runs test cases, and reports results.

## Key Conventions

- **Grid format:** 5x5 ASCII grid using `'.'` for dead cells and `'o'` for alive cells, rows separated by newlines
- **Internal representation:** `'0'`/`'1'` strings for the Python reference; `0`/`1` integers in Brainfuck tape cells
- **No external dependencies:** Everything uses Python standard library only
- **No linting/formatting config:** No `.flake8`, `pyproject.toml`, or similar configuration files exist
- **No CI/CD:** No GitHub Actions or other automated pipelines

## Development Guidelines

- The project is intentionally minimal (single file, no dependencies). Maintain this simplicity.
- When modifying the Brainfuck generator, always verify changes by running the test suite (`python3 gol_bf_gen.py`) and confirming all 5 tests pass.
- The Brainfuck memory layout (cells 0-36) is tightly coupled to the generator logic. Changes to cell assignments require updating all references.
- The `add_copy` pattern (copy a value while preserving the source using a temporary cell) is a fundamental Brainfuck idiom used throughout the generator.
