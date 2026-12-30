"""Display in UV. Rendering samples have no role in proof."""
from pathlib import Path
import json,math,sys
from netcheck import read,R,rat,val
from trimcheck import bezpaths
def diagram(D):
    out=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1240 1030" width="1240" height="1030">',
        '<title>F5 带孔参数域与去修剪的边界</title><rect width="1240" height="1030" fill="#f7f8f6"/>',
        '<style>text{font-family:"Microsoft YaHei","Noto Sans CJK SC",sans-serif;fill:#153142} .b{font-weight:700}</style>']
    def txt(x,y,t,size=17,b=False,mid=True):
        out.append(f'<text x="{x}" y="{y}" class="{"b" if b else "n"}" text-anchor="{"middle"if mid else"start"}" font-size="{size}">{t}</text>')
    txt(39,48,'F5    有孔曲面可以保留什么',31,True,False)
    txt(40,86,'绿色为保留域，蓝线为换图接缝，红线为活动母结线，虚线为原始跨度。横纵轴为母面参数 u、v。',18,False,False)
    for j,(name,title,desc)in enumerate([
        ('ring','A   精确环与底网','单跨度，8 段有理圆弧'),
        ('center','B   中心结线','4 片精确，接缝与结线对齐'),
        ('eccentric','B   非同心孔','圆心随半径移动，4 片精确'),
        ('offset','B   偏心结线','u = 9/16，4 片直纹图，保留根式'),
        ('tangent','B   内孔相切','u = 5/8，切点形成零开角'),
        ('complex','A 与 C   凹外环和两孔','9 个跨度，65 条弦，界小于 4.897 µm')]):
        left=60+406*(j%3);top=160+442*(j//3);h=308
        def point(u,v):return f'{left+h*float(u):.5f},{top+h*(1-float(v)):.5f}'
        def line(a,b,color='#819199',width=1,style=''):
            out.append(f'<path d="M {point(*a)} L {point(*b)}" stroke="{color}" stroke-width="{width}" {style}/>')
        def mark(p,rad,color):out.append(f'<circle cx="{left+h*float(p[0])}" cy="{top+h*(1-float(p[1]))}" r="{rad}" fill="{color}"/>')
        r=read(D/'certs'/(name+'.json'));L=bezpaths(r['source'])
        txt(left+h/2,top-24,title,21,True)
        txt(left+h/2,top+h+36,desc,16)
        out.append(f'<rect x="{left}" y="{top}" width="{h}" height="{h}" fill="white" stroke="#bcc9ce"/>')
        paths=[]
        for loop in L:
            pts=[point(*rat(val(c,R(i,48))))for c in loop for i in range(48)]
            paths.append('M '+' '.join(pts)+' Z')
        out.append(f'<path d="{" ".join(paths)}" fill-rule="evenodd" stroke="#007267" stroke-width="2.4" fill="#cde9de"/>')
        for i,t in enumerate(['U','V']):
            for a in r['base'][t][1:-1]:
                x=R(a)
                line((0,x)if i else(x,0),(1,x)if i else(x,1),style='stroke-dasharray="5 4"')
        if name in ('offset','tangent'):
            c=R(r['base']['U'][1]);line((c,0),(c,1),'#bb4333',2)
            if name=='tangent':mark((c,.5),5,'#bb4333')
            else:
                for sign in [-1,1]:
                    for radius in [.125,.375]:
                        mark((c,.5+sign*math.sqrt(radius**2-.0625**2)),3,'#bb4333')
                    line((.5+sign*.125,.5),(.5+sign*.375,.5),'#1a5895',2.4)
        if name in ('center','eccentric'):
            shift=1/16 if name=='eccentric'else 0
            for dx,dy in [(0,1),(1,0),(0,-1),(-1,0)]:
                line((.5+shift+.125*dx,.5+.125*dy),(.5+.375*dx,.5+.375*dy),'#1a5895',2.5)
        if name=='complex':
            for loop in r['C']['proof']['polygons']:
                for p in loop:mark(tuple(map(R,p)),1.9,'#1a5895')
    txt(620,997,'图仅说明参数覆盖。所有数值结论来自有理恒等、根隔离与连续包围。',16)
    return '\n'.join(out+['</svg>','']).encode()
if __name__=='__main__':
    with Path(sys.argv[2]).open('xb')as f:f.write(diagram(Path(sys.argv[1])))
