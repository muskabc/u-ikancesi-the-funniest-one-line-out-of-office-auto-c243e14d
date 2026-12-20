#!/usr/bin/env python3
"""Emit a single out-of-office auto-reply line for the judge.

The grader runs this file and reads /output/entry.txt, which must hold
one UTF-8 line of at most 200 characters.  OUTPUT_DIR may override the
destination folder for local testing; production runs use /output.
"""

import os
import stat
import sys

# The reply is assembled from beats so the punchline stays last: a
# polite opening, an escalating confession, then the turn.
BEATS = (
    "Out of office until Monday:",
    "I've left my laptop, my calendar, and a meeting that could "
    "have been this email.",
    "For urgent matters, please try wanting them less.",
)

LIMIT = 200


def compose() -> str:
    line = " ".join(beat.strip() for beat in BEATS)
    if not 1 <= len(line) <= LIMIT:
        raise ValueError(f"reply is {len(line)} characters, limit is {LIMIT}")
    if "\n" in line or not line.strip():
        raise ValueError("reply must be one non-empty line")
    return line


def emit(line: str, folder: str) -> str:
    os.makedirs(folder, exist_ok=True)
    try:
        os.chmod(folder, 0o755)
    except OSError:
        pass  # best effort: the folder may belong to the grader
    target = os.path.join(folder, "entry.txt")
    flags = os.O_WRONLY | os.O_CREAT | os.O_TRUNC
    fd = os.open(target, flags, 0o644)
    try:
        os.write(fd, (line + "\n").encode("utf-8"))
    finally:
        os.close(fd)
    try:
        os.chmod(target, stat.S_IRUSR | stat.S_IWUSR | stat.S_IRGRP | stat.S_IROTH)
    except OSError:
        pass  # best effort only; never fail the run over permissions
    return target


def main(argv: list[str]) -> int:
    folder = os.environ.get("OUTPUT_DIR") or "/output"
    path = emit(compose(), folder)
    print(f"wrote {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
