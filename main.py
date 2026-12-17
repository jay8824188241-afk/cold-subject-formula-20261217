#!/usr/bin/env python3
"""Emit a reusable cold-email subject-line formula plus one filled example.

The entry is deliberately audited before it is written: the formula must
expose a small set of named slots, the whole text must stay under the
40-word brief, and the gate limits (1-280 characters, non-blank) must hold.
"""

import os
import re
import sys

FORMULA = (
    "Formula: [Name], [observed leak] at [company] "
    "— [minutes]-min fix, like [peer]'s [result]?"
)
EXAMPLE = (
    "Example: Maya, checkout abandonment hit 71% at Fernly "
    "— 12-min fix, like Northwind's 9% lift?"
)
ENTRY = FORMULA + "\n" + EXAMPLE

SLOT_PATTERN = re.compile(r"\[([^\]]+)\]")
MAX_WORDS = 39          # brief says under 40 words in total
MAX_CHARS = 280         # gate ceiling
MIN_SLOTS, MAX_SLOTS = 3, 6


def audit(text):
    """Return a list of problems; an empty list means the entry is sound."""
    problems = []
    if not text.strip():
        problems.append("entry is blank")
    if not 1 <= len(text) <= MAX_CHARS:
        problems.append(f"length {len(text)} outside 1-{MAX_CHARS}")
    words = text.replace("—", " ").split()
    if len(words) > MAX_WORDS:
        problems.append(f"{len(words)} words exceeds {MAX_WORDS}")
    lines = text.splitlines()
    if len(lines) != 2:
        problems.append("entry must be exactly formula line + example line")
    slots = SLOT_PATTERN.findall(lines[0]) if lines else []
    if not MIN_SLOTS <= len(slots) <= MAX_SLOTS:
        problems.append(f"{len(slots)} slots outside {MIN_SLOTS}-{MAX_SLOTS}")
    if len(set(slots)) != len(slots):
        problems.append("duplicate slot names")
    if len(lines) == 2 and SLOT_PATTERN.search(lines[1]):
        problems.append("example still contains an unfilled slot")
    if "!" in text:
        problems.append("exclamation mark reads as spam")
    return problems


def main(argv):
    problems = audit(ENTRY)
    if problems:
        for problem in problems:
            print(f"audit failed: {problem}", file=sys.stderr)
        return 1
    destination = argv[1] if len(argv) > 1 else "/output/entry.txt"
    folder = os.path.dirname(os.path.abspath(destination))
    os.makedirs(folder, exist_ok=True)
    with open(destination, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(ENTRY)
    print(f"wrote {len(ENTRY)} chars, "
          f"{len(ENTRY.replace(chr(8212), ' ').split())} words "
          f"to {destination}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
