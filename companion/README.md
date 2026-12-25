# Reproducing the permutation cycles

These two Python files form a self-contained companion to the preprint. Gemini Neon generated the original classification and construction in this project. An OpenAI language model developed the shorter proof from that argument and prepared the manuscript and this implementation. The proof is independent of these finite tests.

Use standard Python 3.9 or newer with no third-party packages. The preparation run used Python 3.15.2. Run from the companion directory.

~~~sh
python3 -B check.py
~~~

This runs the bounded mathematical suite in [construct.py](construct.py), then the additional comparisons and regression tests in [check.py](check.py). A successful run exits with zero. Failures raise an exception. No downloads or data files are needed.

## Examples

~~~sh
python3 -B construct.py --emit 3
python3 -B construct.py --emit 6 --limit 12
python3 -B construct.py --at 12 -1
python3 -B construct.py --at 11 550
~~~

* The first command prints 0, 1, 0, 1, 0, 1, one integer per line. Begin with the identity. Generator $i$ exchanges the entries at zero-based positions $i$ and $i+1$. All full streams include the move back to the identity.
* The second command prints just twelve moves. An unrestricted stream contains $n!$ moves. Use a short limit for large sizes.
* The third command returns the last edge of the 12-symbol cycle. It takes the word beginning 1,3,2,4 and ending 5 through 12 to the identity by generator 1.
* The last command starts block 5 of the example on page 5. Its partner is block 181445. Each block consists of 110 steps including its exit. The checker compares every step in these two blocks and their two printed count vectors.

For a Python caller, use `construction(n)` to iterate over colors and `unrank(n, i)` to obtain the permutation before step $i$, interpreted modulo $n!$. Values range from 1 to $n$. The full-listing API excludes $n=4$. The separate word `FOUR_R6` gives the 18-step witness. For $n=2$ the unique edge is counted twice.

## What the checks establish

The generator streams the lower-order word using iterative division and traverses the switched rows by their seven intervals. Direct access reconstructs the lower permutation from mixed-radix digits and uses the same interval lookup. These two paths share code. The verifier additionally constructs the undirected graph of a block, replaces actual edges, checks the endpoints and all degrees, walks it to rule out disconnected components, and compares both traversal directions with the stream.

The suite checks all vertices and the closing edge for $n=2,3,5,6,7,8$, excludes eight uses per generator at four symbols by exhaustive search, and checks the 18-step witness. It tests both block paths for every exit label at $n=8,\ldots,18,23,24,31,32$, compares explicit lifts through $C_7$, and prints the short certificates. Negative controls include a first–last swap, bad closure, early return, illegal or overlapping switches and incorrect exit colors.

Three regressions exercise single-use input iterators, a limit above the interpreter's platform index maximum, and a prefix at $n=1010$ without recursion. The last test emits only three moves. It does not build the million-vertex block graph. The direct path and generator still use finite memory and time. Large full cycles are intrinsically expensive. The graph checker builds one $n(n-1)$-vertex block and the small full-cycle checker stores visited permutations.
