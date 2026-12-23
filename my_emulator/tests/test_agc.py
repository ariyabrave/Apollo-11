import unittest
from pathlib import Path

from my_emulator.agc import AGC, Program, decode_word, encode_word


class AGCInterpreterTests(unittest.TestCase):
    def test_countdown_demo_uses_ccs_and_incr(self):
        program_path = Path(__file__).resolve().parents[1] / "programs/countdown.agc"
        source = program_path.read_text(encoding="utf-8")
        machine = AGC(Program.assemble(source)).run()

        self.assertEqual(machine.read("COUNT"), 0)
        self.assertEqual(machine.read("TICKS"), 3)

    def test_ccs_selects_one_of_four_sign_and_zero_paths(self):
        source = """
START   CCS     VALUE
        TCF     POSITIVE
        TCF     POSITIVE_ZERO
        TCF     NEGATIVE
        TCF     NEGATIVE_ZERO
POSITIVE CA     ONE
        TCF     STORE
POSITIVE_ZERO CA TWO
        TCF     STORE
NEGATIVE CA     THREE
        TCF     STORE
NEGATIVE_ZERO CA FOUR
STORE   TS      RESULT
        HALT
VALUE   OCT     {value}
ONE     OCT     00001
TWO     OCT     00002
THREE   OCT     00003
FOUR    OCT     00004
RESULT  OCT     00000
"""
        for value, expected in (
            ("00003", 1),
            ("00000", 2),
            ("77776", 3),
            ("77777", 4),
        ):
            with self.subTest(value=value):
                program = Program.assemble(source.format(value=value))
                machine = AGC(program).run()
                self.assertEqual(machine.read("RESULT"), expected)

    def test_xch_swaps_and_mask_filters_bits(self):
        source = """
START   CA      LEFT
        XCH     RIGHT
        MASK    MASKWORD
        TS      RESULT
        HALT
LEFT    OCT     00005
RIGHT   OCT     00003
MASKWORD OCT    00001
RESULT  OCT     00000
"""
        machine = AGC(Program.assemble(source)).run()

        self.assertEqual(machine.read("RIGHT"), 5)
        self.assertEqual(machine.read("RESULT"), 1)

    def test_runs_subroutine_and_returns_through_q(self):
        source = """
START   TC      ADDPAIR
DONE    HALT
ADDPAIR CA      LEFT
        AD      RIGHT
        TS      RESULT
        TC      Q
LEFT    OCT     00001
RIGHT   OCT     00002
RESULT  OCT     00000
"""
        machine = AGC(Program.assemble(source)).run()

        self.assertEqual(machine.read("RESULT"), 3)
        self.assertEqual(machine.pc, machine.program.labels["DONE"] + 1)
        self.assertEqual(machine.a, 0)

    def test_one_complement_word_round_trips(self):
        for value in (-16383, -17, -1, 0, 1, 17, 16383):
            with self.subTest(value=value):
                self.assertEqual(decode_word(encode_word(value)), value)

    def test_negative_addition_uses_end_around_carry(self):
        source = """
START   CA      NEG2
        AD      NEG3
        TS      RESULT
        HALT
NEG2    OCT     77775
NEG3    OCT     77774
RESULT  OCT     00000
"""
        machine = AGC(Program.assemble(source)).run()

        self.assertEqual(machine.read("RESULT"), -5)

    def test_complement_stores_the_opposite_sign(self):
        source = """
START   CS      NEGONE
        TS      POSONE
        HALT
NEGONE  OCT     77776
POSONE  OCT     00000
"""
        machine = AGC(Program.assemble(source)).run()

        self.assertEqual(machine.read("POSONE"), 1)

    def test_unknown_instruction_is_reported(self):
        with self.assertRaisesRegex(ValueError, "unsupported operation NOPE"):
            Program.assemble("START NOPE VALUE")

    def test_execution_is_bounded(self):
        machine = AGC(Program.assemble("START TCF START"))
        with self.assertRaisesRegex(RuntimeError, "exceeded 5 instructions"):
            machine.run(max_steps=5)


if __name__ == "__main__":
    unittest.main()
