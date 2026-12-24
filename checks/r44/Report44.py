"""Costs for one published packet convention. No geometry measurements are bought by rechecking."""
from CheckAtlas44 import *
import gzip,csv
def report():
    out=[]
    def add(n,t,J,cap):
        sites=menu(n);ids=[sites.index(p)for p in J]
        w=(len(sites)-1).bit_length();m=len(J)
        payload=0
        for i in sorted(ids):payload=payload*2**w+i
        b=bytes([n,m])+payload.to_bytes((w*m+7)//8,'big')
        assert [int.from_bytes(b[2:],'big')>>(w*(m-i-1))&((1<<w)-1)for i in range(m)]==sorted(ids)
        assert len(set(ids))==len(ids)
        z=vertices(J,True);assert z and not any(positive(x,F(cap,2**32))for x in z)
        assert F(cap,2**32)<=t
        out.append([str(t),n.bit_length()-1,len(sites),m,2*m*(n.bit_length()-1),w*m,(math.comb(len(sites),m)-1).bit_length(),b.hex(),len(b),cap,str(F(cap,2**32))])
    for a,r in zip(read('Scale')['cost'],[k for k in read('Fine')if k['chosen']is not None],strict=True):
        add(a['n'],F(a['t']),[tuple(map(F,q))for q in r['positions']],a['maxCeil'])
        assert out[-1][7]==a['hex']
    for k,n,key in [('Grid',32,'Q'),('Free',64,'upper')]:
        r=read(k);add(n,F(1,100),[tuple(map(F,q))for q in r[key]],r['ceil'])
    with open('Costs44.csv','w',encoding='utf8',newline='')as f:
        w=csv.writer(f);w.writerow(['t_um','dyadic_depth','reduced_menu','size','explicit_pair_bits','index_bits','rank_bits','packet_hex','packet_B','ceil_in_2^-32','upper_um']);w.writerows(out)
    with open('Curve44.csv','w',encoding='utf8',newline='')as f:
        w=csv.writer(f);w.writerow(['n','m','optimal_strict_lower_numerator','upper_numerator','denominator','ids','coarse_mother_num','unscaled_design_num'])
        a=read('Atlas')
        for m,t,J,_ in a['curve']:w.writerow([8,m,t-1,t,a['den'],' '.join(map(str,J)),a['mother'][m][1],a['unscaled'][m][4]])
    G=json.loads(gzip.decompress(Path('Shell44.json.gz').read_bytes()))
    sizes={r['key']:len(json.dumps(r,separators=(',',':'),ensure_ascii=True).encode())for r in G['nets']}
    print('actual grids',len(sizes),'individual JSON bytes',sum(sizes.values()),'all-grid-bad',sizes['all-grid-bad'])
    print('packet prices',[(k[0],k[1],k[3],k[8])for k in out])
if __name__=='__main__':report()
