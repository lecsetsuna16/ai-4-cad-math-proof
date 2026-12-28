"""Numerical figure computed from the mask trees. SVG is explanatory, not a certificate."""
from Trim50 import *
def render(d):
    data=json.loads((d/'Trees50.json').read_bytes())
    s=['<svg xmlns="http://www.w3.org/2000/svg" width="1160" height="720" viewBox="0 0 1160 720">',
       '<rect width="1160" height="720" fill="#f7f9fd"/>',
       '<g font-family="Microsoft YaHei,Segoe UI,sans-serif" fill="#153557">']
    def text(x,y,t,size=16,c='#153557',bold=400):
        s.append(f'<text x="{x}" y="{y}" font-size="{size}" font-weight="{bold}" fill="{c}">{t}</text>')
    def line(a,b,c,t):
        s.append(f'<line x1="{a[0]}" y1="{a[1]}" x2="{b[0]}" y2="{b[1]}" stroke="{c}" stroke-width="{t}"/>')
    g=cases()['M']
    text(36,43,'同样 52 条弦，位置分配决定能否守住 5 µm',27,bold=650)
    text(36,74,'M 面两个孔分别平移后绘制，按参考 XY 的物理比例显示。圆点为实际弦端点。')
    for j,h in enumerate((4,5)):
        x=305+552*j
        text(x-230,115,['弦弧比 ≥ 0.995','按物理预算二分'][j],20,bold=600)
        r=data[h];p=polygons(g,r)
        for k,(poly,E) in enumerate(zip(p,g['holes'])):
            cx=x-148 if k==0 else x+105;cy=270
            u,v,a,b=E
            s.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{float(a)*1120}" ry="{float(b)*560}" fill="#ddecfa" stroke="#4186bf" stroke-width="2"/>')
            scale=lambda pt:(round(cx+1120*float(pt[0]-u),3),round(cy-560*float(pt[1]-v),3))
            for i,q in enumerate(poly):
                color='#b0452d' if not j else '#02716c'
                x1,y1=scale(q);line((x1,y1),scale(poly[i-1]),color,1.5)
                s.append(f'<circle cx="{x1}" cy="{y1}" r="3.6" fill="{color}"/>')
            text(cx-22,424,str(len(poly))+' 条',16)
        text(x-231,465,['至少 12.876 µm，超出预算','至多 4.653 µm，已证达标'][j],19,color,650)
    line((36,490),(1124,490),'#b7cada',1.5)
    text(36,529,'T 面保留 4 位还原预算时，0.2 µm 总限值所用孔弦数',21,bold=600)
    for i,(name,k) in enumerate(zip(('全局相加','分块相加','分方向合成','验证端再分两层'),[14,17,20,23])):
        y=555+35*i;n=data[k]['n'];w=810*n/3038
        text(36,y+14,name,15)
        s.append(f'<rect x="212" y="{y}" width="{w:.2f}" height="18" fill="{["#687fa1","#4687ad","#209b98","#087669"][i]}" rx="3"/>')
        text(225+w,y+14,n,16,bold=600)
    return '\n'.join(s+['</g></svg>'])+'\n'
if __name__=='__main__':print(render(HOME/'evidence'),end='')
