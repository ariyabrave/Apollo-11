# Demonstration program: call a routine that adds two stored words.
# HALT is a simulator convenience, not an AGC instruction.
START   TC      ADDPAIR
DONE    HALT
ADDPAIR CA      LEFT
        AD      RIGHT
        TS      RESULT
        TC      Q
LEFT    OCT     00001
RIGHT   OCT     00002
RESULT  OCT     00000
