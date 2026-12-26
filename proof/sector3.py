"""Exact integer certificate. A triangle (j,k,pts) has vertices
(x*V_j + y*V_k)/18 for (x,y) in pts; V_j=exp(2*pi*i*j/N).
Run python sector3.py [N stride]. Stride 1 or 2 gives 3N or 3N/2 copies.
"""
import sys
from collections import Counter

BOARDS = {9: [(0, 7, 1, 1), (7, 0, 1, 1), (0, 0, 1, 1), (1, 6, -1, -1), (0, 4, 1, 1), (2, 5, 1, 1), (0, 2, 1, 1), (2, 1, -1, 1), (2, 3, -1, 1), (3, 0, -1, 1), (4, 4, -1, -1), (3, 2, 1, 1), (5, 2, 1, 1), (4, 0, 1, 1), (6, 1, -1, -1)], 8: [(0, 6, 1, 1), (6, 0, 1, 1), (0, 0, 1, 1), (0, 5, 1, -1), (2, 4, 1, 1), (1, 3, 1, 1), (0, 2, 1, 1), (2, 1, -1, -1), (3, 2, -1, 1), (4, 2, 1, 1), (3, 0, 1, 1), (5, 1, -1, -1)]}
HALF = {9: ((0,0),(2,0),(1,1)), 8: ((2,0),(2,2),(1,1))}

def check_boards():
    for m, tiles in BOARDS.items():
        seen = Counter()
        for i,j,e,f in tiles:
            if abs(e)!=1 or abs(f)!=1:
                raise ValueError('bad step')
            seen.update([(i,j),(i+e,j),(i,j+f)])
        if seen != Counter((i,j) for i in range(m) for j in range(m-i)):
            raise ValueError('board mismatch')

def cell(m,i,j):
    return tuple((2*i+x,2*j+y) for x,y in HALF[m])

def swap(pts):
    return tuple((y,x) for x,y in pts)

def prototype(N,stride):
    if stride not in (1,2) or N<4 or N%(2*stride):
        raise ValueError("need stride 1 or 2, and 2*stride dividing N")
    check_boards()
    for b in (1,-1)[:stride]:
        for m,tiles in BOARDS.items():
            for i,j,e,f in tiles:
                for sign,pts in [(e,cell(m,i+e,j)),(f,swap(cell(m,i,j+f)))]:
                    a = N//2 if sign==1 else 0
                    yield (a,(a+b)%N,pts)

def canonical(N,a,b,pts):
    a,b=a%N,b%N
    if (b-a)%N==1:
        return (a,tuple(sorted(pts)))
    if (a-b)%N==1:
        return (b,tuple(sorted(swap(pts))))
    raise ValueError("not a sector")

def verify(N,stride):
    Q=list(prototype(N,stride))
    got=Counter()
    for h in range(0,N,stride):
        for a,b,pts in Q:
            got[canonical(N,h+a,h+b,pts)]+=1
            got[canonical(N,h+1-a,h+1-b,pts)]+=1
            if a not in (0,N//2):
                raise ValueError("translation axis")
            dx=2 if a==0 else -2
            moved=tuple((x+dx,y) for x,y in pts)
            got[canonical(N,h+a,h+b,moved)]+=1
    want=Counter()
    for j in range(N):
        for m in (8,9):
            for x in range(m):
                for y in range(m-x):
                    pts=cell(m,x,y)
                    for tri in (pts,swap(pts)):
                        want[canonical(N,j,j+1,tri)]+=1
    if got!=want or len(want)!=162*N or max(got.values())!=1:
        raise ValueError("multiplicity mismatch")
    print("PASS",N,"sides",3*N//stride,"copies",len(Q),"triangles per copy",len(got),"rooms")

if __name__=="__main__":
    if len(sys.argv)==3:
        verify(int(sys.argv[1]),int(sys.argv[2]))
    else:
        check_boards()
        for N in range(4,34,2):
            for stride in (1,2):
                if not N%(2*stride):
                    verify(N,stride)
