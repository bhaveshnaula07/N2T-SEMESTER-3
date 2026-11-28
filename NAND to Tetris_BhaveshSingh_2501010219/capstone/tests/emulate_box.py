# Tiny Hack CPU emulator to sanity-check Box.hack without the CPU Emulator
import sys
K = int(sys.argv[1]) if len(sys.argv) > 1 else 41
prog = [int(l, 2) for l in open("Box.hack").read().split()]
ram = [0] * 24577
def alu(c, x, y):
    t = {0b101010:0, 0b111111:1, 0b111010:-1, 0b001100:x, 0b110000:y, 0b001101:~x,
         0b110001:~y, 0b001111:-x, 0b110011:-y, 0b011111:x+1, 0b110111:y+1,
         0b001110:x-1, 0b110010:y-1, 0b000010:x+y, 0b010011:x-y, 0b000111:y-x,
         0b000000:x&y, 0b010101:x|y}
    v = t[c]
    return ((v + 32768) & 0xFFFF) - 32768
def run(steps):
    A = D = pc = 0
    for _ in range(steps):
        i = prog[pc]; pc += 1
        if not i >> 15: A = i; continue
        a = (i >> 12) & 1; c = (i >> 6) & 63
        out = alu(c, D, ram[A] if a else A)
        d = (i >> 3) & 7; j = i & 7
        if d & 1: ram[A] = out     # uses old A, as hardware does
        if d & 2: D = out
        if d & 4: A = out
        if (j & 4 and out < 0) or (j & 2 and out == 0) or (j & 1 and out > 0): pc = A
for key in (0, 75, 0):
    ram[24576] = key
    run(5000)
    on = [r for r in range(256) if any(ram[16384 + 32*r + w] for w in range(32))]
    cols = sorted({w for r in on for w in range(32) if ram[16384+32*r+w]})
    print("key", key, "-> rows", (on[0], on[-1]) if on else None, "words", cols or None,
          "all black:", all(ram[16384+32*r+w] == -1 for r in on for w in cols) if on else "-")
