# Count a positive word down to zero and record each pass through the loop.
# HALT is a simulator convenience, not an AGC instruction.
START   CCS     COUNT
        TCF     DECREMENT
        TCF     DONE
        TCF     DONE
        TCF     DONE
DECREMENT TS    COUNT
        INCR    TICKS
        TCF     START
DONE    HALT
COUNT   OCT     00003
TICKS   OCT     00000
