#!/usr/bin/env python3
"""Generate Brainfuck code for one step of 5x5 Conway's Game of Life.

Input:  5 rows of 5 ASCII chars ('.'=dead, 'o'=alive), newline-separated.
Output: 5 rows of 5 ASCII chars, newline-separated (the next generation).

Memory layout:
  0-24 : input grid cells (0 or 1 after subtracting '0')
  30   : neighbor sum
  31   : copy of current cell's value
  32   : flag2 = (neighbor_count == 2)
  33   : flag3 = (neighbor_count == 3)
  34   : temp1
  35   : temp2
  36   : result / output char
"""

def generate_gol_bf():
    code = []
    pos = [0]

    def goto(target):
        diff = target - pos[0]
        if diff > 0:
            code.append('>' * diff)
        elif diff < 0:
            code.append('<' * (-diff))
        pos[0] = target

    def emit(s):
        code.append(s)

    def clear(cell):
        goto(cell)
        emit('[-]')

    def add_copy(src, dst, tmp):
        """Add value of src into dst, using tmp (must be 0). Preserves src."""
        goto(src)
        emit('[')
        goto(dst); emit('+')
        goto(tmp); emit('+')
        goto(src); emit('-]')
        goto(tmp)
        emit('[')
        goto(src); emit('+')
        goto(tmp); emit('-]')

    def neighbors(idx):
        r, c = divmod(idx, 5)
        result = []
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if 0 <= nr < 5 and 0 <= nc < 5:
                    result.append(nr * 5 + nc)
        return result

    # --- Step 1: Read 25 chars ('.'=dead, 'o'=alive), convert to 0/1, skip newlines ---
    for i in range(25):
        goto(i)
        emit(',')
        emit('-' * 46)  # subtract ASCII '.' → 0 for '.', 65 for 'o'
        # Normalize nonzero (14) to 1: move to temp, if temp: set cell=1, clear temp
        clear(34)
        goto(i)
        emit('['); goto(34); emit('+'); goto(i); emit('-]')  # move cell→temp34
        goto(34)
        emit('['); goto(i); emit('+'); goto(34); emit('[-]]')  # if temp: cell=1
        # After every 5th char in a row, consume newline (handles \n and \r\n)
        if (i + 1) % 5 == 0 and i < 24:
            clear(34); clear(35)
            goto(34); emit(',')        # read separator
            emit('-' * 13)             # subtract '\r' (13)
            goto(35); emit('+')        # flag = 1 (assume it was \r)
            goto(34)
            emit('[')                  # if nonzero → it was \n, not \r
            goto(35); emit('-')        #   flag = 0
            goto(34); emit('[-]')     #   clear
            emit(']')
            goto(35)
            emit('[')                  # if flag → it was \r, consume \n too
            goto(34); emit(',[-]')    #   read and discard \n
            goto(35); emit('-')       #   flag = 0
            emit(']')

    # --- Step 2: For each cell, compute next state and output ---
    for i in range(25):
        # Clear workspace cells 30-36
        for w in [30, 31, 32, 33, 34, 35, 36]:
            clear(w)

        # Sum all neighbor values into cell 30
        for n in neighbors(i):
            add_copy(n, 30, 34)
            clear(34)  # belt-and-suspenders

        # Copy own cell value to cell 31
        add_copy(i, 31, 34)
        clear(34)

        # --- Compute flag3 = (neighbor_count == 3) ---
        clear(34); clear(35)
        add_copy(30, 34, 35)      # cell34 = neighbor count
        clear(35)
        goto(34); emit('---')     # cell34 -= 3
        goto(33); emit('+')       # flag3 = 1 (assume true)
        goto(34)
        emit('[')                  # if cell34 != 0 (count != 3)
        goto(33); emit('[-]')     #   flag3 = 0
        goto(34); emit('[-]')     #   clear cell34
        emit(']')                  # end if

        # --- Compute flag2 = (neighbor_count == 2) ---
        clear(34); clear(35)
        add_copy(30, 34, 35)      # cell34 = neighbor count
        clear(35)
        goto(34); emit('--')      # cell34 -= 2
        goto(32); emit('+')       # flag2 = 1 (assume true)
        goto(34)
        emit('[')                  # if cell34 != 0 (count != 2)
        goto(32); emit('[-]')     #   flag2 = 0
        goto(34); emit('[-]')     #   clear cell34
        emit(']')                  # end if

        # --- Compute result = flag3 + (flag2 * cell_value) ---
        # Move flag3 → result
        goto(33)
        emit('['); goto(36); emit('+'); goto(33); emit('-]')

        # if flag2 != 0: result += cell_value
        goto(32)
        emit('[')                  # if flag2
        clear(34)
        add_copy(31, 36, 34)      #   result += cell_value
        goto(32); emit('[-]')     #   flag2 = 0
        emit(']')                  # end if

        # --- Output: '.' (46) if dead, 'o' (111) if alive ---
        # Move result to temp34, then build output char
        clear(34)
        goto(36)
        emit('['); goto(34); emit('+'); goto(36); emit('-]')  # move cell36→temp34
        emit('+' * 46)  # cell36 = '.'
        goto(34)
        emit('['); goto(36); emit('+' * 65); goto(34); emit('[-]]')  # if alive: +65 → 'o'
        goto(36)
        emit('.')

        # Newline after every 5 cells (between rows)
        if (i + 1) % 5 == 0:
            clear(36)
            goto(36)
            emit('+' * 10)  # ASCII newline
            emit('.')

    return ''.join(code)


# --------------- Simple BF interpreter for verification ---------------

def run_bf(program, input_data, cell_size=256, max_steps=50_000_000):
    # Strip non-BF chars
    prog = [c for c in program if c in '><+-.,[]']
    # Build bracket map
    stack = []
    bmap = {}
    for i, c in enumerate(prog):
        if c == '[':
            stack.append(i)
        elif c == ']':
            j = stack.pop()
            bmap[j] = i
            bmap[i] = j
    assert not stack, "Unmatched brackets"

    tape = [0] * 100
    dp = 0   # data pointer
    ip = 0   # instruction pointer
    inp = iter(input_data)
    out = []
    steps = 0

    while ip < len(prog):
        steps += 1
        if steps > max_steps:
            raise RuntimeError(f"Exceeded {max_steps} steps")
        c = prog[ip]
        if c == '>':
            dp += 1
            if dp >= len(tape):
                tape.extend([0] * 100)
        elif c == '<':
            dp -= 1
        elif c == '+':
            tape[dp] = (tape[dp] + 1) % cell_size
        elif c == '-':
            tape[dp] = (tape[dp] - 1) % cell_size
        elif c == '.':
            out.append(chr(tape[dp]))
        elif c == ',':
            ch = next(inp, None)
            tape[dp] = ord(ch) if ch else 0
        elif c == '[':
            if tape[dp] == 0:
                ip = bmap[ip]
        elif c == ']':
            if tape[dp] != 0:
                ip = bmap[ip]
        ip += 1

    return ''.join(out)


# --------------- Reference Python GoL for comparison ---------------

def python_gol_step(flat_input):
    """Pure-Python one-step GoL on 5x5 grid. Input/output: 25 chars of '0'/'1'."""
    grid = [int(c) for c in flat_input]
    out = []
    for idx in range(25):
        r, c = divmod(idx, 5)
        n = 0
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if 0 <= nr < 5 and 0 <= nc < 5:
                    n += grid[nr * 5 + nc]
        alive = grid[idx]
        if alive and n in (2, 3):
            out.append('1')
        elif not alive and n == 3:
            out.append('1')
        else:
            out.append('0')
    return ''.join(out)


def format_grid(flat25):
    """Format 25-char string into 5 rows."""
    return '\n'.join(flat25[i:i+5] for i in range(0, 25, 5))


# ========================= Main =========================

if __name__ == '__main__':
    bf_code = generate_gol_bf()
    print(f"Generated BF program: {len(bf_code)} characters\n")

    # Save BF to file
    with open('/home/claude/gol.bf', 'w') as f:
        f.write(bf_code)
    print("Saved to /home/claude/gol.bf\n")

    # --- Test cases ---
    tests = [
        ("Blinker (vertical→horizontal)",
         ".....\n..o..\n..o..\n..o..\n....."),
        ("Block (stable)",
         ".....\n.oo..\n.oo..\n.....\n....."),
        ("Glider-ish (top-left)",
         ".o...\n..o..\nooo..\n.....\n....."),
        ("All dead",
         ".....\n.....\n.....\n.....\n....."),
        ("Tub (stable)",
         ".....\n..o..\n.o.o.\n..o..\n....."),
    ]

    all_pass = True
    for name, inp in tests:
        flat = inp.replace('\n', '')
        # Convert '.'→'0', 'o'→'1' for reference
        ref_in = flat.replace('.', '0').replace('o', '1')
        ref_out = python_gol_step(ref_in)
        # Convert back to '.'/'o'
        expected_flat = ref_out.replace('0', '.').replace('1', 'o')
        bf_output = run_bf(bf_code, inp)
        bf_flat = bf_output.replace('\n', '')
        ok = bf_flat == expected_flat
        status = "PASS ✓" if ok else "FAIL ✗"
        if not ok:
            all_pass = False
        print(f"--- {name} [{status}] ---")
        print(f"  Input:\n{inp}")
        print(f"  Expected:\n{format_grid(expected_flat)}")
        print(f"  BF output:\n{bf_output.rstrip()}")
        if not ok:
            print(f"  BF flat: {bf_flat}")
        print()

    print("=" * 40)
    print(f"All tests passed: {all_pass}")
    print(f"BF program length: {len(bf_code)} chars")
