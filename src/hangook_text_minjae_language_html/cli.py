"""Hangook어 Text Minjae Language Html 명령줄 진입점."""

from __future__ import annotations

import argparse
from pathlib import Path
import sys
from typing import Callable

from .runtime import Interpreter, LanguageRuntimeError


def run_repl(
    *,
    read_line: Callable[[str], str] = input,
    output: object = sys.stdout,
    error_output: object = sys.stderr,
) -> None:
    """한 줄씩 즉시 실행하는 Hangook어 Text Minjae Language Html 터미널."""
    interpreter = Interpreter(input_fn=lambda: read_line("입력> "), output=output)
    print("Hangook어 Text Minjae Language Html 터미널", file=output)
    print("한 문장을 입력하세요. :help, :exit를 사용할 수 있습니다.", file=output)

    line_number = 0
    while True:
        try:
            line = read_line("nothtml> ").strip()
        except (EOFError, KeyboardInterrupt):
            print("\n종료합니다.", file=output)
            return

        if line in {":exit", ":quit", "종료"}:
            print("종료합니다.", file=output)
            return
        if line == ":help":
            print("문장을 한 줄씩 입력합니다. 끝에 .을 붙이고 :exit로 종료합니다.", file=output)
            continue
        if not line:
            continue

        line_number += 1
        try:
            interpreter.run_line(line, line_number)
        except LanguageRuntimeError as error:
            print(f"오류: {error}", file=error_output)


def main() -> None:
    parser = argparse.ArgumentParser(description="Hangook어 Text Minjae Language Html(.nothtml) 프로그램을 실행합니다.")
    parser.add_argument("source", type=Path, nargs="?", help="실행할 .nothtml 파일")
    parser.add_argument("--repl", action="store_true", help="한 줄씩 실행하는 터미널을 엽니다")
    args = parser.parse_args()

    if args.repl or args.source is None:
        run_repl()
        return

    try:
        source = args.source.read_text(encoding="utf-8")
        Interpreter().run(source)
    except FileNotFoundError:
        parser.error(f"파일을 찾을 수 없습니다: {args.source}")
    except LanguageRuntimeError as error:
        print(f"Hangook어 Text Minjae Language Html 오류: {error}", file=sys.stderr)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
