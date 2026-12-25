#!/usr/bin/env python3
"""Run the mathematical checks plus the publication-copy regressions, offline."""
from collections import Counter
from itertools import islice
from math import factorial
from pathlib import Path
import subprocess
import sys

import construct as c


def command(*args):
    return subprocess.run([sys.executable, "-B", str(Path(c.__file__).resolve()), *args],
                          capture_output=True, text=True, check=True, timeout=15).stdout


def regressions():
    plan = ((0, 4, 2),)
    expected = c.block_word(6, plan)
    for make_plan in (lambda: iter(plan), lambda: (iter(item) for item in plan)):
        c.require(c.block_word(6, make_plan()) == expected, "exhausted switch iterator")
        for reverse in (False, True):
            stream = c.block_stream(6, make_plan(), reverse)
            c.require(tuple(stream) == (expected[::-1] if reverse else expected),
                      "exhausted switch iterator in stream")
    c.require(Counter(expected) == Counter(dict(enumerate((8, 7, 5, 5, 4)))),
              "edited six-symbol block")
    c.require(command("--emit", "2", "--limit", str(sys.maxsize + 1)) == "0\n0\n",
              "limit above the platform index maximum")
    c.require(command("--emit", "6", "--limit", "0") == "", "zero-length prefix")
    # This probe costs one mixed-radix lookup, not a traversal of a large graph.
    c.require(next(c.core(1008)) == 1006, "deep sweep")
    c.require(command("--emit", "1010", "--limit", "3") == "1008\n1007\n1006\n",
              "nonrecursive prefix")
    print("Regressions passed for one-shot plans, oversized limits and deep streams.")


def reference_lifts():
    # An explicit small lift checks the iterative carry rule and every lookup
    # through C_7. The seed starts unmodified, as required in the proof.
    word = c.SEED
    for m in range(4, 8):
        if m > 4:
            following = []
            for k, s in enumerate(word):
                following.extend(range(m-1) if k % 2 else range(m-2, -1, -1))
                following.append(s if k % 2 else s+1)
            word = tuple(following)
        c.require(tuple(c.core(m)) == word, "core stream")
        w = tuple(range(1, m+1))
        for k, s in enumerate(word):
            c.require(c.core_at(m, k) == (w, s), "core direct lookup")
            w = c.swap(w, s)
        c.require(w == tuple(range(1, m+1)), "unmodified lift did not close")
    print("Iterative core and mixed-radix lookup agree with literal lifts for m=4..7.")


def printed_words():
    def records(n, word, normalized=False):
        w = tuple(range(1, n+1))
        for s in word:
            row = tuple((x - w[0]) % n for x in w[1:]) if normalized else w
            yield "".join(map(str, row))
            w = c.swap(w, s)
    c.require(len(set(records(5, c.FIVE[:24], True))) == 24, "orbit representatives")
    c.require(c.unrank(5, 24) == (5, 1, 2, 3, 4), "orbit shift")
    c.require(c.core_at(4, 12)[0] == (4, 3, 2, 1), "seed midpoint")
    for name, strings in (("four-symbol witness", records(4, c.FOUR_R6)),
                          ("five-symbol normalized rows", records(5, c.FIVE[:24], True)),
                          ("first half of the seed", records(4, c.SEED[:12]))):
        print(name, " ".join(strings))


def illustrative_pair():
    # The worked illustration in the paper has n=11, exit color 2.
    first, second = c.paired_plans(11, 2)
    c.require(set(first) == {(0, 3, 7), (4, 2, 7)}
              and set(second) == {(2, 1, 4), (6, 1, 5)}, "example triples")
    c.check_pair(11, 2, (first, second))
    # Locate the first instance of this exit without enumerating C_9.
    k = next(k for k, s in enumerate(islice(c.core(9), 32)) if c.exit_color(11, k, s) == 2)
    h = factorial(9) // 2
    c.require((k, k+h) == (5, 181445), "illustrated block numbers")
    printed = ((12, 14, 9, 10, 12, 12, 12, 8, 10, 11),
               (10, 8, 13, 12, 10, 10, 10, 14, 12, 11))
    for block, vector in zip((k, k+h), printed):
        start = 110 * block
        w = c.unrank(11, start)
        t = c.exit_color(11, block, c.core_at(9, block)[1])
        c.require(t == 2, "example exit")
        plan = (first, second)[int(block >= h)]
        path = c.block_word(11, plan)
        counts = Counter(path + (t,))
        c.require(tuple(counts[i] for i in range(10)) == vector, "printed count vector")
        for j, label in enumerate((path if block % 2 else path[::-1]) + (t,)):
            w = c.swap(w, label)
            c.require(w == c.unrank(11, start+j+1), "example step")
    print(f"Worked example n=11: blocks {k} and {k+h} use each color 22 times together.")


if __name__ == "__main__":
    c.tests()
    regressions()
    reference_lifts()
    printed_words()
    illustrative_pair()
