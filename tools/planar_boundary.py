"""Exact boundary equations and grouped SVGs for the local pentagon/decagon.
Coordinates share the field Q(t), t^2+t-1=0. No floating point in the checker.
Search is finite: failure excludes only the enumerated candidate pool.
"""
import argparse, json, math, sys, time
from pathlib import Path
from collections import Counter, defaultdict
from fractions import Fraction as F
from functools import lru_cache, cmp_to_key
from itertools import combinations, product
import importlib.util

ROOT = Path(__file__).resolve().parent.parent
Z = (0,0)
def add(a,b): return tuple(x+y for x,y in zip(a,b))
def sub(a,b): return tuple(x-y for x,y in zip(a,b))
def neg(a): return tuple(-x for x in a)
def mul(a,b):
    x,y=a; u,v=b
    return (x*u+y*v,x*v+y*u-y*v)
def div(a,b):
    x,y=b; n=x*x-x*y-y*y
    if not n: raise ZeroDivisionError
    return mul(a,(F(x-y,n),F(-y,n)))
def sign(p):
    a,b=p; u=2*a-b
    v=u+b if u*b>=0 else (u if u*u>5*b*b else b)
    return (v>0)-(v<0)
def cross(a,b): return sub(mul(a[:2],b[2:]),mul(a[2:],b[:2]))
def turn(a,b,c): return sign(cross(sub(b,a),sub(c,a)))
def edges(q): return zip(q,q[1:]+q[:1])
def area(q): return tuple(map(sum,zip(*(cross(a,b) for a,b in edges(q)))))
def pos(q):
    q=tuple(q)
    return q if sign(area(q))>0 else q[::-1]
def R(p):
    a,b,c,d=p
    return -c,-d,a+d,b+c-d
def Rp(p,k):
    for _ in range(k%5): p=R(p)
    return p
def S(p):
    a,b,c,d=p
    return a+d,b+c-d,-c,-d
def canonical(q):
    q=pos(q); i=min(range(len(q)),key=q.__getitem__)
    return q[i:]+q[:i]
def convex(q):
    return len(q)>=3 and len(set(q))==len(q) and all(turn(a,b,c)>0 for a,b in edges(q) for c in q if c not in (a,b))
def load_module(path):
    spec=importlib.util.spec_from_file_location("old",path); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m); return m
def load_case(n):
    if n!=10:raise ValueError("This repository contains the certified regular decagon.")
    p=ROOT/"decagon"; old=load_module(p/"verify.py")
    Q=[tuple(q) for q in old.load()]; K=old.K; t=old.T; k=1
    H=[(lambda x:x,lambda x:x),(S,S),(neg,neg),(lambda x:neg(S(x)),lambda x:neg(S(x)))]
    ops=[(g,h) for g in range(2) for h in range(4)]
    ops=[ops[i] for i in [0,4,5,1,2,6,7,3]]
    def f(x,g,h):return H[h][0](add(Rp(x,k),t) if g else x)
    def inv(x,g,h):
        x=H[h][1](x)
        return Rp(sub(x,t),-k) if g else x
    fs=[lambda x,g=g,h=h:f(x,g,h) for g,h in ops]
    gs=[lambda x,g=g,h=h:inv(x,g,h) for g,h in ops]
    return p,pos(K),Q,fs,gs,lambda q:old.components([list(x) for x in q]),lambda q:old.verify([list(x) for x in q])

@lru_cache(None)
def direction(e):
    if not any(e): raise ValueError('zero edge')
    return None if e[:2]==Z else div(e[2:],e[:2])
def record(q):
    d=Counter()
    for a,b in edges(q):
        k=direction(sub(b,a))
        d[k,a]-=1;d[k,b]+=1
    return {k:v for k,v in d.items() if v}
def placed(q,fs):
    return [pos(tuple(f(x) for x in q)) for f in fs]
def column(q,fs):
    c=Counter()
    for p in placed(q,fs): c.update(record(p))
    return {k:v for k,v in c.items() if v}
def audit(Q,K,fs):
    if not Q or not all(map(convex,Q)): raise ValueError('nonconvex or empty candidate')
    c=Counter()
    for q in Q: c.update(column(q,fs))
    c.subtract(record(K))
    if any(c.values()): raise ValueError(f'uncancelled endpoint records: {sum(v!=0 for v in c.values())}')
    total=tuple(len(fs)*v for v in map(sum,zip(*map(area,Q))))
    if total!=area(K):raise ValueError('area mismatch')
    return len(c),sum(len(q) for q in Q)*len(fs)
def cmp(p,q):
    return sign(sub(p[:2],q[:2])) or sign(sub(p[2:],q[2:]))
def hull(P):
    P=sorted(set(P),key=cmp_to_key(cmp))
    def half(P):
        h=[]
        for p in P:
            while len(h)>=2 and turn(h[-2],h[-1],p)<=0:h.pop()
            h.append(p)
        return h
    return tuple(half(P)[:-1]+half(P[::-1])[:-1])
@lru_cache(None)
def bounds(q):
    key=cmp_to_key(lambda a,b:sign(sub(a,b)))
    return tuple((min((p[i:i+2] for p in q),key=key),max((p[i:i+2] for p in q),key=key)) for i in (0,2))
@lru_cache(None)
def touch(q,r):
    if any(sign(sub(b,c))<0 or sign(sub(d,a))<0 for (a,b),(c,d) in zip(bounds(q),bounds(r))):return False
    for a,b in edges(q):
        for c,d in edges(r):
            if turn(a,b,c) or turn(a,b,d):continue
            j=0 if a[:2]!=b[:2] else 2
            u,v=sorted((a[j:j+2],b[j:j+2]),key=cmp_to_key(lambda p,q:sign(sub(p,q))))
            w,x=sorted((c[j:j+2],d[j:j+2]),key=cmp_to_key(lambda p,q:sign(sub(p,q))))
            if sign(sub(v,w))>0 and sign(sub(x,u))>0:return True
    return False
def candidate_pool(Q,K,fs,gs):
    originals={canonical(q) for q in Q}; pool=set(originals)
    def inside(q):
        points=[x for p in placed(q,fs) for x in p]
        return all(turn(a,b,x)>=0 for a,b in edges(K) for x in points)
    for q,f,g in product(Q,fs,gs):
        p=canonical(tuple(g(f(x)) for x in q))
        if p not in pool and inside(p):pool.add(p)
    orbit_count=len(pool)
    # Include convex joins of adjacent polygons. New columns might replace several cells.
    base=sorted(pool)
    for q,r in combinations(base,2):
        if not touch(q,r):continue
        h=hull(q+r)
        if len(h)>=3 and area(h)==add(area(q),area(r)) and inside(h):pool.add(canonical(h))
    return sorted(pool),orbit_count,len(originals)
def search(Q,K,fs,gs,components,seconds):
    import z3
    t=time.perf_counter(); pool,orbit_count,orig=candidate_pool(Q,K,fs,gs)
    rows=defaultdict(dict)
    for i,q in enumerate(pool):
        for k,v in column(q,fs).items():rows[k][i]=v
    target=record(K)
    for k in target:rows.setdefault(k,{})
    print('candidate columns',len(pool),'orbit columns',orbit_count,'baseline',orig,'endpoint equations',len(rows),'build s',round(time.perf_counter()-t,3),flush=True)
    s=z3.Solver(); N=len(pool); X=[z3.Bool(f'x{i}') for i in range(N)]
    for k,co in rows.items():
        rhs=target.get(k,0); terms=[]
        for i,v in co.items():
            if v>0:terms.append((X[i],v))
            else:terms.append((z3.Not(X[i]),-v));rhs-=v
        s.add(z3.PbEq(terms,rhs) if terms else z3.BoolVal(rhs==0))
    adj=[[] for _ in pool]
    for i,j in combinations(range(N),2):
        if touch(pool[i],pool[j]):adj[i].append(j);adj[j].append(i)
    rank=[z3.Int(f'd{i}') for i in range(N)]; root=[z3.Bool(f'r{i}') for i in range(N)]
    for i in range(N):
        s.add(z3.Implies(root[i],X[i]),rank[i]>=0,rank[i]<N)
        s.add(z3.Implies(X[i],z3.Or(root[i],*[z3.And(X[j],rank[j]<rank[i]) for j in adj[i]])))
    best=Q; bound=components(Q); deadline=time.perf_counter()+seconds
    while bound>1 and time.perf_counter()<deadline:
        s.push();s.add(z3.PbLe([(r,1) for r in root],bound-1));s.set(timeout=max(1,int((deadline-time.perf_counter())*1000)))
        ans=s.check();print('component bound',bound-1,ans,flush=True)
        if ans!=z3.sat:
            s.pop(); break
        m=s.model(); q=[p for i,p in enumerate(pool) if z3.is_true(m.eval(X[i],model_completion=True))]
        audit(q,K,fs); actual=components(q)
        if actual>=bound:raise ValueError('component objective mismatch')
        best=q;bound=actual;s.pop();print('improved',bound,'components',len(q),'cells',flush=True)
    return best
def outline(cells):
    # Sweep all collinear endpoints in exact order, deleting even partially shared seams.
    lines=defaultdict(Counter)
    for q in cells:
        for a,b in edges(q):
            e=sub(b,a);k=direction(e)
            intercept=a[:2] if k is None else sub(a[2:],mul(k,a[:2]))
            ev=lines[k,intercept];ev[a]-=1;ev[b]+=1
    out=defaultdict(list)
    for (k,_),ev in lines.items():
        axis=2 if k is None else 0
        pts=sorted(ev,key=cmp_to_key(lambda a,b:sign(sub(a[axis:axis+2],b[axis:axis+2]))))
        count=0
        for a,b in zip(pts,pts[1:]):
            count+=ev[a]
            if abs(count)>1:raise ValueError('overlapping boundary')
            if count<0:out[a].append(b)
            elif count>0:out[b].append(a)
        if count+ev[pts[-1]]:raise ValueError('open line')
    loops=[]
    while out:
        a=min(out); p=[a];b=a
        while True:
            if b not in out:raise ValueError('open contour')
            c=out[b].pop()
            if not out[b]:del out[b]
            if c==a:break
            p.append(c);b=c
        loops.append(p)
    return loops
def component_groups(Q):
    Q=[tuple(q) for q in Q]; parents=list(range(len(Q)))
    def find(i):
        while parents[i]!=i:
            parents[i]=parents[parents[i]];i=parents[i]
        return i
    for i,j in combinations(range(len(Q)),2):
        if touch(Q[i],Q[j]):parents[find(j)]=find(i)
    groups=defaultdict(list)
    for i,q in enumerate(Q):groups[find(i)].append(q)
    return list(groups.values())

def display_data(Q,K,fs,n):
    t=(math.sqrt(5)-1)/2; z=complex(math.cos(2*math.pi/5),math.sin(2*math.pi/5)); den=8 if n==5 else 4
    def xy(p):
        a,b,c,e=p; w=(float(a+b*t)+float(c+e*t)*z)/den
        return [round(w.real,12),round(w.imag,12)]
    groups=component_groups(Q)
    # Align the traversal and the inset placements with I,G,SG,S,... .
    if n==5:fs=[fs[i] for i in [0,1,3,2]]
    parts=[]
    for f in fs:
        part=[]
        for group in groups:
            cells=[pos(tuple(f(v) for v in q)) for q in group]
            largest=max(cells,key=cmp_to_key(lambda a,b:sign(sub(area(a),area(b)))))
            centre=[sum(x[k] for x in map(xy,largest))/len(largest) for k in (0,1)]
            part.append(dict(loops=[[xy(v) for v in loop] for loop in outline(cells)],centre=centre))
        parts.append(part)
    if n==5:
        A=(1+z*z)/4; angle=144
        colors=['#d34754','#1b9488','#e0a22e','#6e5cc0']
        pivots=[A,A.conjugate()]
    else:
        A=.5*z*z;angle=72
        colors=['#d34754','#1b9488','#e0a22e','#6e5cc0','#aa407f','#2b9ec4','#e48527','#65983d']
        pivots=[A,A.conjugate(),-A,-A.conjugate()]
    moves=[]
    for j,p in enumerate(pivots):
        moves.append(['rot',angle,p.real,p.imag])
        moves.append(['flipH' if n==5 or j%2==0 else 'flipV',0,0,0])
    def at(v,m):
        x,y=v; typ,a,cx,cy=m
        if typ=='flipH':return [x,-y]
        if typ=='flipV':return [-x,y]
        w=complex(x-cx,y-cy)*complex(math.cos(math.radians(a)),math.sin(math.radians(a)))+complex(cx,cy)
        return [w.real,w.imag]
    def points(comp,move=None):
        return sorted(tuple(round(v,8) for v in (at(p,move) if move else p)) for loop in comp['loops'] for p in loop)
    for i,m in enumerate(moves):
        for j,c in enumerate(parts[i]):
            if points(c,m)!=points(parts[(i+1)%len(parts)][j]):
                raise ValueError(f'fragment correspondence failed: {i+1}, {j+1}')
    return dict(n=n,colors=colors,parts=parts,host=[xy(x) for x in K],moves=moves,components=len(groups))

def svg(data):
    n=data['n']; C=data['colors']; parts=data['parts']; count=data['components']; q=len(parts)
    labels=['I','G','SG','S'] if n==5 else ['I','G','SG','S','−I','−G','−SG','−S']
    # Layout in matched reflection/rotation pairs; labels refer to motions of the whole part.
    if n==5:
        slots=[(1350,300),(1350,1300),(250,1300),(250,300)]
        mini=160; central=390
        arrows=[(3,0,'S · reflection'),(2,1,'S · reflection'),(0,1,'+144° about A'),(3,2,'−144° about S(A)')]
    else:
        slots=[(560,180),(1040,180),(1420,1040),(1420,560),(1040,1420),(560,1420),(180,560),(180,1040)]
        mini=125;central=365
        arrows=[(0,1,'+72° about A'),(3,2,'−72° about S(A)'),(4,5,'+72° about −A'),(7,6,'−72° about −S(A)')]
    def xy(p):return f'{-p[1]:.10f},{-p[0]:.10f}'
    css=['.fragment{cursor:crosshair;transition:opacity .12s}.fragment:focus{outline:none}.piece-label{opacity:0;pointer-events:none;fill:#243054;font-family:Arial,sans-serif;font-weight:bold;font-size:15px;stroke:#fff;stroke-width:3px;paint-order:stroke}']
    for j in range(count):
        c=f'c{j+1}'
        css.append(f'.scene:has(.{c}:hover,.{c}:focus) .fragment:not(.{c}){{opacity:.1}}.scene:has(.{c}:hover,.{c}:focus) .{c} .piece-label{{opacity:1}}')
    parts_svg=[f'<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1600" viewBox="0 0 1600 1600" role="img"><title>Regular {n}-gon in {q} congruent parts</title><desc>Every exact rigid placement and component correspondence. Hover any fragment to compare the same fragment in all placements.</desc><style>{"".join(css)}</style><defs>',
        '<marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto-start-reverse"><path d="M0 0 L8 4 L0 8 Z" fill="#243054"/></marker>',
        '<polygon id="host" points="'+' '.join(map(xy,data['host']))+'" vector-effect="non-scaling-stroke"/>']
    for i,part in enumerate(parts):
        for j,c in enumerate(part):
            path=' '.join('M'+' L'.join(map(xy,loop))+'Z' for loop in c['loops'])
            parts_svg.append(f'<path id="p{i+1}c{j+1}" vector-effect="non-scaling-stroke" fill-rule="nonzero" d="{path}"/>')
    parts_svg.append('</defs><rect width="1600" height="1600" fill="#fff"/>')
    # Mark mother outlines separately. Fixed central polygon and all peripheral poses.
    for x,y,scale in [(800,800,central)]+[(x,y,mini) for x,y in slots]:
        parts_svg.append(f'<use href="#host" transform="translate({x} {y}) scale({scale})" fill="#f3f5f8" stroke="#d8deee" stroke-width="1.25"/>')
    for i,j,label in arrows:
        x,y=slots[i];u,v=slots[j]
        dx,dy=u-x,v-y;length=math.hypot(dx,dy);dx/=length;dy/=length
        inset=mini+24; a,b=x+dx*inset,y+dy*inset;c,d=u-dx*inset,v-dy*inset
        tx,ty=(a+c)/2,(b+d)/2
        # Rotate vertical annotation rather than draw across the reference geometry.
        rot=0 if abs(dx)>abs(dy) else (90 if dx==0 and x>800 else -90)
        parts_svg.append(f'<path d="M{a:.2f} {b:.2f} L{c:.2f} {d:.2f}" fill="none" stroke="#243054" stroke-width="2.1" marker-end="url(#arrow)"'+(' marker-start="url(#arrow)"' if 'reflection' in label else '')+'/>')
        parts_svg.append(f'<text x="{tx:.2f}" y="{ty-14:.2f}" transform="rotate({rot} {tx:.2f} {ty:.2f})" font-family="Arial,sans-serif" font-size="24" font-weight="600" text-anchor="middle" fill="#243054">{label}</text>')
    parts_svg.append('<g class="scene" stroke="white" stroke-width="1.35" stroke-linejoin="round">')
    for i,part in enumerate(parts):
        x,y=slots[i]
        for j,comp in enumerate(part):
            for cx,cy,s,iscentral in [(800,800,central,True),(x,y,mini,False)]:
                a,b=comp['centre'];lx=cx-s*b;ly=cy-s*a
                parts_svg.append(f'<g class="fragment c{j+1}" fill="{C[i]}"'+(' tabindex="0"' if iscentral else '')+f'><title>Part {i+1} / fragment {j+1}</title><use href="#p{i+1}c{j+1}" transform="translate({cx} {cy}) scale({s})"/><text class="piece-label" x="{lx:.4f}" y="{ly:.4f}" text-anchor="middle" dominant-baseline="central">{j+1}</text></g>')
        parts_svg.append(f'<text x="{x}" y="{y-mini-22 if n==10 and y==560 else y+mini+28}" text-anchor="middle" fill="#243054" stroke="none" font-family="Arial,sans-serif" font-size="23">{i+1} · {labels[i]}</text>')
    parts_svg.append('</g>')
    for i,m in enumerate(data['moves']):
        if m[0]!='rot':continue
        x=800-central*m[3];y=800-central*m[2]
        name=['A','S(A)','−A','−S(A)'][i//2]
        parts_svg.append(f'<g pointer-events="none"><circle cx="{x:.3f}" cy="{y:.3f}" r="4.3" fill="#243054" stroke="white" stroke-width="1.7"/><text x="{x+8:.3f}" y="{y-8:.3f}" text-anchor="start" font-family="Arial,sans-serif" font-size="17" font-weight="600" fill="#243054" stroke="white" stroke-width="3" paint-order="stroke">{name}</text></g>')
    parts_svg.append('</svg>\n')
    return '\n'.join(parts_svg)

def web(data):
    template=(ROOT/'tools'/'demo_template.html').read_text(encoding='utf-8')
    return template.replace('__DATA__',json.dumps(data,separators=(',',':'),ensure_ascii=False)).replace('__TITLE__',f'Regular {data["n"]}-gon in {len(data["parts"])} congruent parts')

def main():
    ap=argparse.ArgumentParser();ap.add_argument('n',type=int,choices=[10]);ap.add_argument('--search',type=float,default=0);ap.add_argument('--write',action='store_true');a=ap.parse_args()
    p,K,Q,fs,gs,components,old=load_case(a.n);t=time.perf_counter();count,E=audit(Q,K,fs); print('boundary OK',count,'keys',E,'directed edges',round(time.perf_counter()-t,3),'s',flush=True)
    t=time.perf_counter();result=old(Q);print('original checker:',result,'s',round(time.perf_counter()-t,3),flush=True)
    best=search(Q,K,fs,gs,components,a.search) if a.search else Q
    if components(best)<components(Q):
        old(best);audit(best,K,fs)
        if a.write:
            path=p/('boundary_improved.txt' if a.n==5 else 'boundary_improved.json')
            if a.n==5:path.write_text('\n'.join(' '.join(str(x) for v in q for x in v) for q in best)+'\n',encoding='utf-8')
            else:
                if any(F(x).denominator!=1 for q in best for v in q for x in v):raise ValueError('noninteger decagon')
                path.write_text(json.dumps([[[int(x) for x in v] for v in q] for q in best],separators=(',',':')),encoding='utf-8')
    out=p/'decagon8.svg'
    data=display_data(best,K,fs,a.n)
    assert data['components']==components(best)
    S=svg(data);html=web(data)
    import xml.etree.ElementTree as ET
    tree=ET.fromstring(S); ids={e.get('id') for e in tree.iter() if e.get('id')}
    assert all(e.get('href')[1:] in ids for e in tree.iter() if e.get('href'))
    assert len([e for e in tree.iter() if e.get('tabindex')=='0'])==len(fs)*data['components']
    if a.write:
        out.write_text(S,encoding='utf-8')
        (p/'demo.html').write_text(html,encoding='utf-8')
    print('SVG',len(S),'bytes; web',len(html),'bytes; all component motions checked:',len(fs)*data['components'],flush=True)
if __name__=='__main__':main()
