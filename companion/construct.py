#!/usr/bin/env python3
"""Balanced adjacent position swaps. No data files or third-party modules.

python3 -B construct.py                  # bounded verification
python3 -B construct.py --emit 6         # all 720 swaps, including closure
python3 -B construct.py --emit 30 --limit 32
python3 -B construct.py --at 30 -1       # last edge, without walking to it

Indices are zero based. Words act on the one-line identity from left to right.
The stream walks the seven horizontal segments directly. The verifier also
builds and walks the undirected graph made by editing the original edges.
The count-difference formula is not needed to generate the words.
"""
import argparse
from collections import Counter
from math import factorial


def require(test, description):
    if not test:
        raise ValueError(description)


def digits(s):
    return tuple(map(int, s))


SEED = digits("010121012121") * 2                # C_4, unbalanced
FIVE = digits("010210123023202313031213") * 5
SMALL = {2: (0, 0), 3: (0, 1) * 3, 5: FIVE}
FOUR_R6 = digits("010102010212120212")


def core(m):
    """Stream the unmodified C_m by finding the active insertion sweep.

    At a sweep's final offset its move is inherited from the next lower
    level, shifted one place when its row number is even. Only these final
    offsets require another division. This never recurses or stores the word.
    """
    require(m >= 4, "C_m starts at m=4")
    for pos in range(factorial(m)):
        size, shift = m, 0
        while size > 4:
            pos, r = divmod(pos, size)
            if r < size - 1:
                yield shift + (r if pos % 2 else size - 2 - r)
                break
            shift += 1 - pos % 2
            size -= 1
        else:
            yield shift + SEED[pos]


def exit_color(n, k, s):
    return s if k % 2 else s + 2 - n % 2


def small_plan(n, k):
    """A tuple of (row, lower cut, upper cut) triples in block k."""
    if n == 6:
        if k < 9:
            return ((0, 4, 2),)
        if k < 12:
            return ((1, 1, 4),)
        if k < 15:
            return ((2, 1, 0),)
        if k < 21:
            return ((2, 2, 0),)
        return ()
    require(n == 7, "small plan needs n=6 or 7")
    if k < 48:
        return ((0, 3 if k < 45 else 4, 5), (3, 3 if k < 15 else 2, 1))
    if k < 114:
        return ((2, 1, 4),)
    return ()


def paired_plans(n, t):
    """Return the prescriptions for corresponding first- and second-half blocks."""
    require(n >= 8 and 0 <= t < n - 1, "out of range pair")
    if n == 8:
        if t <= 1:
            return ((1, t, 6), (4, 4, 2)), ()
        if t <= 4:
            return ((0, 4, 2),), ((1, 0, 6), (4, t, 1))
        return ((0, 4, 2), (3, 0, t)), ()

    p = (n - 1) % 2
    q, z = n - 3 - p, t - p
    if q == 6:
        if z <= 0:
            left, right = [(0, z, 2)], [(2, 1, 7), (5, 5, 3)]
        elif z == 1:
            left, right = [(0, 3, 4), (3, 7, 1)], [(2, 1, 4), (5, 5, 1)]
        else:
            left, right = [(0, 3, max(5, z))], [(2, 1, 7), (5, min(5, z), 1)]
    else:
        rules = [(0, 3, q - 1), (q - 2, 1, 5),
                 (2, 1, max(4, z)), (4, min(4, z), 7)]
        rules.extend((g, g, g + 3) for g in range(6, q - 3, 2))
        left = [item for item in rules if item[0] % 4 == 0]
        right = [item for item in rules if item[0] % 4 == 2]
    return tuple(tuple((g + p, a + p, b + p) for g, a, b in part)
                 for part in (left, right))


def vertex(n, j, c):
    """Increasing filler values stand for an arbitrary fixed lower permutation."""
    w = list(range(1, n - 1))
    w.insert(j, n - 1)
    w.insert(c, n)
    return tuple(w)


def swap(w, i):
    require(0 <= i < len(w) - 1, "illegal generator")
    return w[:i] + (w[i + 1], w[i]) + w[i + 2:]


def edge_color(u, v):
    require(len(u) == len(v), "unequal sizes")
    i = next((i for i, pair in enumerate(zip(u, v)) if pair[0] != pair[1]), -1)
    if i < 0 or swap(u, i) != v:
        raise ValueError(f"not an ordinary adjacent swap: {u}, {v}")
    return i


def check_plan(n, plan):
    occupied = set()
    for g, a, b in plan:
        require(0 <= g <= n - 4 and 0 <= a <= n - 2 and 0 <= b <= n - 2,
                "row or cut outside the grid")
        require(a != b and (a < b) == ((g + n) % 2 == 1), "wrong order of cuts")
        require(a not in (g + 1, g + 2) and b not in (g, g + 1), "missing rung")
        rows = {g, g + 1, g + 2}
        require(not occupied.intersection(rows), "overlapping triples")
        occupied.update(rows)


def block_word(n, plan):
    """Walk the block in the direction of increasing position of n-1.

    Build the original snake as an undirected graph, edit its edges, and check
    endpoints, degrees, connectivity, coverage and physical labels independently.
    """
    # Keep the validated data, even for single-use iterators of iterators.
    plan = tuple(tuple(triple) for triple in plan)
    check_plan(n, plan)
    snake = [(j, c) for j in range(n - 1)
             for c in (range(n) if (j + n) % 2 == 0 else range(n - 1, -1, -1))]
    adj = {u: set() for u in snake}

    def join(u, v):
        require(v not in adj[u], "duplicate edge")
        adj[u].add(v)
        adj[v].add(u)

    for u, v in zip(snake, snake[1:]):
        join(u, v)
    for g, a, b in plan:
        for j, h in ((g, b), (g + 1, a)):
            for row in (j, j + 1):
                u, v = (row, h), (row, h + 1)
                adj[u].remove(v)
                adj[v].remove(u)
            for c in (h, h + 1):
                join((j, c), (j + 1, c))

    start, end = snake[0], snake[-1]
    require(start == (0, 0 if n % 2 == 0 else n - 1) and end == (n - 2, n - 1),
            "wrong block endpoints")
    require(all(len(neighbors) == (1 if u in (start, end) else 2)
                for u, neighbors in adj.items()), "wrong degrees")
    u, seen, word = start, {start}, []
    while u != end:
        choices = adj[u] - seen
        require(len(choices) == 1, "ambiguous or interrupted path")
        v = next(iter(choices))
        word.append(edge_color(vertex(n, *u), vertex(n, *v)))
        seen.add(v)
        u = v
    require(len(seen) == n * (n - 1), "detached cycle")
    return tuple(word)


def block_stream(n, plan, reverse):
    """Yield internal swaps without allocating a full block graph."""
    plan = tuple(tuple(triple) for triple in plan)
    check_plan(n, plan)
    offsets = range(n * (n - 1))
    if reverse:
        offsets = offsets[::-1]
    u = vertex(n, *coordinate(n, plan, offsets[0]))
    for r in offsets[1:]:
        v = vertex(n, *coordinate(n, plan, r))
        yield edge_color(u, v)
        u = v


def construction(n):
    """Stream the full cyclic transition word without storing past blocks."""
    if n in SMALL:
        yield from SMALL[n]
        return
    require(n >= 6, "need n >= 2 other than 4")
    half = factorial(n - 2) // 2
    for k, s in enumerate(core(n - 2)):
        t = exit_color(n, k, s)
        plan = small_plan(n, k) if n < 8 else paired_plans(n, t)[int(k >= half)]
        yield from block_stream(n, plan, reverse=(k % 2 == 0))
        yield t


def core_at(m, k):
    """Lower permutation and its outgoing generator from mixed-radix digits."""
    digits_to_insert = []
    for size in range(m, 4, -1):
        k, r = divmod(k, size)
        digits_to_insert.append((size, k % 2, r))
    w = (1, 2, 3, 4)
    for color in SEED[:k]:
        w = swap(w, color)
    s = SEED[k]
    for size, odd, r in reversed(digits_to_insert):
        j = r if odd else size - 1 - r
        w = w[:j] + (size,) + w[j:]
        if r == size - 1:
            s += 1 - odd
        else:
            s = j if odd else j - 1
    return w, s


def coordinate(n, plan, offset):
    """Offset in the forward path. The proof uses these same seven intervals."""
    j, rank = divmod(offset, n)
    last = n - 1
    for g, a, b in plan:
        if g <= j <= g + 2:
            r = offset - g * n
            reflect = a > b
            if reflect:
                a, b = last - 1 - a, last - 1 - b
            segments = ((0, last, b + 1), (1, b + 1, last), (2, last, a + 1),
                        (1, a + 1, b), (0, b, 0), (1, 0, a), (2, a, 0))
            for row, start, stop in segments:
                length = abs(stop - start) + 1
                if r < length:
                    c = start + (r if stop >= start else -r)
                    return g + row, last - c if reflect else c
                r -= length
            raise ValueError("rank outside replacement")
    return j, rank if (j + n) % 2 == 0 else last - rank


def unrank(n, index):
    """The permutation at this cyclic index. No scan of preceding blocks."""
    require(n >= 2 and n != 4, "need n >= 2 other than 4")
    size = factorial(n)
    index %= size
    if n in SMALL:
        w = tuple(range(1, n + 1))
        for i in SMALL[n][:index]:
            w = swap(w, i)
        return w
    block = n * (n - 1)
    k, r = divmod(index, block)
    base, s = core_at(n - 2, k)
    t = exit_color(n, k, s)
    plan = small_plan(n, k) if n < 8 else paired_plans(n, t)[int(2 * index >= size)]
    j, c = coordinate(n, plan, r if k % 2 else block - 1 - r)
    w = list(base)
    w.insert(j, n - 1)
    w.insert(c, n)
    return tuple(w)


def cycle_counts(n, word, length=None):
    """Only for small witnesses. Check distinct vertices before every step."""
    if length is None:
        length = factorial(n)
    start = w = tuple(range(1, n + 1))
    seen, counts = set(), [0] * (n - 1)
    for i in word:
        require(w not in seen, "repeated vertex")
        seen.add(w)
        w = swap(w, i)
        counts[i] += 1
    require(w == start, "cycle did not close")
    require(len(seen) == length, "wrong number of vertices")
    return tuple(counts)


def balanced(n, word, r=None):
    if r is None:
        r = n * factorial(n - 2)
    require(cycle_counts(n, word, r * (n - 1)) == (r,) * (n - 1), "unequal counts")


def four_check():
    """Exhaust all paths based at 1234 with no generator used over eight times."""
    start = (1, 2, 3, 4)
    used, seen = [0] * 3, {start}

    def visit(u):
        for i in range(3):
            if used[i] == 8:
                continue
            v = swap(u, i)
            if v == start:
                if len(seen) == 24:
                    return True
            elif v not in seen:
                seen.add(v)
                used[i] += 1
                if visit(v):
                    return True
                used[i] -= 1
                seen.remove(v)
        return False

    require(not visit(start), "unexpected balanced Hamilton cycle on S_4")
    balanced(4, FOUR_R6, 6)


def check_exits(n):
    """Compare both actual endpoints with the physically swapped next filler."""
    # 1..n-2 is the lower permutation. A swap of its positions i,i+1
    # is realized here by interchanging the two labels i+1, i+2.
    for k, endpoint in ((0, (0, 0 if n % 2 == 0 else n - 1)), (1, (n - 2, n - 1))):
        u = vertex(n, *endpoint)
        for s in range(n - 3):
            v = tuple(s + 2 if x == s + 1 else s + 1 if x == s + 2 else x for x in u)
            require(edge_color(u, v) == exit_color(n, k, s), "exit mismatch")


def check_inversion():
    """Consecutive values on the inverse listing vs named pairs on the same listing."""
    w = tuple(range(1, 6))
    named = Counter()
    for i in FIVE:
        named[tuple(sorted(w[i:i + 2]))] += 1
        v = swap(w, i)
        inv = tuple(w.index(j) + 1 for j in range(1, 6))
        other_inv = tuple(v.index(j) + 1 for j in range(1, 6))
        transposed = tuple(i + 2 if x == i + 1 else i + 1 if x == i + 2 else x for x in inv)
        require(transposed == other_inv, "inverse did not preserve the color")
        w = v
    require((named[1, 2], named[1, 3]) == (8, 16), "named-pair control")


def check_pair(n, t, parts):
    counts = Counter({t: 2})
    for plan in parts:
        word = block_word(n, plan)
        counts.update(word)
        require(word == tuple(block_stream(n, plan, False)), "forward block")
        require(word[::-1] == tuple(block_stream(n, plan, True)), "reversed block")
    require(counts == Counter({i: 2 * n for i in range(n - 1)}),
            f"failed pair for n={n}, t={t}")


def reject(f, *args):
    try:
        f(*args)
    except ValueError:
        return
    raise AssertionError(f"{f.__name__} accepted a corrupted case")


def check_access(n):
    """Test internal steps, entry and exit around the two seams and inside a half."""
    size = factorial(n)
    B = n * (n - 1)
    F = size // B
    for k in (0, 1, F // 3, F // 2 - 1, F // 2, F // 2 + 1, F - 2, F - 1):
        base, s = core_at(n - 2, k)
        require(swap(base, s) == core_at(n - 2, (k + 1) % F)[0], "lower seam")
        require(s == core_at(n - 2, (k + F // 2) % F)[1], "unequal paired symbols")
        t = exit_color(n, k, s)
        plan = small_plan(n, k) if n < 8 else paired_plans(n, t)[int(k >= F // 2)]
        w = block_word(n, plan)
        moves = (w if k % 2 else w[::-1]) + (t,)
        for r in (0, 1, n - 1, B // 2, B - 2, B - 1):
            pos = k * B + r
            require(swap(unrank(n, pos), moves[r]) == unrank(n, pos + 1), "direct lookup")
    require(unrank(n, size) == tuple(range(1, n + 1)), "origin mismatch")


def tests():
    require(cycle_counts(4, SEED) == (6, 12, 6), "invalid seed")
    four_check()
    print("n=4: unbalanced seed valid, r=8 excluded by search, r=6 witness valid")
    for n in (2, 3, 5, 6, 7, 8):
        balanced(n, construction(n))
        w = tuple(range(1, n + 1))
        for pos, i in enumerate(construction(n)):
            require(unrank(n, pos) == w, "lookup differs from stream")
            w = swap(w, i)
        print(f"n={n}: {factorial(n)} distinct vertices, cyclic, {n * factorial(n-2)} per color")
    for n, expected in ((6, (0, 6, 3, 0, 3)), (7, (12, 6, 27, 0, 15, 0))):
        old = tuple(core(n - 2))
        h = len(old) // 2
        require(h % 2 == 0 and old[:h] == old[h:], "core halves")
        exits = Counter(exit_color(n, k, s) for k, s in enumerate(old[:h]))
        require(tuple(exits[i] for i in range(n - 1)) == expected, "small exit table")
        counts = Counter()
        for k, s in enumerate(old):
            plan = small_plan(n, k)
            word = block_word(n, plan)
            require(tuple(block_stream(n, plan, False)) == word, "small forward block")
            require(tuple(block_stream(n, plan, True)) == word[::-1], "small reverse block")
            counts.update(word)
            counts[exit_color(n, k, s)] += 1
        require(set(counts.values()) == {n * factorial(n - 2)}, "small block table")
    check_inversion()
    for n in (*range(6, 19), 23, 24, 31, 32):
        check_exits(n)
        check_access(n)
        if n < 8:
            continue
        for t in range(n - 1):
            check_pair(n, t, paired_plans(n, t))
    print("Direct lookup agrees with small streams and sampled internal, halfway and closing edges")
    print("Both exit orientations valid. Inverse labels agree. Named pairs (1,2)/(1,3): 8/16")
    print("Every exit color checked on reconstructed block pairs for n=8..18,23,24,31,32")
    reject(balanced, 5, FIVE[:-1])
    reject(balanced, 4, SEED)
    reject(balanced, 3, (0, 0, 1, 1, 0, 1))
    reject(edge_color, (1, 2, 3, 4), (4, 2, 3, 1))
    reject(block_word, 11, ((0, 3, 7), (2, 1, 4)))
    reject(block_word, 11, ((2, 1, 3),))
    reject(block_word, 11, ((2, 5, 1),))
    reject(check_pair, 11, 1, paired_plans(11, 2))
    reject(check_pair, 12, 0, paired_plans(12, 1))
    print("Negative controls rejected: closure, balance, repeats, wrap, overlap, cuts, wrong exits")


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--at", nargs=2, type=int, metavar=("N", "INDEX"),
                      help="show one cyclic edge by zero-based index, -1 is the closing edge")
    mode.add_argument("--emit", type=int, metavar="N", help="stream zero-based swaps of S_N")
    parser.add_argument("--limit", type=int, metavar="K", help="emit only the first K swaps")
    args = parser.parse_args()
    if args.emit is None and args.limit is not None:
        parser.error("--limit needs --emit")
    if args.at is not None:
        n, index = args.at
        if n < 2 or n == 4:
            parser.error("use N >= 2 other than 4")
        u, v = unrank(n, index), unrank(n, index + 1)
        print(f"{u} --s_{edge_color(u, v)}--> {v}")
    elif args.emit is None:
        tests()
    elif args.emit < 2 or args.emit == 4 or (args.limit is not None and args.limit < 0):
        parser.error("use N >= 2 other than 4, and a nonnegative limit")
    else:
        stream = construction(args.emit)
        if args.limit is not None:
            # range is lazy and its end may exceed the platform index limit.
            stream = (i for _, i in zip(range(args.limit), stream))
        for i in stream:
            print(i)


if __name__ == "__main__":
    main()
