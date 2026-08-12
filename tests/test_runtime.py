from io import StringIO
import unittest

from hangook_text_minjae_language_html import Interpreter, LanguageRuntimeError


class InterpreterTests(unittest.TestCase):
    def run_program(self, source: str, inputs: list[str] | None = None) -> tuple[Interpreter, str]:
        output = StringIO()
        values = iter(inputs or [])
        interpreter = Interpreter(input_fn=lambda: next(values), output=output)
        interpreter.run(source)
        return interpreter, output.getvalue()

    def test_assignment_literals_and_output(self) -> None:
        interpreter, output = self.run_program(
            '민재가 이름을 "민재"로 되도록하다 하게 했다.\n'
            '민재가 나이를 15로 되도록하다 하게 했다.\n'
            '호수가 이름을 말하다 하게 했다.\n'
            '호수가 나이를 말하다 하게 했다.\n'
        )
        self.assertEqual(interpreter.variables, {"이름": "민재", "나이": 15})
        self.assertEqual(output, "민재\n15\n")

    def test_minuok_calculations(self) -> None:
        interpreter, output = self.run_program(
            '민재가 앞을 "Hangook"로 되도록하다 하게 했다.\n'
            '민재가 뒤를 "어"로 되도록하다 하게 했다.\n'
            "민재가 열을 10로 되도록하다 하게 했다.\n"
            "민재가 셋을 3로 되도록하다 하게 했다.\n"
            "민욱가 앞을 뒤를 더하다 이름에 저장토록 하게 했다.\n"
            "민욱가 열을 셋을 곱하다 곱에 저장토록 하게 했다.\n"
            "민욱가 곱을 셋을 더하다 합에 저장토록 하게 했다.\n"
            "민욱가 열을 뒤집다 역수에 저장토록 하게 했다.\n"
            "호수가 이름을 말하다 하게 했다.\n"
            "호수가 합을 말하다 하게 했다.\n"
            "호수가 역수를 말하다 하게 했다."
        )
        self.assertEqual(interpreter.variables["열"], 10)
        self.assertEqual(output, "Hangook어\n33\n0.1\n")

    def test_invert_in_place_and_string_math_error(self) -> None:
        interpreter, _ = self.run_program(
            "민재가 수를 4로 되도록하다 하게 했다.\n민욱가 수를 뒤집다 하게 했다."
        )
        self.assertEqual(interpreter.variables["수"], 0.25)
        with self.assertRaisesRegex(LanguageRuntimeError, "문자열"):
            self.run_program(
                '민재가 글을 "가"로 되도록하다 하게 했다.\n'
                '민욱가 글을 글을 곱하다 결과에 저장토록 하게 했다.'
            )

    def test_input(self) -> None:
        interpreter, output = self.run_program(
            "호수가 이름을 입력하다 하게 했다.\n호수가 이름을 말하다 하게 했다.", ["수아"]
        )
        self.assertEqual(interpreter.variables["이름"], "수아")
        self.assertEqual(output, "수아\n")

    def test_unknown_variable_has_line_number(self) -> None:
        with self.assertRaisesRegex(LanguageRuntimeError, "1번째 줄.*찾을 수 없습니다"):
            self.run_program("호수가 없는변수를 말하다 하게 했다.")


if __name__ == "__main__":
    unittest.main()
