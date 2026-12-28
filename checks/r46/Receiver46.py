"""Classify or continue on a valid (h,w,r) record. No access to example identities."""
from fractions import Fraction as Q
import sys,json
from pathlib import Path
def intervals(s):
    if len(s)!=3 or any(set(a)-{'0','1'}for a in s):return None
    return [(Q(k,d)+Q(int('0'+w,2)*g,(1<<len(w))*d),Q(k,d)+Q((int('0'+w,2)+1)*g,(1<<len(w))*d))
            for w,(k,d,g)in zip(s,[(0,1,8),(47,63,1),(15,63,1)])]
def cap(h,w,r):return 128*w/((w+r)*(24-h))
def state(s,n=0):
    v=intervals(s)
    if v is None:return 'invalid'
    (h,H),(w,W),(r,R)=v
    x=cap(h,w,R);y=cap(H,W,r);g=Q(1,n) if n else Q(0)
    g0=x<5-g;g1=y>5+g
    return ('mixed' if g1 else 'pass') if g0 else ('fail'if g1 else 'excluded')
def joint(n,code):
    a=json.loads(Path(__file__).with_name('Protocol46.json').read_bytes())[str(n)];s=['']*3
    for x in code:
        if not isinstance(a,list)or x not in '01':return dict(status='bad history')
        s[a[0]]+=x;a=a[1+int(x)]
    out=state(s,n)
    if a is None:assert out!='mixed'
    return dict(words=s,status=out,request='hwr'[a[0]] if isinstance(a,list)else None)
def reuse(records,n):
    S=[state(s,n)for s in records]
    if 'invalid'in S or 'excluded'in S or not S:return 'conflict'
    if len(set(S))==1 and S[0]!='mixed':return 'reuse '+S[0]
    if 'pass'in S and 'fail'in S:return 'different'
    return 'need fields'
def run():
    for n in (10,20,40,100):
        fields=['','',''];code=''
        for step in range(21):
            result=joint(n,code)
            assert result['words']==fields
            if result['request'] is None:break
            i='hwr'.index(result['request'])
            # One sample of the specified oracles. It cannot enter the above selector.
            t=[Q(5,8),Q(1,4),Q(3,4)][i]
            word=str((t*2**(1+len(fields[i]))//1)%2)
            fields[i]+=word;code+=word
        assert result['status']=='fail'
        print(n,code,result)
    traces=[]
    for H in [(Q(37,8),Q(47,63),Q(1,4)),(Q(151,32),Q(191,252),Q(5,21))]:
        code='';record=[]
        while True:
            ans=joint(20,code)
            if not ans['request']:break
            j='hwr'.index(ans['request'])
            # simulator isolated from joint(): buy the requested suffix bit only
            x=(H[0]/8,H[1]*63-47,H[2]*63-15)[j]
            bit=(x*(1<<(1+len(ans['words'][j])))//1)%2
            record.append([ans['request'],bit]);code+=str(bit)
        print('paid trace',code,record,ans)
        traces.append(code)
    assert traces==['1001011','1001010']
    assert reuse([['000','',''],['001','','']],40)=='reuse pass'
    assert reuse([['000','',''],['111','','']],40)=='different'
    assert reuse([['','',''],['000','','']],40)=='need fields'
if __name__=='__main__':
    if len(sys.argv)>1:print(joint(int(sys.argv[1]),sys.argv[2]if len(sys.argv)>2 else ''))
    else:run()
