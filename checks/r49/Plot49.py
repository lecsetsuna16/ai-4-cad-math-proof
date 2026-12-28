"""Plot certified UV blocks, no sampling of unknown geometry. Standard library only."""
import json
from fractions import Fraction
from pathlib import Path
def render(folder):
    G=json.loads((folder/'Atlas49.json').read_bytes())
    P=json.loads((folder/'Peaks49.json').read_bytes())
    w=438
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="1140" height="702" viewBox="0 0 1140 702">',
       '<rect width="1140" height="702" fill="#f7f9fc"/>',
       '<g font-family="Segoe UI, Microsoft YaHei, sans-serif" fill="#13283c">']
    def num(x):return float(Fraction(x))
    def t(x,y,z,size=15,color='#13283c',bold=400):
        s.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{color}" font-weight="{bold}">{z}</text>')
    t(40,38,'Registered UV  /  retained boundaries and certified maxima',24,bold=600)
    t(40,66,'Grey = fixed cutouts     Teal = optional open ellipse     Lines inside each face = original knots',16)
    for i,k in enumerate(('M','T')):
        g=G[k]['chart'];a=68+550*i;h=573
        def X(x):return round(a+w*num(x),3)
        def Y(y):return round(h-w*num(y),3)
        def polygon(z):return ' '.join(f'{X(x)},{Y(y)}' for x,y in z)
        outer=polygon(g['trim']['ccw'])
        t(a,112,['M    Moving peak and a cut through both knots','T    Competing peaks on a shared control net'][i],18,bold=600)
        s.extend([f'<clipPath id="{k}"><polygon points="{outer}"/></clipPath>',f'<g clip-path="url(#{k})">',
                  f'<polygon points="{outer}" fill="#e0edfb"/>'])
        def spans(I):
            t=sorted(set(map(Fraction,I)));return list(zip(t,t[1:]))
        A,B=map(spans,g['knots']);panels=[x+y for x in A for y in B]
        if not i:
            for path,mode in P['central']['proof']['leaves'].items():
                j,key=path.split('/');l,r,b,u=panels[int(j)]
                for v in key:
                    if int(v)//2:l=(l+r)/2
                    else:r=(l+r)/2
                    if int(v)%2:b=(b+u)/2
                    else:u=(b+u)/2
                if mode=='p':s.append(f'<rect x="{X(l)}" y="{Y(u)}" width="{X(r)-X(l):.3f}" height="{Y(b)-Y(u):.3f}" stroke="#afc7e1" stroke-width=".7" fill="none"/>')
        for x,y in A[1:]:s.append(f'<path d="M{X(x)} {h-w} v{w}" stroke="#6485aa" stroke-width="1.6"/>')
        for x,y in B[1:]:s.append(f'<path d="M{a} {Y(x)} h{w}" stroke="#6485aa" stroke-width="1.6"/>')
        for x,y,r,v in g['trim']['cw']:
            s.append(f'<ellipse cx="{X(x)}" cy="{Y(y)}" rx="{w*num(r)}" ry="{w*num(v)}" fill="#f7f9fc" stroke="#6d7983" stroke-width="1.5"/>')
        x,y,r,v=g['trim']['option']
        s.extend([f'<ellipse cx="{X(x)}" cy="{Y(y)}" rx="{w*num(r)}" ry="{w*num(v)}" fill="#c7f0ea" fill-opacity=".8" stroke="#007a72" stroke-width="2.4"/>',
            '</g>',f'<polygon points="{outer}" fill="none" stroke="#253952" stroke-width="2"/>'])
        for x in [0,1]:t(X(x)-4,h+20,str(x),13)
        for y in [0,1]:t(a-21,Y(y)+4,str(y),13)
        t(X(.5)-4,h+20,'u')
        t(a-23,Y(.5),'v')
        def mark(q,c,text,dx,dy):
            x,y=q
            s.append(f'<circle cx="{X(x)}" cy="{Y(y)}" r="5.3" fill="{c}" stroke="white" stroke-width="1.7"/>')
            t(X(x)+dx,Y(y)+dy,text,15,c,600)
        if not i:
            mark(P['inside'][1]['uv'],'#b54022','B',-21,-7)
            mark(P['rim']['uv'],'#007a72','rim witness',11,5)
            t(a,631,'No central hole     B reaches 5.0327 µm',17,bold=600)
            t(a,658,'Hole present         all completions below 4.716 µm',16,'#007a72')
        else:
            mark(P['peaks'][0][1]['uv'],'#b54022','right',-49,5)
            mark(P['peaks'][1][0]['uv'],'#b54022','left',10,-5)
            t(a,631,'Without the optional hole',17,bold=600)
            t(a,658,'s = 1/8   right wins         s = 1/2   left wins',16)
    return '\n'.join(s+['</g></svg>'])+'\n'
if __name__=='__main__':print(render(Path(__file__).with_name('evidence')),end='')
