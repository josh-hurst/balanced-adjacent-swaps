# Exact balance on the permutahedron

**[Read the eight-page preprint](p62.pdf)** · [LaTeX source](p62.tex) · [Python companion](companion/README.md)

Project directed by [Josh Hurst](https://github.com/josh-hurst) · Version 1 · 25 December 2026

Can you visit every arrangement of a row of cards exactly once, return to the start, and swap each pair of neighboring *positions* equally often?

With three cards, alternate between swapping the left pair and the right pair.

```text
123 → 213 → 231 → 321 → 312 → 132 → 123
```

Each position pair is used three times. With four cards, no such tour exists. With five, a tour visits all 120 arrangements and uses each of the four neighboring pairs 30 times.

The preprint gives a construction for every number of cards $n \ge 2$ except four. Counting the move back to the start, each of the $n-1$ swaps occurs exactly $n!/(n-1)$ times. For four cards we show that the longest balanced simple cycle visits 18 of the 24 arrangements.

## Context

The question appears as P62 in [Torsten Mütze’s survey](https://doi.org/10.37236/11023). The survey records the outcomes at four and five. [Lauff and Tiemens](https://arxiv.org/abs/2507.19293v2) discuss the maximum equal count in Section 5.2. The proof here treats a row without a swap between its ends. It stands independently of a separate, unpublished argument from this project for more general sets of allowed swaps.

## Reproduce the examples

With Python 3.9 or newer, run the following from the repository root.

```sh
python3 -B companion/construct.py --emit 3
python3 -B companion/check.py
```

The first command prints the six swaps above, using 0 for the left pair and 1 for the right. The second checks the finite examples and the building blocks used in the proof. The general argument is in the paper.

To build the PDF locally with Tectonic, run `tectonic --untrusted p62.tex`.

## Contributions and status

Gemini Neon found the original construction. An OpenAI model developed the shorter proof and wrote the companion code. GPT-6.3 Astra prepared this release. A separate AI session reviewed an earlier version. Section 9 gives the details. This preprint has not undergone external peer review.
