"""Uniform-cost receiver for registered piecewise rational surfaces with r independent pairs.
Each mode is a separate source contract. unit = um. No calls to source data."""
import sys
def decide(r,m,objective,mode,msg):
    if r<1 or m<1 or objective not in ('product','max')or mode not in ('fixed','adaptive','poles')or set(msg)-set('01'):
        raise ValueError('invalid contract')
    i=0;B=m;out=[]
    def value(field):
        nonlocal i
        if i==len(msg):raise LookupError(field)
        v=int(msg[i]);i+=1;return v
    try:
        for j in range(r):
            if mode=='poles':
                out.append(1 if value('P_%d_2'%(2*j+1)) else -1)
                continue
            x=y=0
            for n in range(1,B+1):
                x=2*x+value('x'+str(j))
                y=2*y+value('y'+str(j))
                if n<B and mode=='fixed':continue
                # u = x+y-1, bounds in units of 2^-n. At level B the current promise
                # forces |u|>=2^-B for a product. For max a nonwinning block can be gray.
                L=x+y-(1<<n);H=L+2
                if objective=='max' and n==B:
                    out.append(1 if L>=0 else -1);break
                if L>=0 or H<=0 or n==B:
                    out.append(1 if L>=0 else -1)
                    if objective=='product'and mode=='adaptive':B=B+1-n
                    break
            if mode=='adaptive'and objective=='max'and out[-1]>0:break
    except LookupError as w:return ('ask',str(w.args[0]))
    if i!=len(msg):raise ValueError('post-stop')
    s=(out.count(-1)%2==0 if objective=='product'else 1 in out)
    return ('stop','reject' if s else 'pass')
if __name__=='__main__':
    r,m,obj,mode,*s=sys.argv[1:]
    print(decide(int(r),int(m),obj,mode,s[0]if s else ''))
