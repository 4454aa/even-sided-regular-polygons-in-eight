"""Integer checks for the six local graphs and two implicit partitions in the appendix of proof.pdf.
Python 3.9+, no external libraries. Does not expand the polygon arrangement.
"""
from itertools import product


def graph(m):
    # m=11 tags the universal ball: eleven independent formal directions.
    phi = {3: [1]*3, 5: [1]*5, 7: [1]*7, 9: [1,0,0,1,0,0,1],
           15: [1,-1,0,1,-1,1,0,-1,1]}
    deg = m if m == 11 else len(phi[m])-1
    basis = [tuple(int(i == k) for i in range(deg)) for k in range(deg)]
    for _ in range(deg, m):
        basis.append(tuple(-sum(x*y for x, y in zip(row, phi[m][:-1]))
                           for row in zip(*basis[-deg:])))
    if m != 11:
        assert not any(map(sum, zip(*basis)))
        for k in range(deg):
            assert not any(sum(a*basis[(j+k) % m][i] for j,a in enumerate(phi[m]))
                           for i in range(deg))

    def adjacent(v):
        j, u = v
        for t in ((j+1) % m, (j-1) % m):
            for k, s in product((j, t), (1, -1)):
                yield t, tuple(x+s*y for x, y in zip(u, basis[k]))

    root = 0, (0,) * deg
    verts = {root}
    for _ in range(4):
        verts |= {y for v in verts for y in adjacent(v)}
    ids = {v: i for i, v in enumerate(sorted(verts))}
    adj = [[ids[y] for y in adjacent(v) if y in ids] for v in ids]
    assert all(len(set(row)) == len(row) and all(i in adj[j] for j in row)
               for i, row in enumerate(adj))
    return ids[root], adj


def check_paths(adj, src, dst):
    # Unit undirected capacities. Cancel a reverse edge when augmenting.
    f = set()
    for _ in range(12):
        queue = list(src)
        prev = dict.fromkeys(src)
        for a in queue:
            if a in dst:
                break
            for b in adj[a]:
                if b not in prev and (a, b) not in f:
                    prev[b] = a
                    queue.append(b)
        else:
            raise AssertionError((src, dst))
        while a not in src:
            b = prev[a]
            if (a, b) in f:
                f.remove((a, b))
            else:
                f.add((b, a))
            a = b
    # Check the final witness, independently of the augmenting algorithm.
    div = [0]*len(adj)
    for a, b in f:
        assert b in adj[a] and (b, a) not in f
        div[a] += 1
        div[b] -= 1
    assert sum(div[i] for i in src) == 12
    assert all(x == 0 or i in src+dst for i, x in enumerate(div))


def verify(m):
    x, adj = graph(m)
    cases = 0
    for y in adj[x]:
        for z, t in product(adj[x], adj[y]):
            if len({x, y, z, t}) == 4:
                check_paths(adj, (x, z), (y, t))
                cases += 1
    assert cases == (384 if m == 3 else 392)
    if m not in (7, 9):
        label = "universal" if m == 11 else f"m={m}"
        print(f'{label} ball4={len(adj)} flows={cases} PASS')
        return
    i, R, w, M = 819, 4096, 4096, 2**21
    assert R == 5*i+1 and w >= R
    assert 2*(3*m+3)**i > m*(10*i+1)**6*(3*m+1)**i
    p = 2*w
    B = p+m-1
    b = m*B
    Q, T = 4*b, 192*3*b
    assert 2**192 > m*(4*T+1)**6
    h = 4*m+4
    D = 2*m*(w+h+1)
    L = max(w+4+Q+p, w+h+D+1)
    assert 8*m*m*L < 27*4*M
    J = m+2*m*(8*M+2*D+1+m)
    print(f'n={2*m} ball4={len(adj)} flows={cases} R={R} w={w} M={M}'
          f' b={b} Q={Q} T={T} D={D} J={J} PASS')


if __name__ == '__main__':
    if not __debug__:
        raise SystemExit('Run without -O')
    for m in (7, 9, 3, 5, 15, 11):
        verify(m)
