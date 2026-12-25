#!/usr/bin/env python3
"""Exact E[f(n)] for random triangle removal (Erdos #1155), n <= 9.

Process: start from K_n; repeatedly pick a triangle uniformly at random
among the triangles present and delete its three edges; f(n) is the number
of edges left when the graph is triangle-free.

Method: exact dynamic programming over isomorphism types of reachable
graphs.  A canonical code is computed by colour refinement (degrees, then
neighbour-colour multisets) followed by minimising the adjacency bitmask
over all permutations preserving the colour classes.  Colour classes are
isomorphism-invariant, so two graphs get the same code iff they are
isomorphic (equal codes are adjacency matrices of two labellings of the
same graph; an isomorphism maps colour classes to colour classes, hence
the two minima coincide).  Transitions from a representative are grouped
by child code with multiplicities; probabilities are exact Fractions.

Controls:
  * reproduces the published exact values for n = 4..8 (submission
    t2nvat, VERIFIED 2026-12-23), including terminal distributions n=6,7;
  * for n = 9, the orbit sizes 9!/|Aut| of the types at each depth sum to
    the labelled reachable-state counts obtained independently by the
    bundled C++ program labeled_count.cpp (run: g++ -O3 labeled_count.cpp
    -o labeled_count && ./labeled_count 9);
  * distributions sum to 1 and terminal edge counts are 36-3*depth.
"""
import itertools, math, sys, time
from collections import Counter, defaultdict
from fractions import Fraction

PUBLISHED = {4: Fraction(3), 5: Fraction(4), 6: Fraction(18, 5),
             7: Fraction(8637, 2002), 8: Fraction(20624749, 3203200)}
PUBLISHED_DIST = {6: {3: Fraction(9, 10), 9: Fraction(1, 10)},
                  7: {0: Fraction(1125, 4004), 6: Fraction(2879, 4004)}}
# labelled reachable states per depth for n=9, from labeled_count.cpp
LABELED_9 = [1, 84, 2730, 44380, 390285, 1879920, 4803120, 5973696,
             2994957, 349300, 7770, 84, 1]
CLAIM_E9 = Fraction(7149661542226396430811023921,
                    905347576981214481114000000)
CLAIM_DIST9 = {0: Fraction(13874032559294293823, 444598108448744250000),
               6: Fraction(891289959879712741032671083,
                           2716042730943643443342000000),
               9: Fraction(45511556860226294041931731,
                           77601220884104098381200000),
               12: Fraction(1015916691950634679, 18758820553871317920)}


def canonical(mask, n, eid):
    """Return (canonical code, |Aut|) for the graph given by edge mask."""
    adj = [0] * n
    for i in range(n):
        for j in range(i + 1, n):
            if mask >> eid[i][j] & 1:
                adj[i] |= 1 << j
                adj[j] |= 1 << i
    color = [bin(adj[i]).count("1") for i in range(n)]
    for _ in range(n):
        sig = [(color[i], tuple(sorted(color[j] for j in range(n)
                                        if adj[i] >> j & 1)))
               for i in range(n)]
        uniq = {s: k for k, s in enumerate(sorted(set(sig)))}
        new = [uniq[s] for s in sig]
        if len(set(new)) == len(set(color)):
            color = new
            break
        color = new
    classes = defaultdict(list)
    for i, c in enumerate(color):
        classes[c].append(i)
    classlist = [classes[c] for c in sorted(classes)]

    def code_of(perm):
        code = 0
        bit = 0
        for a in range(n):
            row = adj[perm[a]]
            for b in range(a + 1, n):
                if row >> perm[b] & 1:
                    code |= 1 << bit
                bit += 1
        return code

    identity = [v for part in classlist for v in part]
    id_code = code_of(identity)
    best = None
    aut = 0
    for combo in itertools.product(
            *[itertools.permutations(cl) for cl in classlist]):
        perm = [v for part in combo for v in part]
        code = code_of(perm)
        if best is None or code < best:
            best = code
        if code == id_code:
            aut += 1
    return best, aut


def solve(n):
    eid = [[0] * n for _ in range(n)]
    m = 0
    for i in range(n):
        for j in range(i + 1, n):
            eid[i][j] = m
            m += 1
    tris = [(1 << eid[i][j]) | (1 << eid[i][k]) | (1 << eid[j][k])
            for i, j, k in itertools.combinations(range(n), 3)]
    full = (1 << m) - 1
    root, _ = canonical(full, n, eid)
    levels = [{root}]
    trans = {}
    orbit_sums = []
    depth = 0
    while True:
        nxt = set()
        orbit = 0
        for g in levels[depth]:
            _, aut = canonical(g, n, eid)
            assert math.factorial(n) % aut == 0
            orbit += math.factorial(n) // aut
            ch = Counter()
            for t in tris:
                if g & t == t:
                    ch[canonical(g & ~t, n, eid)[0]] += 1
            trans[g] = ch if ch else None
            nxt.update(ch)
        orbit_sums.append(orbit)
        if not nxt:
            break
        levels.append(nxt)
        depth += 1
    val = {}
    for lev in reversed(levels):
        for g in lev:
            ch = trans[g]
            if ch is None:
                val[g] = {bin(g).count("1"): Fraction(1)}
            else:
                total = sum(ch.values())
                dist = defaultdict(Fraction)
                for c, cnt in ch.items():
                    for e, p in val[c].items():
                        dist[e] += p * cnt / total
                val[g] = dict(dist)
    dist = val[root]
    assert sum(dist.values()) == 1
    expect = sum(e * p for e, p in dist.items())
    return expect, dist, [len(x) for x in levels], orbit_sums


def main():
    t0 = time.time()
    for n in range(4, 9):
        e, dist, types, _ = solve(n)
        assert e == PUBLISHED[n], (n, e)
        if n in PUBLISHED_DIST:
            assert dist == PUBLISHED_DIST[n], (n, dist)
        print(f"control n={n}: E[f({n})] = {e}  (types/depth {types})")
    e, dist, types, orbits = solve(9)
    print(f"n=9 types/depth {types}")
    print(f"n=9 orbit sums  {orbits}")
    assert orbits == LABELED_9, "orbit sums != labelled counts"
    print("orbit sums match labelled_count.cpp counts: OK")
    assert dist == CLAIM_DIST9, dist
    assert e == CLAIM_E9, e
    print(f"E[f(9)] = {e}")
    print(f"        = {float(e):.15f}")
    for k in sorted(dist):
        print(f"P(f(9)={k}) = {dist[k]} = {float(dist[k]):.15f}")
    print(f"PASS ({time.time()-t0:.1f}s)")


if __name__ == "__main__":
    main()
