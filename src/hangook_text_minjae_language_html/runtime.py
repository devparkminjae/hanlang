"""Hangook어 Text Minjae Language Html 코드의 실행 환경과 값 평가기."""

from __future__ import annotations

import re
from functools import reduce
from typing import Callable, TextIO

from .builtins import BUILTINS


class LanguageRuntimeError(Exception):
    """사용자가 고칠 수 있는 Hangook어 Text Minjae Language Html 소스 오류."""


class Interpreter:
    def __init__(
        self,
        *,
        input_fn: Callable[[], str] = input,
        output: TextIO | None = None,
    ) -> None:
        self.variables: dict[str, object] = {}
        self.input_fn = input_fn
        self.output = output

    def write(self, value: object) -> None:
        text = self.display(value)
        if self.output is None:
            print(text)
        else:
            self.output.write(text + "\n")

    def read_input(self) -> str:
        return self.input_fn()

    @staticmethod
    def display(value: object) -> str:
        if value is True:
            return "참"
        if value is False:
            return "거짓"
        return str(value)

    def run(self, source: str) -> None:
        for line_number, raw_line in enumerate(source.splitlines(), start=1):
            line = raw_line.strip()
            if not line or line.startswith("#"):
                continue
            self.run_line(line, line_number)

    def run_line(self, line: str, line_number: int = 1) -> None:
        for builtin in BUILTINS:
            match = builtin.pattern.fullmatch(line)
            if match:
                try:
                    builtin.action(self, match)
                except LanguageRuntimeError as error:
                    raise LanguageRuntimeError(f"{line_number}번째 줄: {error}") from error
                return
        raise LanguageRuntimeError(
            f"{line_number}번째 줄: 이해할 수 없는 문장입니다: {line}\n"
            "사용 가능한 문법: " + ", ".join(item.help_text for item in BUILTINS)
        )

    def evaluate(self, text: str) -> object:
        text = text.strip()

        if len(text) >= 2 and text[0] == text[-1] == '"':
            return text[1:-1]
        if text == "참":
            return True
        if text == "거짓":
            return False
        if re.fullmatch(r"-?\d+", text):
            return int(text)
        if re.fullmatch(r"-?(?:\d+\.\d*|\d*\.\d+)", text):
            return float(text)
        if text in self.variables:
            return self.variables[text]
        raise LanguageRuntimeError(f"'{text}'이라는 값 또는 변수를 찾을 수 없습니다.")

    def calculate(self, operation: str, operands: list[str]) -> object:
        values = [self.evaluate(operand) for operand in operands]
        if operation == "더하다":
            if all(isinstance(value, str) for value in values):
                return "".join(values)
            if all(self._is_number(value) for value in values):
                return sum(values)
            raise LanguageRuntimeError("더하기는 숫자끼리 또는 문자열끼리만 할 수 있습니다.")

        if not all(self._is_number(value) for value in values):
            raise LanguageRuntimeError(f"{operation}는 문자열에 사용할 수 없습니다.")
        return reduce(lambda left, right: left * right, values)

    def reciprocal(self, name: str) -> float:
        value = self.evaluate(name)
        if not self._is_number(value):
            raise LanguageRuntimeError("뒤집다는 문자열에 사용할 수 없습니다.")
        if value == 0:
            raise LanguageRuntimeError("0은 뒤집을 수 없습니다.")
        return 1 / value

    @staticmethod
    def _is_number(value: object) -> bool:
        return not isinstance(value, bool) and isinstance(value, (int, float))

    def _number(self, text: str) -> int | float:
        value = self.evaluate(text)
        if not self._is_number(value):
            raise LanguageRuntimeError(f"'{text.strip()}'은(는) 계산할 수 있는 숫자가 아닙니다.")
        return value
