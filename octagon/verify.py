"""Generate and verify the exact regular-octagon 12-part certificate and SVG."""
from collections import Counter, defaultdict
from pathlib import Path
import sys, json, cmath, math, xml.etree.ElementTree as ET
ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT/'proof'))
from sector3 import prototype, canonical, cell, swap, verify
N=8; D=2; here=Path(__file__).resolve().parent
# z = exp(pi*i/4). Use Q(z) with z^4=-1 and denominator 18.
def vec(a,b,p):
    v=[0]*4
    for j,c in zip((a,b),p):
        j%=8; v[j%4]+=c*(1 if j<4 else -1)
    return tuple(v)
def xy(v):
    return sum(c*cmath.exp(1j*math.pi*j/4) for j,c in enumerate(v))/18
def trans(v,h,typ):
    w=[0]*4
    for j,c in enumerate(v):
        k=(h+(1-j if typ=='S' else j))%8
        w[k%4]+=c*(1 if k<4 else -1)
    if typ=='T':w[h%4]+=2*(1 if h<4 else -1)
    return tuple(w)
def export():
    q=list(prototype(N,D)); ops=[(h,t) for h in range(0,N,D) for t in ('I','S','T')]
    return dict(n=N,stride=D,denominator=18,coordinate='(x*z^a+y*z^b)/18, z=exp(pi*i/4)',prototype=q,placements=ops)
def check(data):
    assert (data['n'],data['stride'],data['denominator'])==(8,2,18)
    q=data['prototype']; assert len(q)==108
    assert data['placements']==[[h,t] for h in range(0,8,2) for t in ('I','S','T')]
    got=Counter()
    for h,t in data['placements']:
        for a,b,pts in q:
            if t=='S': a,b=(h+1-a)%8,(h+1-b)%8
            elif t=='T':
                assert a in (0,4);pts=[(x+(2 if a==0 else -2),y) for x,y in pts];a,b=(h+a)%8,(h+b)%8
            else:a,b=(h+a)%8,(h+b)%8
            got[canonical(8,a,b,tuple(map(tuple,pts)))]+=1
    expected=Counter(canonical(8,j,j+1,tri) for j in range(8) for m in (8,9) for x in range(m) for y in range(m-x) for tri in (cell(m,x,y),swap(cell(m,x,y))))
    assert got==expected and len(got)==1296 and max(got.values())==1
    print('PASS: 12 congruent parts, 108 triangles per part, 1296 distinct cells, multiplicity 1')
def groups(data):
    tris=[tuple(vec(a,b,p) for p in pts) for a,b,pts in data['prototype']]
    parent=list(range(len(tris)))
    def find(i):
        while i!=parent[i]:parent[i]=parent[parent[i]];i=parent[i]
        return i
    def edges(t):return [tuple(sorted((a,b))) for a,b in zip(t,t[1:]+t[:1])]
    owners={}
    for i,t in enumerate(tris):
        for e in edges(t):
            if e in owners:parent[find(i)]=find(owners[e])
            else:owners[e]=i
    gg=defaultdict(list)
    for i,t in enumerate(tris):gg[find(i)].append(t)
    out=[]
    for g in gg.values():
        es=Counter(e for tri in g for e in edges(tri)); boundary=[e for e,k in es.items() if k==1]; assert max(es.values())<=2
        out.append((g,boundary))
    return out
COL=['#d34754','#1b9488','#e0a22e','#6e5cc0','#aa407f','#2b9ec4','#e48527','#65983d','#af5a35','#6476af','#48a9a6','#b79b37']
def render(data):
    gg=groups(data); print('edge-connected components per part:',len(gg)); ops=data['placements']
    def p(z):return f'{-z.imag:.10f},{-z.real:.10f}'
    host=' '.join(p(cmath.exp(1j*math.pi*j/4)) for j in range(8)); slots=[(800+620*math.sin(2*math.pi*i/12),800-620*math.cos(2*math.pi*i/12)) for i in range(12)]
    css=['.fragment{cursor:crosshair;transition:opacity .12s}.fragment:focus{outline:none}']
    for j in range(len(gg)):
        css.append(f'.scene:has(.c{j}:hover,.c{j}:focus) .fragment:not(.c{j}){{opacity:.12}}')
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1600" viewBox="0 0 1600 1600" role="img"><title>Regular octagon in twelve congruent parts</title><style>'+''.join(css)+'</style><defs>',f'<polygon id="host" points="{host}" vector-effect="non-scaling-stroke"/>']
    for i,(h,t) in enumerate(ops):
        for j,(tri,edge) in enumerate(gg):
            u=lambda v:p(xy(trans(v,h,t)))
            fill=' '.join('M'+' L'.join(map(u,tr))+'Z' for tr in tri)
            line=' '.join('M'+u(a)+' L'+u(b) for a,b in edge)
            s.append(f'<g id="p{i}c{j}"><path d="{fill}" stroke="none"/><path d="{line}" vector-effect="non-scaling-stroke" fill="none" stroke="white" stroke-width="1.25" stroke-linejoin="round"/></g>')
    s.append('</defs><rect width="1600" height="1600" fill="white"/>')
    for x,y,k in [(800,800,400)]+[(x,y,115) for x,y in slots]:s.append(f'<use href="#host" transform="translate({x:.3f} {y:.3f}) scale({k})" fill="#f3f5f8" stroke="#d8deee" stroke-width="1.25"/>')
    s.append('<g class="scene">')
    for i,(h,t) in enumerate(ops):
        x,y=slots[i]
        for j in range(len(gg)):
            for xx,yy,k in [(800,800,400),(x,y,115)]:
                s.append(f'<g class="fragment c{j}" fill="{COL[i]}" tabindex="0"><title>Part {i+1}, fragment {j+1}</title><use href="#p{i}c{j}" transform="translate({xx:.3f} {yy:.3f}) scale({k})"/></g>')
        label=f'{i+1:02d} · R{h} {t}'
        s.append(f'<text x="{x:.3f}" y="{y+140:.3f}" text-anchor="middle" fill="#243054" font-family="Arial,sans-serif" font-size="20">{label}</text>')
    s.append('</g></svg>'); out='\n'.join(s)+'\n'; ET.fromstring(out);return out
if __name__=='__main__':
    file=here/'octagon12.json'
    if '--write' in sys.argv:
        file.write_text(json.dumps(export(),indent=2)+'\n',encoding='utf-8')
    data=json.loads(file.read_text(encoding='utf-8'));check(data)
    if '--write' in sys.argv:(here/'octagon12.svg').write_text(render(data),encoding='utf-8')
