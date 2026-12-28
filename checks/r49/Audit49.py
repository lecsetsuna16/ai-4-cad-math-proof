"""Top-level independent replayer. Does not import build, compression, solver, selection or prior examples."""
from VerifyGeom49 import *
from AuditTube49 import audit
import sys,hashlib,csv
def raw(v):return json.dumps(v,sort_keys=True,separators=(',',':'),default=str,ensure_ascii=False).encode()
def load(s):return json.loads((root/(s+'49.json')).read_bytes())
def locked(g,p):
    return dict(g,terms={'0':pt(controls(g),p)},prefix=[],fields=[])
def cert_peak(g,flag,t,kind):
    assert kept(g,flag,V(t['uv']))
    assert n2(deviation(g,(),V(t['uv'])))==F(t['lo2'])
    if kind=='rim':
        assert all(k.count(q)<h for k,h in zip(g['knots'],g['deg']) for q in set(k) if F(q) not in (0,1))
        assert not t['unresolved']
    else:assert F(t['lo2'])<=F(t['hi2'])
    cover(g,collocate(g),[],flag,t,kind)
def iso(g,k,old):
    # Verify the supplied transformation hashes and polynomial identities.
    t=F(3,8)
    U=V(g['knots'][0]);p=g['deg'][0]
    if k=='input':z=g
    if k=='gauge_7':
        z=dict(g,terms={i:[tuple(7*h for h in v) for v in Z] for i,Z in controls(g).items()})
    if k=='insert_3_8':
        # Independent recovery by solving square Greville collocation on U only.
        J=tuple(sorted(U+(t,)));n=len(J)-1-p;nv=len(g['knots'][1])-1-g['deg'][1]
        A=[]
        for i in range(n):
            h=sum(J[i+1:i+1+p])/p
            a=[F(0)]*(2*n-1)
            for j,v in values(J,p,h):a[j]=v
            for j,v in values(U,p,h):a[n+j]=v
            A.append(a)
        for i in range(n):
            b=[v/A[i][i] for v in A[i]]
            for j in range(n):
                if i!=j:A[j]=[a-A[j][i]*x for a,x in zip(A[j],b)]
            A[i]=b
        def mat(Y):
            return [tuple(sum(A[i][n+l]*Y[l*nv+j][k] for l in range(n-1)) for k in range(4))
                    for i,j in product(range(n),range(nv))]
        z=dict(g,terms={i:mat(Y) for i,Y in controls(g).items()},knots=[J,g['knots'][1]])
    if k=='swap':
        z=dict(g)
        for field in ['deg','knots','refKnots','refDeg']:z[field]=g[field][::-1]
        def flip(M,s,y):
            a,b=[len(x)-j-1 for x,j in zip(g[s],g[y])]
            return [M[b*j+i] for i,j in product(range(b),range(a))]
        z['terms']={i:flip(Y,'knots','deg') for i,Y in g['terms'].items()}
        z['ref']=flip(g['ref'],'refKnots','refDeg')
        def swap(e):return [e[i] for i in (1,0,3,2)]
        h=g['trim'];z['trim']=dict(ccw=[a[::-1] for a in reversed(h['ccw'])],
             cw=list(map(swap,h['cw'])),option=swap(h['option']))
    assert hashlib.sha256(raw(z)).hexdigest()==old['law_sha256']
    assert len(raw(z))==old['chart_bytes'] and len(z['terms']['0'])==old['n']
    if k=='input':return
    I=sorted(set(U)|{t});J=sorted(set(V(g['knots'][1])))
    def grid(i,d):return sorted({a+(b-a)*x/d for a,b in zip(i,i[1:]) for x in range(d+1)})
    # Equality at (p+1)*(q+1) unisolvent addresses per common span, for each monomial.
    C=controls(g);D=controls(z)
    for q in product(grid(I,p),grid(J,g['deg'][1])):
        r=q[::-1] if k=='swap' else q
        assert kept(g,1,q)==kept(z,1,r)
        assert eval4(g,ref(g),q,True)==eval4(z,ref(z),r,True)
        for s in C:
            scale=7 if k=='gauge_7' else 1
            assert tuple(scale*x for x in eval4(g,C[s],q))==eval4(z,D[s],r)
def main():
    G=load('Atlas');S={}
    for k,r in G.items():
        g=r['chart'];checkatlas(g,r['atlas']);S[k]=collocate(g)
        var=load('Variants')[k]
        for kind,orig in zip(var['methods'],var['checks']):iso(g,kind,orig)
    print('PASS: rational trims, chart swap, Greville-refit insertion and gauge.',flush=True)
    audit(G,S,load('Tube'),load('Dimension'))
    reg=load('Regression')
    assert [y['proof']['verdict'] for y in reg]==['pass','reject','reject','reject','pass','pass',
        'pass','reject','reject','pass','reject','pass']
    for h in reg:
        g=h['chart']
        judge(g,collocate(g),[],0,h['proof'],F(5))
    assert reg[4]['cutoff']['verdict']=='unknown'
    assert reg[-1]['chart']['terms']==reg[-2]['chart']['terms']
    print('PASS: 6 center/trim incl equality, 4 original corner controls, 2 axis controls.',flush=True)
    data=load('Evaluation');src=[(k,V(p),f) for k,p,f in data['drivers_and_cut']]
    assert len(src)==10 and len(data['certificates'])==20
    raw0=json.loads((Path(__file__).parent/'calibration/private_oracle.json').read_bytes())
    refcases={}
    for i,(k,x,h) in enumerate(src):
        g=G[k]['chart']
        assert all(int(a or '0',2)<=v*2**len(a)<int(a or '0',2)+1 for a,v in zip(g['prefix'],x))
        if k=='M':
            r=raw0[i]
            Y=pt(controls(g),x)
            assert x==V(r['drivers']) and r['central_cut']==h
            for y,(a,b,c,w) in zip(Y,map(V,r['poles_mm_w']),strict=True):
                assert y==(1000*w*a,1000*w*b,1000*w*c,w)
        refcases[i]=locked(g,x)
    truths={}
    for r in data['certificates']:
        i=r['row'];h=src[i][2];y=refcases[i];tau=F(r['tau'])
        judge(y,collocate(y),[],h,r['exact'],tau)
        truths[i,tau]=r['exact']['verdict']
    peaks=load('Peaks')
    g=G['M']['chart'];C=peaks['central'];q=V(C['uv'])
    assert n2(deviation(g,V(C['x']),q))==F(C['lo2'])>F(4715,1000)**2 and kept(g,1,q)
    assert all(int(s,2)<=x*2**len(s)<int(s,2)+1 for s,x in zip(g['prefix'],V(C['x'])))
    judge(g,S['M'],g['prefix'],1,C['proof'],F(4716,1000))
    cert_peak(refcases[2],1,peaks['rim'],'rim')
    for i,p in zip((0,2),peaks['inside']):cert_peak(refcases[i],0,p,'peak')
    for i,(L,R) in zip((4,6,8),peaks['peaks']):
        for p in (L,R):cert_peak(refcases[i],0,p,'peak')
        assert (F(L['hi2'])<F(R['lo2']) if i==4 else F(R['hi2'])<F(L['lo2']))
    for r in peaks['restricted']:
        judge(G['T']['chart'],S['T'],r['pref'],r['cut'],r['proof'],F(5))
    print('PASS: global M-cell bound, interior/rim exclusion and dual competitors.',flush=True)
    actions=load('Actions')
    counters=list(csv.DictReader((root/'Costs49.csv').read_text().splitlines()))
    assert len(actions)==100==len(counters)
    identical={};checked=set()
    for act,cost in zip(actions,counters):
        j=act['row'];tau=F(act['tau']);k,x,f=src[j];g=G[k]['chart']
        pref=g['prefix'][:];flag=None
        for l,(ask,ans) in enumerate(act['history']):
            key=(k,tau,act['method'],tuple(pref),flag)
            assert identical.setdefault(key,ask)==ask and ask['face']=='F1'
            if ask['tool']=='read_loop':
                assert flag is None and ans==f and ask['loop']=='Lo'
                flag=ans
            else:
                assert ask['tool']=='next_bit'
                i=g['fields'].index(ask['field'])
                assert ask['depth']==1+len(pref[i])<=len(g['prefix'][i])+6
                assert ans==int(x[i]*2**ask['depth'])%2
                pref[i]+=str(ans)
        p=act['proof'];n=len(act['history'])
        assert (act['method']=='whole' or n<=21)
        assert int(cost['address_plus_answer_bits'])==4*n and int(cost['packed_B'])==(4*n+7)//8
        assert cost['strategy']==act['method'] and int(cost['answer_bits'])==n
        assert truths[j,tau]==p['verdict']==cost['certified']==cost['actual']
        assert len(raw(p))==int(cost['certificate_B'])
        code=(k,tau,tuple(pref),flag,raw(p))
        if code not in checked:
            judge(g,S[k],pref,flag,p,tau);checked.add(code)
    print('PASS: 10 witnesses, two thresholds, 100 histories,',len(checked),'distinct final proofs.')
if __name__=='__main__':
    if not __debug__:raise RuntimeError('enable assertions')
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).with_name('evidence')
    main()
