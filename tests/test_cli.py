from io import StringIO
import unittest

from hangook_text_minjae_language_html.cli import run_repl


class ReplTests(unittest.TestCase):
    def test_runs_each_line_and_continues_after_an_error(self) -> None:
        lines = iter(
            [
                "민재가 수를 3로 되도록하다 하게 했다.",
                "호수가 없는값을 말하다 하게 했다.",
                "호수가 수를 말하다 하게 했다.",
                ":exit",
            ]
        )
        output = StringIO()
        errors = StringIO()

        run_repl(read_line=lambda _prompt: next(lines), output=output, error_output=errors)

        self.assertIn("3\n", output.getvalue())
        self.assertIn("찾을 수 없습니다", errors.getvalue())


if __name__ == "__main__":
    unittest.main()
