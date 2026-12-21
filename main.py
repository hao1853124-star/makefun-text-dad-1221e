#!/usr/bin/env python3
"""Text From Dad entry runner.

Loads the entry text from entry.txt next to this file, checks it against
the bounty gate (length, single line, clean text, terminal punctuation),
copies it to the output directory, and then re-reads the copy to prove
the round trip is byte-for-byte exact.
"""

import os
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
SOURCE = SCRIPT_DIR / "entry.txt"
OUT_DIR = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
DEST = OUT_DIR / "entry.txt"

MAX_CHARS = 160
MAX_BYTES = 320
MIN_WORDS = 5
TERMINATORS = (".", "!", "?", '"')
SINGLE_SENTENCE = False


def read_source() -> str:
    data = SOURCE.read_bytes()
    if data[:3] == b"\xef\xbb\xbf":
        raise SystemExit("entry.txt must not begin with a UTF-8 BOM")
    if data[-1:] in (b"\n", b"\r"):
        raise SystemExit("entry.txt must not end with a newline")
    if b"\t" in data:
        raise SystemExit("entry.txt must not contain tabs")
    if len(data) > MAX_BYTES:
        raise SystemExit(f"entry.txt is {len(data)} bytes, over the {MAX_BYTES} cap")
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
    if not text.endswith(TERMINATORS):
        problems.append("must end with terminal punctuation")
    if SINGLE_SENTENCE and any(ch in ".!?" for ch in text[:-1]):
        problems.append("must be a single sentence")
    if not 1 <= len(text) <= MAX_CHARS:
        problems.append(f"must be 1-{MAX_CHARS} chars, got {len(text)}")
    words = text.split()
    if len(words) < MIN_WORDS:
        problems.append(f"entry needs at least {MIN_WORDS} words, got {len(words)}")
    if any(a == b == c for a, b, c in zip(words, words[1:], words[2:])):
        problems.append("must not repeat the same word three times in a row")
    if problems:
        raise SystemExit("entry rejected: " + "; ".join(problems))


def run() -> int:
    text = read_source()
    check_gate(text)
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    DEST.write_text(text, encoding="utf-8")
    if DEST.read_bytes() != SOURCE.read_bytes():
        raise SystemExit("round-trip check failed: output bytes differ")
    words = len(text.split())
    print(f"OK: {len(text)} chars, {words} words -> {DEST}")
    return 0


if __name__ == "__main__":
    sys.exit(run())
