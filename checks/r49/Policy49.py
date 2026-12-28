"""Pure online policy. No simulator, truth, filename, peak hints, training traces or instance keys."""
from Bound49 import Engine
from Surface49 import F,Trim,envelope,interval,corners,comb,wire
from itertools import product
MAXREAD=21
DEPTH=8
CAP=800
EXTRA=6
STRATEGIES=('gain','uniform','even','trim_first','whole')

def sample_tabs(engine):
    t=Trim(engine.g,None)
    m,n=engine.mn
    for u,v in product([F(i,4) for i in range(5)],repeat=2):
        if not t.keep((u,v),must=False):continue
        for (a,b,c,d),tab in zip(engine.blocks,engine.tab):
            if a<=u<=b and c<=v<=d:
                # unnormalized Bernstein values (same scale for all coordinates)
                w=[comb(m-1,i)*comb(n-1,j)*(u-a)**i*(b-u)**(m-1-i)*(v-c)**j*(d-v)**(n-1-j)
                   for i,j in product(range(m),range(n))]
                yield {k:[sum(s*r[j::4][i] for i,s in enumerate(w)) for j in range(4)]
                       for k,r in tab.items()}
                break

def maxabs(v):
    return max(sum(max(abs(a),abs(b)) for a,b in zip(h[:6:2],h[1:6:2])) for h in v)
def constants(engine,grid):
    g=engine.g;pref=g['prefix']
    L=[F(0)]*len(pref);U=F(0)
    for b,tab in enumerate(sample_tabs(engine) if grid else engine.tab):
        if not grid and Trim(g,None).out(engine.blocks[b]):continue
        H=envelope(tab,pref)
        w=min(a[6] for a in H);r=maxabs(H)/w if grid else F(maxabs(H),w)
        U=max(U,r+sum(map(abs,engine.c)))
        for i in range(len(pref)):
            # Derivative law can have either sign, including its denominator coordinate.
            part={k^(1<<i):v for k,v in tab.items() if k&(1<<i)}
            if not part:continue
            from Surface49 import coeff,vertices
            rows=[];factor=1<<sum(map(len,pref))
            for p in vertices(pref):
                f=[int(coeff(k,p)*factor) for k in part]
                rows.append([sum(a*x for a,x in zip(f,col)) for col in zip(*part.values())])
            du=max(sum(abs(z) for z in row[j:j+3]) for row in rows for j in range(0,len(row),4))
            dw=max(abs(x) for row in rows for x in row[3::4])
            L[i]=max(L[i],(du+dw*r)/w)
    return L,U

def start(g):
    return tuple(g['prefix']),None if g['trim']['option'] else 0

def extend(state,a,r):
    pre,t=state
    assert r in (0,1)
    if a=='loop':
        assert t is None
        return pre,r
    return pre[:a]+(pre[a]+str(r),)+pre[a+1:],t

def action(g,a,st):
    if a=='loop':return {'tool':'read_loop','face':'F1','loop':'Lo'}
    return {'tool':'next_bit','face':'F1','field':g['fields'][a],'depth':len(st[0][a])+1}

class Reader:
    def __init__(self,g):
        self.g=g;self.E=Engine(g)
        self.L,self.T=constants(self.E,False)
        self.grid,self.guess=constants(self.E,True)
        self.memo={}
    def classify(self,state,tau):
        k=(*state,F(tau))
        if k not in self.memo:
            self.memo[k]=self.E.proof(*state,F(tau),DEPTH,CAP)
        return self.memo[k]
    def menu(self,state):
        return [i for i,s in enumerate(state[0]) if len(s)<len(self.g['prefix'][i])+EXTRA]+(
            ['loop'] if state[1] is None else [])
    def pick(self,state,mode):
        assert mode in STRATEGIES
        M=self.menu(state)
        if not M:return None
        if mode=='trim_first' and 'loop' in M:return 'loop'
        if mode in ('even','trim_first','whole'):
            return min(M,key=lambda i:len(state[0][i])-len(self.g['prefix'][i]) if i!='loop' else 0)
        L,T=(self.L,self.T) if mode=='gain' else (self.grid,self.guess)
        return max(M,key=lambda i:L[i]/(2<<len(state[0][i])) if i!='loop' else T)
    def step(self,state,tau,mode='gain'):
        proof=self.classify(state,tau)
        if proof['verdict']!='unknown':return None,proof
        return self.pick(state,mode),proof
    def play(self,tau,mode,reply,st=None):
        state=start(self.g) if st is None else st
        history=[];records=[]
        while True:
            if mode=='whole' and self.menu(state):
                a=self.pick(state,mode);proof=None
            else:a,proof=self.step(state,tau,mode)
            if mode!='whole' and len(history)>=MAXREAD:a=None
            if a is None:
                return dict(history=history,states=records,terminal=proof,
                            price=len(history),final=state)
            q=action(self.g,a,state)
            records.append((state,proof))
            r=reply(a,state)
            history.append([q,r])
            state=extend(state,a,r)
