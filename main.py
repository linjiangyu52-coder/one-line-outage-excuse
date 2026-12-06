#!/usr/bin/env python3
"""One-line excuse for a production outage.

Writes the entry to /output/entry.txt (or $MAKEFUN_OUTPUT_DIR/entry.txt).
The excuse is a single line of 1-180 characters, as the competition gate
requires. The program checks its own output before exiting: length, a
single line, a single sentence, a recognisable piece of production in the
text, and a read-back that proves the file holds exactly the excuse.
"""

import os
import sys

EXCUSE = (
    "The health check kept passing because it was pinging staging, "
    "so production was down for forty minutes while the dashboard stayed calm."
)

# Production pieces the excuse must name at least one of, so the line
# reads as a real incident detail rather than a generic apology.
PRODUCTION_PIECES = ("health check", "staging", "production", "dashboard",
                     "cache", "cron", "migration", "deploy", "database")


def fail(message: str) -> int:
    print(f"error: {message}", file=sys.stderr)
    return 1


def main() -> int:
    excuse = EXCUSE.strip()
    if not excuse:
        return fail("excuse is empty")
    if len(excuse) > 180:
        return fail(f"excuse is {len(excuse)} chars, over the 180 limit")
    if "\n" in excuse or "\r" in excuse:
        return fail("excuse must be a single line")
    # One sentence: exactly one sentence-ending mark, at the very end.
    if sum(excuse.count(mark) for mark in ".!?") != 1 or not excuse.endswith("."):
        return fail("excuse must be exactly one sentence ending in a period")
    lowered = excuse.lower()
    if not any(piece in lowered for piece in PRODUCTION_PIECES):
        return fail("excuse names no recognisable piece of production")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    os.makedirs(out_dir, exist_ok=True)
    path = os.path.join(out_dir, "entry.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write(excuse + "\n")
    with open(path, "r", encoding="utf-8") as f:
        written = f.read()
    if written != excuse + "\n":
        return fail("read-back mismatch: entry.txt does not hold the excuse")
    print(f"wrote {len(excuse)} chars to {path}")
    print(excuse)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
