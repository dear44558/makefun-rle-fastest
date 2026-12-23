"""Fastest run-length encoder (make.fun program/v1).

Reads the single /input/<id>.in file (one line of lowercase letters) and
writes the run-length encoding to /output/<id>.out: aaabbc -> a3b2c1.

Method choice, from local timing on 900k-letter lines: itertools.groupby
with a precomputed count-string table wins once runs average ~2 letters
or more; when nearly every run is a single letter, joining the letters
with "1" and collapsing the longer runs with one regex is several times
faster. A short sample estimates the run density and picks. The re
import is paid only on the regex path, where it is worth it.
MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR override the folders for testing.
"""

import os
from itertools import groupby
from operator import ne

COUNTS = [str(i) for i in range(10000)]


def encode(s):
    sample = s[:8192]
    if len(sample) > 64 and sum(map(ne, sample, sample[1:])) > len(sample) * 0.58:
        # Mostly single-letter runs: mark every letter with a 1, then
        # collapse each run of the same letter into letter + count.
        import re

        return re.sub(
            r"(?P<c>.)1(?:(?P=c)1)+",
            lambda m: m.group(1) + str(len(m.group(0)) // 2),
            "1".join(s) + "1",
        )
    out = []
    append = out.append
    counts = COUNTS
    for letter, group in groupby(s):
        n = len(list(group))
        append(letter + (counts[n] if n < 10000 else str(n)))
    return "".join(out)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    name = os.listdir(in_dir)[0]
    with open(os.path.join(in_dir, name), "rb") as fh:
        s = fh.read().decode("ascii").strip()
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, name[:-2] + "out"), "w") as fh:
        fh.write(encode(s) + "\n")


if __name__ == "__main__":
    main()
