#!/usr/bin/env python3
"""
assembler.py - Hack assembler (Nand to Tetris, ETCCNT301 capstone)

Usage:  python assembler.py Prog.asm [--k K]
Output: Prog.hack  (and symbols.txt if K mod 3 == 0)

Extra feature chosen by K mod 3:
  0 -> write all labels + variables with addresses to symbols.txt
  1 -> bad line: print "Line N: message" and continue, no crash
  2 -> warn when the same label is defined twice
"""
import sys
import os

COMP = {
    "0": "0101010", "1": "0111111", "-1": "0111010",
    "D": "0001100", "A": "0110000", "!D": "0001101", "!A": "0110001",
    "-D": "0001111", "-A": "0110011", "D+1": "0011111", "A+1": "0110111",
    "D-1": "0001110", "A-1": "0110010", "D+A": "0000010", "D-A": "0010011",
    "A-D": "0000111", "D&A": "0000000", "D|A": "0010101",
    "M": "1110000", "!M": "1110001", "-M": "1110011", "M+1": "1110111",
    "M-1": "1110010", "D+M": "1000010", "D-M": "1010011", "M-D": "1000111",
    "D&M": "1000000", "D|M": "1010101",
}
DEST = {"": "000", "M": "001", "D": "010", "MD": "011",
        "A": "100", "AM": "101", "AD": "110", "AMD": "111"}
JUMP = {"": "000", "JGT": "001", "JEQ": "010", "JGE": "011",
        "JLT": "100", "JNE": "101", "JLE": "110", "JMP": "111"}


def predefined():
    t = {"SP": 0, "LCL": 1, "ARG": 2, "THIS": 3, "THAT": 4,
         "SCREEN": 16384, "KBD": 24576}
    for i in range(16):
        t["R%d" % i] = i
    return t


def clean(line):
    """Remove comment and all whitespace."""
    return line.split("//")[0].replace(" ", "").replace("\t", "").strip()


class AsmError(Exception):
    pass


def encode_c(line):
    dest, comp, jump = "", line, ""
    if "=" in line:
        dest, comp = line.split("=", 1)
    if ";" in comp:
        comp, jump = comp.split(";", 1)
    # AD/DA style order variants are not allowed: keep strict
    if dest not in DEST:
        raise AsmError("invalid destination '%s'" % dest)
    if comp not in COMP:
        raise AsmError("invalid instruction")
    if jump not in JUMP:
        raise AsmError("invalid jump '%s'" % jump)
    return "111" + COMP[comp] + DEST[dest] + JUMP[jump]


def assemble(path, k=None):
    feature = None if k is None else k % 3
    symbols = predefined()
    cleaned = []          # (source line number, text)
    errors = 0

    with open(path) as f:
        src = f.read().splitlines()

    # ---------- FIRST READING: strip junk, record labels ----------
    labels = {}
    rom = 0
    for n, raw in enumerate(src, 1):
        text = clean(raw)
        if not text:
            continue
        if text.startswith("("):
            if not text.endswith(")") or len(text) < 3:
                print("Line %d: invalid label '%s'" % (n, text))
                errors += 1
                continue
            name = text[1:-1]
            if name in labels:
                if feature == 2:
                    print("Warning: Line %d: label '%s' already defined "
                          "(first at ROM address %d)" % (n, name, labels[name]))
                # keep the first definition
            else:
                labels[name] = rom
                symbols[name] = rom
        else:
            cleaned.append((n, text))
            rom += 1

    # ---------- SECOND READING: translate ----------
    out = []
    variables = {}
    next_var = 16
    for n, text in cleaned:
        try:
            if text.startswith("@"):
                sym = text[1:]
                if not sym:
                    raise AsmError("invalid instruction")
                if sym.isdigit():
                    val = int(sym)
                    if val > 32767:
                        raise AsmError("number too large for A-instruction")
                elif sym[0].isdigit():
                    raise AsmError("invalid symbol '%s'" % sym)
                else:
                    if sym not in symbols:
                        symbols[sym] = next_var
                        variables[sym] = next_var
                        next_var += 1
                    val = symbols[sym]
                out.append(format(val, "016b"))
            else:
                out.append(encode_c(text))
        except AsmError as e:
            errors += 1
            if feature == 1:
                print("Line %d: %s" % (n, e))
            else:
                raise SystemExit("Error at line %d: %s" % (n, e))

    if errors and feature == 1:
        print("%d error(s). No .hack file written." % errors)
        return None

    base = os.path.splitext(path)[0]
    with open(base + ".hack", "w") as f:
        f.write("\n".join(out) + "\n")

    if feature == 0:
        d = os.path.dirname(os.path.abspath(path))
        with open(os.path.join(d, "symbols.txt"), "w") as f:
            f.write("# Labels (ROM addresses)\n")
            for name, addr in labels.items():
                f.write("%s = %d\n" % (name, addr))
            f.write("# Variables (RAM addresses)\n")
            for name, addr in variables.items():
                f.write("%s = %d\n" % (name, addr))
    return out


if __name__ == "__main__":
    args = sys.argv[1:]
    if not args:
        sys.exit("Usage: python assembler.py Prog.asm [--k K]")
    k = None
    if "--k" in args:
        i = args.index("--k")
        k = int(args[i + 1])
        del args[i:i + 2]
    res = assemble(args[0], k)
    if res is not None:
        print("Wrote %s (%d instructions)" %
              (os.path.splitext(args[0])[0] + ".hack", len(res)))
