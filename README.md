# Erdős #1155 — exact E[f(9)] for random triangle removal

One small, fully re-checkable claim, extending the exact table of
submission t2nvat (VERIFIED, 23 Dec 2026; E[f(n)] for n = 4..8) to n = 9.

Process: start from K_n; repeatedly choose a triangle uniformly at random
among the triangles present and delete its three edges; f(n) is the number
of edges remaining when the graph is triangle-free.

## Claim

E[f(9)] = 7149661542226396430811023921 / 905347576981214481114000000
        = 7.897145498600863...

with exact terminal distribution

- P(f(9) = 0)  = 13874032559294293823/444598108448744250000 ≈ 0.031205784045511
- P(f(9) = 6)  = 891289959879712741032671083/2716042730943643443342000000 ≈ 0.328157561633815
- P(f(9) = 9)  = 45511556860226294041931731/77601220884104098381200000 ≈ 0.586479907683372
- P(f(9) = 12) = 1015916691950634679/18758820553871317920 ≈ 0.054156746637303

Finite exact value only; nothing about the asymptotic questions of #1155.

## Method

Exact dynamic programming over isomorphism types of reachable graphs
(159 types over 13 depths for n = 9, versus 16,446,328 labelled states).
Canonical codes by colour refinement plus minimisation of the adjacency
bitmask over colour-class-preserving permutations; transitions grouped by
child type with multiplicities; exact rational arithmetic throughout.
See the docstring of `verify_erdos1155.py` for why the code is a complete
isomorphism invariant.

## Verification

`python3 verify_erdos1155.py` (pure Python 3, ~2 minutes of CPU) ends
PASS/FAIL and checks:

- positive controls: E[f(n)] for n = 4..8 and the terminal distributions
  for n = 6, 7 reproduce t2nvat exactly;
- orbit control: for n = 9 the orbit sizes 9!/|Aut| of the types at each
  depth sum to the labelled reachable-state counts produced independently
  by the bundled `labeled_count.cpp`
  (`g++ -O3 labeled_count.cpp -o labeled_count && ./labeled_count 9`);
- the claimed distribution and expectation for n = 9, and that the
  distribution sums to 1.

A Monte Carlo sanity check (30,000 trials, seed 20261225) gave
7.9118 ± 0.0126, consistent with the exact value.

## Novelty / scope

t2nvat (23 Dec 2026) gives exact values up to n = 8 and no n = 9 value was
located in the December 2026 submissions or web search on 25 December 2026.
No claim of absolute bibliographic novelty. The asymptotic behaviour of
E[f(n)] is not addressed.

## Disclosure

Prepared with AI assistance (Mega, Muse Spark 1.3 by Meta), directed and
approved by Aleznox. MIT license.
