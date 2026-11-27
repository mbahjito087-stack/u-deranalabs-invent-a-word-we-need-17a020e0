#!/usr/bin/env python3
"""Invent a Word We Need: textpectation.

A brand-new English word for a feeling that has no name yet:
textpectation, the letdown when someone types for five minutes and
then replies with just "ok". The word is sayable, spellable and
memorable, and its definition lands in one reading. The line is fixed
below; the program writes it, exactly as written, to ``entry.txt``
under the output directory the harness names (``$MAKEFUN_OUTPUT_DIR``,
falling back to ``/output``), then proves the file holds exactly it.

The bounty allows 1 to 140 characters in one line. The program checks
the length, that there is no newline, and that the line is not blank,
writes the file, reads it back, and compares bytes, decoded text and
length before reporting success. No network, no clock, no randomness:
the same input always produces the same file.
"""

from __future__ import annotations

import hashlib
import os
import sys
from pathlib import Path

LINE = (
    "textpectation (n.) \u2014 the letdown when someone types for five "
    "minutes, then replies with just 'ok'."
)
DEST_NAME = "entry.txt"
MIN_CHARS = 1
MAX_CHARS = 140


def die(message: str) -> int:
    """Report a problem on stderr and return the failing exit code."""
    print(f"error: {message}", file=sys.stderr)
    return 1


def problems(text: str) -> list[str]:
    """List every way the line breaks the bounty's gate, if any."""
    found: list[str] = []
    if "\n" in text or "\r" in text:
        found.append("entry must be a single line")
    if any(ord(ch) < 0x20 and ch != "\t" for ch in text):
        found.append("entry holds a control character")
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        found.append(
            f"entry is {len(text)} characters, "
            f"must be {MIN_CHARS}-{MAX_CHARS}"
        )
    if not text.strip():
        found.append("entry must not be only whitespace")
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        found.append("entry is not valid UTF-8")
    return found


def run() -> int:
    """Write the line to entry.txt, then read it back and check it."""
    bad = problems(LINE)
    if bad:
        return die("; ".join(bad))

    out_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out_dir.mkdir(parents=True, exist_ok=True)
    dest = out_dir / DEST_NAME
    payload = LINE.encode("utf-8")
    dest.write_bytes(payload)

    back = dest.read_bytes()
    if back != payload:
        return die("entry.txt differs from the line after writing")
    decoded = back.decode("utf-8")
    if decoded != LINE or len(decoded) != len(LINE):
        return die("entry.txt does not match the line after writing")

    digest = hashlib.sha256(back).hexdigest()
    print(f"wrote {dest} ({len(LINE)} chars, one line, sha256 {digest})")
    return 0


if __name__ == "__main__":
    raise SystemExit(run())
