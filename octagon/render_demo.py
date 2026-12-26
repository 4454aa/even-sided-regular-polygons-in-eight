"""Offline animation and optional WebM; exact geometry is checked by verify.py."""
import json, math, cmath, subprocess, sys
from pathlib import Path
from verify import groups, xy, trans, COL, check
here=Path(__file__).resolve().parent
data=json.loads((here/'octagon12.json').read_text(encoding='utf-8'));check(data)
parts=[]
for h,t in data['placements']:
    parts.append([dict(tri=[[[z.real,z.imag] for z in map(lambda v:xy(trans(v,h,t)),tri)] for tri in g],edges=[[[z.real,z.imag] for z in map(lambda v:xy(trans(v,h,t)),edge)] for edge in es]) for g,es in groups(data)])
# Relative maps z -> a*z+b or a*conj(z)+b. Their endpoints are independently tested.
ops=[(cmath.exp(1j*math.pi*h/4)*(cmath.exp(1j*math.pi/4) if t=='S' else 1),cmath.exp(1j*math.pi*h/4)/9 if t=='T' else 0j,t=='S') for h,t in data['placements']]
moves=[]
for i,(a,b,f) in enumerate(ops):
    c,d,g=ops[(i+1)%12];flip=f!=g;A=c/(a.conjugate() if flip else a);B=d-A*(b.conjugate() if flip else b)
    moves.append([cmath.phase(A),B.real,B.imag,flip])
    for comp,target in zip(parts[i],parts[(i+1)%12]):
        for tri,other in zip(comp['tri'],target['tri']):
            for p,q in zip(tri,other):
                z=complex(*p);w=A*(z.conjugate() if flip else z)+B
                assert abs(w-complex(*q))<1e-10
host=[[math.cos(math.pi*j/4),math.sin(math.pi*j/4)] for j in range(8)]
D=dict(parts=parts,host=host,moves=moves,colors=COL)
html='''<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Regular octagon in twelve congruent parts</title><style>body{margin:0;display:grid;place-items:center;min-height:100vh;background:white;color:#243054;font:14px Arial,sans-serif}main{text-align:center;width:100%}canvas{width:min(96vw,calc(100vh - 100px),860px);height:auto;display:block;margin:auto}nav{display:flex;align-items:center;justify-content:center;gap:15px;margin-top:8px}button{background:#243054;color:white;border:0;border-radius:20px;padding:12px 20px;cursor:pointer}input{width:min(60vw,430px)}#label{min-width:80px;text-align:left}</style><main><canvas id="stage" width="800" height="800"></canvas><nav><button id="play">Play</button><input id="seek" type="range" min="0" max="12000" step="1" value="0"><span id="label">All parts</span><button id="whole">All</button></nav></main><script id="data" type="application/json">__DATA__</script><script>
const D=JSON.parse(document.querySelector('#data').textContent),c=document.querySelector('#stage').getContext('2d'),seek=document.querySelector('#seek'),play=document.querySelector('#play'),label=document.querySelector('#label');let t=0,all=true,on=false,last=0;const xy=([x,y])=>[400-y*280,400-x*280];function path(points){c.beginPath();points.map(xy).forEach(([x,y],j)=>j?c.lineTo(x,y):c.moveTo(x,y));c.closePath()}function part(i,alpha=1,f=p=>p,color=D.colors[i]){c.save();c.globalAlpha=alpha;c.fillStyle=color;c.strokeStyle='white';c.lineWidth=1.1;for(const comp of D.parts[i]){for(const t of comp.tri){path(t.map(f));c.fill()}for(const e of comp.edges){const [a,b]=e.map(f).map(xy);c.beginPath();c.moveTo(...a);c.lineTo(...b);c.stroke()}}c.restore()}function motion(p,i,u){let [a,b,d,f]=D.moves[i],w=(1-Math.cos(Math.PI*u))/2,[x,y]=p;if(f)y*=Math.cos(Math.PI*w);let co=Math.cos(a*w),si=Math.sin(a*w);return [co*x-si*y+b*w,si*x+co*y+d*w]}function render(){c.fillStyle='white';c.fillRect(0,0,800,800);for(let i=0;i<12;i++)part(i,all?1:.13);path(D.host);c.strokeStyle='#243054';c.lineWidth=1.5;c.stroke();if(!all){let i=Math.floor(t)%12,u=t-Math.floor(t);part(i,1,p=>motion(p,i,u),u>.85?D.colors[(i+1)%12]:D.colors[i]);label.textContent=(i+1)+' → '+((i+1)%12+1)}else label.textContent='All parts';seek.value=Math.round(t*1000)}function tick(now){if(!on)return;if(last)t+=(now-last)/1250;last=now;if(t>=12){on=false;all=true;t=0;play.textContent='Play'}render();if(on)requestAnimationFrame(tick)}play.onclick=()=>{on=!on;play.textContent=on?'Pause':'Play';if(on){all=false;last=0;requestAnimationFrame(tick)}};seek.oninput=()=>{on=false;all=false;play.textContent='Play';t=+seek.value/1000;render()};document.querySelector('#whole').onclick=()=>{on=false;all=true;t=0;play.textContent='Play';render()};render();</script></html>'''
(here/'demo.html').write_text(html.replace('__DATA__',json.dumps(D,separators=(',',':'))),encoding='utf-8')
if '--webm' in sys.argv:
    from PIL import Image,ImageDraw
    size=640;scale=223
    def px(p):return (size/2-p[1]*scale,size/2-p[0]*scale)
    def gray(color):return tuple(round(255+(int(color[j:j+2],16)-255)*.14) for j in (1,3,5))
    def paint(draw,i,color,fun=lambda p:p,edges=True):
        for comp in parts[i]:
            for tri in comp['tri']:draw.polygon([px(fun(p)) for p in tri],fill=color)
            if edges:
                for e in comp['edges']:draw.line([px(fun(p)) for p in e],fill='white',width=1)
    def base(all):
        im=Image.new('RGB',(size,size),'white');d=ImageDraw.Draw(im)
        for i,col in enumerate(COL):paint(d,i,col if all else gray(col))
        d.line([px(p) for p in host+[host[0]]],fill='#243054',width=2)
        return im
    cover=base(True); background=base(False)
    proc=subprocess.Popen(['ffmpeg','-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{size}x{size}','-r','15','-i','-','-an','-c:v','libvpx-vp9','-crf','30','-b:v','0','-pix_fmt','yuv420p',str(here/'octagon.webm')],stdin=subprocess.PIPE)
    def emit(im):proc.stdin.write(im.tobytes())
    for _ in range(24):emit(cover)
    for i,(a,b,d,flip) in enumerate(moves):
        for k in range(18):
            u=k/17;w=(1-math.cos(math.pi*u))/2;A=cmath.exp(1j*a*w); B=complex(b,d)*w
            def fun(p):
                z=complex(p[0],p[1]*(math.cos(math.pi*w) if flip else 1));r=A*z+B;return [r.real,r.imag]
            im=background.copy();dd=ImageDraw.Draw(im);paint(dd,i,COL[(i+1)%12] if u>.85 else COL[i],fun);dd.text((18,18),f'{i+1:02d} -> {(i+1)%12+1:02d}',fill='#243054');emit(im)
    for _ in range(24):emit(cover)
    proc.stdin.close();assert proc.wait()==0
print('Verified all 12 relative motions; demo generated.')
