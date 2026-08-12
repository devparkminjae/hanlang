"""내장 함수의 자연어 문장 패턴과 실행 동작."""

from __future__ import annotations

from dataclasses import dataclass
import re
from typing import Callable, Match, TYPE_CHECKING

if TYPE_CHECKING:
    from .runtime import Interpreter


Action = Callable[["Interpreter", Match[str]], None]


@dataclass(frozen=True)
class Builtin:
    """한 내장 함수가 받아들이는 하나의 완전한 문장 패턴."""

    name: str
    pattern: re.Pattern[str]
    action: Action
    help_text: str


def assign(interpreter: "Interpreter", match: Match[str]) -> None:
    interpreter.variables[match["name"]] = interpreter.evaluate(match["value"])


def speak(interpreter: "Interpreter", match: Match[str]) -> None:
    interpreter.write(interpreter.evaluate(match["value"]))


def listen(interpreter: "Interpreter", match: Match[str]) -> None:
    interpreter.variables[match["name"]] = interpreter.read_input()


def calculate(interpreter: "Interpreter", match: Match[str]) -> None:
    operands = re.findall(r"(.+?)[을를](?:\s+|$)", match["operands"])
    if len(operands) < 2:
        from .runtime import LanguageRuntimeError

        raise LanguageRuntimeError("계산에는 두 개 이상의 변수가 필요합니다.")
    interpreter.variables[match["target"]] = interpreter.calculate(
        match["operation"], operands
    )


def invert_in_place(interpreter: "Interpreter", match: Match[str]) -> None:
    name = match["source"]
    interpreter.variables[name] = interpreter.reciprocal(name)


def invert_to_target(interpreter: "Interpreter", match: Match[str]) -> None:
    interpreter.variables[match["target"]] = interpreter.reciprocal(match["source"])


BUILTINS: tuple[Builtin, ...] = (
    Builtin(
        name="민재",
        pattern=re.compile(
            r"^민재[이가]\s+(?P<name>.+?)[을를]\s+(?P<value>.+?)(?:으)?로\s+되도록하다\s+하게\s+했다\.$"
        ),
        action=assign,
        help_text="민재가 [변수]을 [값]로 되도록하다 하게 했다.",
    ),
    Builtin(
        name="호수",
        pattern=re.compile(r"^호수[이가]\s+(?P<value>.+?)[을를]\s+말하다\s+하게\s+했다\.$"),
        action=speak,
        help_text="호수가 [값]을 말하다 하게 했다.",
    ),
    Builtin(
        name="호수",
        pattern=re.compile(r"^호수[이가]\s+(?P<name>.+?)[을를]\s+입력하다\s+하게\s+했다\.$"),
        action=listen,
        help_text="호수가 [변수]을 입력하다 하게 했다.",
    ),
    Builtin(
        name="민욱",
        pattern=re.compile(
            r"^민욱[이가]\s+(?P<operands>(?:.+?[을를]\s+){2,})"
            r"(?P<operation>더하다|곱하다)\s+(?P<target>.+?)에\s+저장토록\s+하게\s+했다\.$"
        ),
        action=calculate,
        help_text="민욱가 [값]을 [값]을 더하다/곱하다 [결과]에 저장토록 하게 했다.",
    ),
    Builtin(
        name="민욱",
        pattern=re.compile(
            r"^민욱[이가]\s+(?P<source>.+?)[을를]\s+뒤집다\s+(?P<target>.+?)에\s+저장토록\s+하게\s+했다\.$"
        ),
        action=invert_to_target,
        help_text="민욱가 [변수]을 뒤집다 [저장변수]에 저장토록 하게 했다.",
    ),
    Builtin(
        name="민욱",
        pattern=re.compile(r"^민욱[이가]\s+(?P<source>.+?)[을를]\s+뒤집다\s+하게\s+했다\.$"),
        action=invert_in_place,
        help_text="민욱가 [변수]을 뒤집다 하게 했다.",
    ),
)
