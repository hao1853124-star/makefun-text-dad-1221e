#!/usr/bin/env python3
"""Text From Dad entry runner.

Loads the entry text from entry.txt next to this file, checks it against
the bounty gate, and copies it to the output directory.
"""

import os
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SOURCE = SCRIPT_DIR / "entry.txt"
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
DEST = OUT_DIR / "entry.txt"

MAX_CHARS = 160


def read_source() -> str:
    data = SOURCE.read_bytes()
    if data[:3] == b"\xef\xbb\xbf":
        raise SystemExit("entry.txt must not begin with a UTF-8 BOM")
    if data[-1:] in (b"\n", b"\r"):
        raise SystemExit("entry.txt must not end with a newline")
    if b"\t" in data:
        raise SystemExit("entry.txt must not contain tabs")
    try:
        return data.decode("utf-8")
    except UnicodeDecodeError:
        raise SystemExit("entry.txt is not valid UTF-8")


def check_gate(text: str) -> None:
    problems = []
    if "\n" in text or "\r" in text:
        problems.append("must be a single line")
    if not text.strip():
        problems.append("must not be only whitespace")
    if text != text.strip():
        problems.append("must not have leading or trailing whitespace")
    if "  " in text:
        problems.append("must not contain double spaces")
    if not 1 <= len(text) <= MAX_CHARS:
        problems.append(f"must be 1-{MAX_CHARS} chars, got {len(text)}")
    if problems:
        raise SystemExit("entry rejected: " + "; ".join(problems))


def run() -> int:
    text = read_source()
    check_gate(text)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DEST.write_text(text, encoding="utf-8")
    print(f"OK: {len(text)} chars -> {DEST}")
    return 0


if __name__ == "__main__":
    sys.exit(run())
