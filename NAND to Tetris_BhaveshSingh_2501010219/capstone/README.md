# Capstone Project: Make the Computer Draw a Box

**Course:** Nand to Tetris – I (ETCCNT301)
**University:** School of Engineering & Technology, K.R. Mangalam University

| | |
|---|---|
| **Name** | Bhavesh Singh Naula |
| **Roll No.** | 2501010219 |
| **K** | 19 (last two digits of roll number) |
| **Box position** | Starts at row 19, rows 19 to 38 (20 rows tall) |
| **Box width** | 16 × ((19 mod 4) + 1) = **64 pixels** (4 words) from the left edge |
| **Top-left word address** | SCREEN + 32 × 19 = 16384 + 608 = **16992** |
| **Extra assembler feature** | K mod 3 = 1 → clear error message with line number for a wrong line |

---

## What this project does

The Hack computer shows a **black box while any key is pressed**, and the box **disappears when the key is released**. The project has three parts:

| Part | What | Files |
|---|---|---|
| **A** | Build the computer | `CPU.hdl`, `Memory.hdl`, `Computer.hdl` |
| **B** | Python assembler (`.asm` → `.hack`) | `assembler.py` |
| **C** | Box program in Hack assembly | `Box.asm`, `Box.hack` |

## Folder structure

```
capstone/
├── CPU.hdl            # Part A: CPU (decode, ALU, A/D registers, PC, jump logic)
├── Memory.hdl         # Part A: RAM16K + Screen + Keyboard
├── Computer.hdl       # Part A: ROM32K + CPU + Memory
├── assembler.py       # Part B: two-pass Hack assembler
├── Box.asm            # Part C: box program for K = 19
├── Box.hack           # Part C: assembled with my own assembler
├── make_box.py        # helper: regenerates Box.asm for any K
├── tests/             # small test programs for the assembler
└── README.md
```

## Part A – The computer

- **CPU.hdl** – bit 15 tells A-instruction from C-instruction. For C-instructions: bit 12 selects A or M for the ALU, bits 11–6 control the ALU, bits 5–3 are the destinations (A, D, M) and bits 2–0 are the jump bits. A jump happens only if the ALU flags match the jump bits.
- **Memory.hdl** – address bit 14 selects RAM16K or the screen/keyboard area; bit 13 then selects Screen (16384–24575) or Keyboard (24576).
- **Computer.hdl** – ROM32K holds the program, the CPU runs it, Memory is wired to `outM`, `writeM` and `addressM`.

### Test results (official test files, Web IDE)

| Test | Result |
|---|---|
| `CPU.tst` | ✅ Passed |
| `Memory.tst` | ✅ Passed |
| `ComputerAdd.tst` | ✅ Passed |
| `ComputerMax.tst` | ⏳ update after running |
| `ComputerRect.tst` | ⏳ update after running |

## Part B – Assembler

`assembler.py` translates a Hack `.asm` file into a `.hack` file (16 bits per line). It reads the file twice:

1. **First reading:** removes comments and blank lines and records every label like `(LOOP)` with the ROM address of the next real instruction.
2. **Second reading:** converts each line to 16 bits. A-instructions become `0` + 15-bit address; C-instructions become `111` + comp + dest + jump. New variables get RAM addresses 16, 17, 18, …

**Extra feature (K mod 3 = 1):** for a wrong line the assembler prints a clear message, for example `Line 7: invalid instruction`, instead of crashing. No `.hack` file is written when errors are found.

### Usage

```bash
python assembler.py Prog.asm --k 19
```

This creates `Prog.hack` in the same folder.

## Part C – The box program

`Box.asm` runs in an infinite loop:

1. Read `KBD`. If it is non-zero, set `color = -1` (black); otherwise `color = 0` (white).
2. Set `addr = 16992` and `rows = 20`.
3. For each row, write `color` to 4 consecutive words (64 pixels), then add 32 to `addr` to go one screen row down.
4. Jump back to the start, so the box appears while a key is held and disappears on release.

### Run it

```bash
python assembler.py Box.asm --k 19      # creates Box.hack with my own assembler
```

Then load `Box.hack` in the CPU Emulator, press **Run**, and hold any key on the emulator's keyboard.

### Using a different K

```bash
python make_box.py <K>                   # rewrites Box.asm for that K
python assembler.py Box.asm --k <K>
```

## Tools

- Python 3
- Nand to Tetris Web IDE (Hardware Simulator and CPU Emulator): https://nand2tetris.github.io/web-ide/

---

*Individual work – Bhavesh Singh Naula (2501010219)*
