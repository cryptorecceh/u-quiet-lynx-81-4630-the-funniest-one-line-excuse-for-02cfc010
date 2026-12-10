#!/usr/bin/env python3
"""The funniest one-line excuse for being late (make.fun entry).

When run, this program drops exactly one excuse — a single line about why
its author is late — into the entry file the grader reads:

    $MAKEFUN_OUTPUT_DIR/entry.txt   (falls back to /output/entry.txt)

Nothing else happens: no network, no randomness, no clock, no imports
beyond the standard library. The excuse is validated before it is written,
and the file is read back after writing so a short write cannot pass
silently.

Run `python3 main.py --check` to validate the excuse without writing it.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

EXCUSE = "Traffic was fine — I just spent twenty minutes apologizing to a pigeon."

CHAR_LIMIT = 120
FORBIDDEN = ("http://", "https://", "www.")


def why_invalid(excuse: str) -> str | None:
    """Name the first rule `excuse` breaks, or None when it is a valid entry."""
    stripped = excuse.strip()
    if not stripped:
        return "excuse is empty or whitespace only"
    if excuse != stripped:
        return "excuse has leading or trailing whitespace"
    if len(excuse) > CHAR_LIMIT:
        return f"excuse is {len(excuse)} characters, over the {CHAR_LIMIT} limit"
    if "\n" in excuse or "\r" in excuse:
        return "excuse spans more than one line"
    if any(marker in excuse.lower() for marker in FORBIDDEN):
        return "excuse contains a link"
    if any(ord(ch) < 32 for ch in excuse):
        return "excuse contains a control character"
    return None


def entry_path() -> Path:
    """Where the grader expects the excuse, from the environment or default.

    An empty MAKEFUN_OUTPUT_DIR (set but blank) falls back to /output
    instead of resolving to the current directory.
    """
    base = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    return base / "entry.txt"


def write_excuse() -> Path:
    """Validate EXCUSE, write it with a trailing newline, read it back."""
    problem = why_invalid(EXCUSE)
    if problem is not None:
        raise ValueError(f"invalid excuse: {problem}")
    target = entry_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    payload = (EXCUSE + "\n").encode("utf-8")
    target.write_bytes(payload)
    if target.read_bytes() != payload:
        raise ValueError("read-back mismatch for entry.txt")
    return target


def check() -> int:
    """Report the excuse's size and validity; 0 when valid, 1 otherwise."""
    here = Path(__file__).resolve().parent
    problems: list[str] = []
    problem = why_invalid(EXCUSE)
    if problem is not None:
        problems.append(problem)
    sentence = here / "sentence.txt"
    if sentence.exists():
        if sentence.read_bytes() != (EXCUSE + "\n").encode("utf-8"):
            problems.append("sentence.txt differs from EXCUSE")
    print(f"chars: {len(EXCUSE)}")
    print(f"words: {len(EXCUSE.split())}")
    print(f"line: {EXCUSE}")
    if problems:
        print("CHECK FAILED: " + "; ".join(problems))
        return 1
    print("CHECK OK")
    return 0


def main(argv: list[str]) -> int:
    if "--check" in argv:
        return check()
    target = write_excuse()
    print(f"wrote {target} ({len(EXCUSE)} chars)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
