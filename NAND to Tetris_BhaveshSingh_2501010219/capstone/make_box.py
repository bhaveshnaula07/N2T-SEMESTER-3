#!/usr/bin/env python3
"""make_box.py K  -> writes Box.asm for your K (last two digits of roll no.)"""
import sys
K = int(sys.argv[1])
W = (K % 4) + 1                 # width in words (16 px each)
START = 16384 + 32 * K          # SCREEN + 32*K
asm = f"""// Box.asm  (K = {K})
// Box: starts at row {K}, 20 rows tall, {W} word(s) = {16*W} pixels wide, from left edge.
// Top-left word address = SCREEN + 32*{K} = {START}
// Key pressed -> black box ; key released -> box erased.

(MAIN)
    @KBD
    D=M
    @BLACK
    D;JNE           // key pressed?
    @color
    M=0             // no key -> white
    @PAINT
    0;JMP
(BLACK)
    @color
    M=-1            // key -> black (all 16 bits set)

(PAINT)
    @{START}
    D=A
    @addr
    M=D             // addr = first word of current row
    @20
    D=A
    @rows
    M=D             // rows left = 20

(ROWLOOP)
    @{W}
    D=A
    @cols
    M=D             // words left in this row
    @addr
    D=M
    @p
    M=D             // p = pointer inside row

(COLLOOP)
    @color
    D=M
    @p
    A=M
    M=D             // RAM[p] = color
    @p
    M=M+1
    @cols
    M=M-1
    D=M
    @COLLOOP
    D;JGT

    @32
    D=A
    @addr
    M=D+M           // next row = +32 words
    @rows
    M=M-1
    D=M
    @ROWLOOP
    D;JGT

    @MAIN
    0;JMP
"""
open("Box.asm", "w").write(asm)
print(f"Box.asm written: K={K}, rows {K}-{K+19}, width {16*W}px, start address {START}")
