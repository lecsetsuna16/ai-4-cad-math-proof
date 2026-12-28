"""Public-state receiver. No true panel, control data, labels or example identifiers."""
from fractions import Fraction as Q
import sys
def action(m,interface,mode,transcript):
    if not isinstance(m,int)or m<3 or interface not in ('design','poles') or mode not in ('fixed','adaptive'):
        raise ValueError('protocol')
    if set(transcript)-{'0','1'}:raise ValueError('binary only')
    long=interface=='design'
    first=transcript[:1]
    horizon=(3*m if long else 2*m)if mode=='fixed'else(2*m if long else m+1)
    if len(transcript)>horizon:raise ValueError('post-stop')
    # C is the normalized P02 height. Obtain it only when the policy uses it.
    if mode=='fixed':seq=('x'*m+'y'*m+'z'*m)if long else ('a'*m+'b'*m)
    else:
        select=('y' if long else 'a')if first=='1'else ('z' if long else 'b')
        seq=('x'*m if long else 'c')+select*m
    if len(transcript)<horizon:return seq[len(transcript)]
    u={}
    for k,b in zip(seq,transcript):u[k]=2*u.get(k,0)+int(b)
    d=1<<m;t=Q(5,3);g=Q(3,4*d)
    L=[]
    if long:
        if 'y'in u:L.append(Q(u['x']+u['y'],d))
        if 'z'in u:L.append(Q(d-u['x']-1+u['z'],d))
    else:L=[Q(2*u[j],d)for j in 'ab'if j in u]
    if max(L)+Q(2,d)<t+g:
        if max(L)>t-g:return 'excluded'
        return 'pass'
    if max(L)>t-g:return 'reject'
    raise ArithmeticError('unresolved cell')
def cross(transcript):
    if set(transcript)-{'0','1'}:raise ValueError('nonbinary')
    if not transcript:return 'x'
    if transcript=='0':return 'x'
    if transcript=='1':return 'y'
    if transcript=='00':return 'pass'
    if transcript=='11':return 'reject'
    if transcript in ['01','10']:return 'y'
    if transcript in ['010','100']:return 'pass'
    if transcript in ['011','101']:return 'reject'
    raise ValueError('post-stop')
if __name__=='__main__':
    a=sys.argv[1:]
    if len(a)==4:print(action(int(a[0]),a[1],a[2],a[3]))
    elif len(a)==3:print(action(int(a[0]),a[1],a[2],''))
    elif a and a[0]=='cross':print(cross(a[1]if len(a)>1 else ''))
    else:raise SystemExit('python Shape47.py 5 design adaptive [bits]')
