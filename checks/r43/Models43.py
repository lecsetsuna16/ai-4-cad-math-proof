"""Make visible inputs only. Residual pole coordinates are in micrometres."""
from pathlib import Path
import json
def cell():
    return dict(name='open',vars=['w','c'],box=[['1/2','3/4'],[4,8]],shape=[1,1],
      poles=[dict(rim=[0,1,0],weight=[1,0,0],moment=[0,0,1],code=[4,8])],
      holes=[['1/16','1/3','1/32'],['15/16','2/3','1/32']],trim='base',region=[0],exact={},old=[])
def chain():
    P=[]
    # r=(constant, w, y, s); at the apex the gate is 5+r/(3+w).
    for r in [[0,-1,1,0],[0,0,-1,1],['9/16',0,0,-1],[0,1,-1,0],[0,0,1,-1],
              ['-11/16',0,0,1],['17/32',-1,0,0],['-23/32',1,0,0]]:
        from fractions import Fraction as F
        P.append(dict(rim=[1,0,0,0],weight=[0,1,0,0],moment=[str(F(3)+F(r[0])),5+r[1],*r[2:]],code=[8,12]))
    return dict(name='chain',vars=['w','y','s'],box=[['1/2','3/4']for _ in range(3)],shape=[4,2],
      poles=P,holes=[[1,1,'1/8'],[3,1,'1/8']],trim='base',region=[6,7],exact={},
      old=[[0,'1/2','1/2','1/50',250,'1/200'],[1,'1/2','1/2','1/50',250,'1/200']])
def run():
    T=[cell()]
    for name,opt in [
        ('fixed',dict(exact={0:'33/64'})),('halflow',dict(box=[['1/2','3/4'],[4,6]])),
        ('halfhigh',dict(box=[['1/2','3/4'],[6,8]])),
        ('not_attained',dict(box=[['1/2','3/4'],[6,'13/2']])),
        ('line',dict(exact={0:'1/2',1:'13/2'})),
        ('apex_excluded',dict(exact={0:'1/2',1:'31/4'},trim='quarterU')),
        ('trimmed',dict(trim='removeSquare')),('roundHole',dict(trim='removeCircle')),
        ('measured',dict(old=[[0,'1/16','1/2','1/50',210,'1/50']])),
        ('edge_even',dict(old=[[0,0,'1/2','1/5',20,'1/10']])),
        ('edge_odd',dict(old=[[0,0,'1/2','1/5',21,'1/10']])),
        ('conflict',dict(old=[[0,'1/8','1/2','1/10',41,'1/50'],[0,'1/8','1/2','1/10',44,'1/50']]))]:
        T.append(dict(cell(),name=name,**opt))
    T.append(chain())
    for label,w in [('below','35/64'),('allowed','5/8'),('target','33/64')]:
        T.append(dict(chain(),name=label,exact={0:w}))
    for i,(a,b)in enumerate([('1/2','5/8'),('5/8','3/4'),('1/2','9/16'),('9/16','5/8')]):
        z=chain();z['box'][0]=[a,b];z['name']='branch'+str(i);T.append(z)
    Path('Input43.json').write_text(json.dumps(T,indent=1),encoding='utf8')
if __name__=='__main__':run()
