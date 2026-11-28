// Box.asm  (K = 19)
// Box: starts at row 19, 20 rows tall, 4 word(s) = 64 pixels wide, from left edge.
// Top-left word address = SCREEN + 32*19 = 16992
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
    @16992
    D=A
    @addr
    M=D             // addr = first word of current row
    @20
    D=A
    @rows
    M=D             // rows left = 20

(ROWLOOP)
    @4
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
