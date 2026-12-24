"""Exact certificate checker. Coordinates = ((a+b*t)+(c+d*t)*z)/4,
z=exp(2*pi*i/5), t=z+conj(z). No floating point or external libraries."""

from pathlib import Path
from itertools import combinations
from functools import cmp_to_key
import json


def sub(p, q):
    return tuple(x - y for x, y in zip(p, q))


def neg(p):
    return tuple(-x for x in p)


def sign(p):
    a, b = p
    u = 2 * a - b
    v = u + b if u * b >= 0 else (u if u * u > 5 * b * b else b)
    return (v > 0) - (v < 0)


def mul(p, q):
    a, b = p
    c, d = q
    return a * c + b * d, a * d + b * c - b * d


def cross(p, q):
    return sub(mul(p[:2], q[2:]), mul(p[2:], q[:2]))


def side(p, q, r):
    return sign(cross(sub(q, p), sub(r, p)))


def rot(p):
    a, b, c, d = p
    return -c, -d, a + d, b + c - d


def conj(p):
    a, b, c, d = p
    return a + d, b + c - d, -c, -d


def edges(q):
    return zip(q, q[1:] + q[:1])


def area(q):
    return tuple(map(sum, zip(*(cross(p, r) for p, r in edges(q)))))


def decagon():
    q = [(4, 0, 0, 0)]
    for _ in range(9):
        q.append(neg(rot(rot(rot(q[-1])))))
    return q


K = decagon()
T = sub(tuple(x // 2 for x in K[4]), tuple(x // 2 for x in K[6]))


def turn(p):
    return sub(rot(p), neg(T))


def images(P):
    for g in (lambda p: p, turn):
        for h in (lambda p: p, conj, neg, lambda p: neg(conj(p))):
            out = []
            for q in P:
                r = [h(g(p)) for p in q]
                if sign(area(r)) < 0:
                    r.reverse()
                out.append(r)
            yield out


def compare(x, y):
    return sign(sub(x, y))


key = cmp_to_key(compare)


def interval(q, j):
    a = [p[j : j + 2] for p in q]
    return min(a, key=key), max(a, key=key)


def apart(a, b):
    return compare(a[1], b[0]) <= 0 or compare(b[1], a[0]) <= 0


def touch(q, r):
    for a, b in edges(q):
        for c, d in edges(r):
            if side(a, b, c) or side(a, b, d):
                continue
            j = 0 if a[:2] != b[:2] else 2
            if not apart(interval([a, b], j), interval([c, d], j)):
                return True
    return False


def components(P):
    group = list(range(len(P)))
    for i, j in combinations(range(len(P)), 2):
        if group[i] != group[j] and touch(P[i], P[j]):
            group = [group[i] if v == group[j] else v for v in group]
    return len(set(group))


def separated(q, r):
    return any(all(side(a, b, p) <= 0 for p in r) for a, b in edges(q))


def verify(P):
    if not P:
        raise ValueError("empty prototype")
    for q in P:
        if len(q) < 3 or len(set(q)) != len(q):
            raise ValueError("invalid vertices")
        for p in q:
            if len(p) != 4 or any(type(a) != int for a in p):
                raise ValueError("integer coordinates required")
    cells = sum(images(P), [])
    for q in cells:
        if any(side(a, b, p) <= 0 for a, b in edges(q) for p in q if p != a and p != b):
            raise ValueError("not strictly convex")
        if any(side(a, b, p) < 0 for a, b in edges(K) for p in q):
            raise ValueError("outside")
    total = tuple(map(sum, zip(*map(area, cells))))
    if total != area(K):
        raise ValueError(("wrong area", total, area(K)))
    boxes = [(interval(q, 0), interval(q, 2)) for q in cells]
    pairs = 0
    for i, j in combinations(range(len(cells)), 2):
        pairs += 1
        if any(apart(u, v) for u, v in zip(boxes[i], boxes[j])):
            continue
        if not (separated(cells[i], cells[j]) or separated(cells[j], cells[i])):
            raise ValueError(("overlap", i, j))
    print(
        "PASS | 8 congruent parts |",
        components(P),
        "components per part |",
        len(P),
        "convex cells per part",
    )
    print(
        len(cells), "cells |", pairs, "pairs disjoint | exact area coefficients", total
    )


def load():
    return [
        [tuple(p) for p in q]
        for q in json.loads(Path(__file__).with_name("decagon8.json").read_text())
    ]


if __name__ == "__main__":
    verify(load())
