// The only online inputs are a public point record, any supplied
// orientation bits OR optional probe readings, and the visible query.
// Node >=18. The no-argument replay also generates synthetic test cases.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {q,min,max,sqrtUp,seq} from './SectionMath.mjs'
import {polygon,lift,height,vertical,query,one,zero} from './SurfaceRange.mjs'
const data=JSON.parse(readFileSync(new URL('Geometry-13.json',import.meta.url),'utf8'))
const {cells:n,worldPoints:cloud,noncyclic:extra}=data
const eta=q(data.vertexError),k=q(data.kappa),eps=q(data.epsilon),noise=q(data.probeError)
const eq=(x,y)=>assert(q(x).eq(y),String(x)+' != '+y)
const log=x=>console.log(JSON.stringify(x))
const parse=v=>{
 const s=v.trim(),a=s.match(/^(-?\d+)\.(\d+)$/)
 return a?q(a[1]+a[2]).div(10n**BigInt(a[2].length)):q(s)
}
const order=seq(n),H=q('4/25'),zp=q('254/25'),tau=q('1/2000')
const blank='?'.repeat(n)
assert.equal(data.unit,'mm');eq(eta,'1/500');eq(k,'1/50');eq(eps,'1/20');eq(noise,'1/100')
assert(n>=1&&cloud.length===2*(n+1))
const Y=j=>2*j,flip=j=>j%2?-1:1
const target=j=>[0,Y(j),zp]
// Public footprint. All adjacency between square cells is known. Only
// the local diagonal is missing. Sort by physical XY to disregard order.
function record(j,e=eta){
 const P=cloud.filter(([,y])=>Math.abs(y-Y(j))===1).map(p=>p.concat(e))
 assert.equal(P.length,4)
 const R=polygon(P)
 for(const [x,y,z] of R){
    eq(x.abs(),1);eq(y.sub(Y(j)).abs(),1)
    const high=x.eq(y.sub(Y(j)).mul(flip(j)))
    eq(z,x.mul(2).add(10).add(high?H:0))
 }
 return P
}
function locks(j,bit){
 if(bit==='?')return []
 const t=flip(j)*(bit==='1'?1:-1)
 return [[[-1,Y(j)-t],[1,Y(j)+t]]]
}
function cells(bits=blank,e=eta,curvature=k){
 assert(bits.length===n&&/^[01?]+$/.test(bits))
 return order.flatMap(j=>lift(record(j,e),curvature,locks(j,bits[j])))
}
const maxHi=eta.add(k),loNow=H.sub(maxHi).div('12/5'),loAfter=H.sub(maxHi).div('51/50')
const a=maxHi.add(noise),b=loNow.sub(noise)
assert(a.lt('1/25')&&q('1/25').lt(b)&&eps.mul(2).lt(loAfter.sub(maxHi)))
// A disallowed reading gives no inference under this sensor contract.
function identify(y){
 if(noise.neg().le(y)&&y.le(a))return '1'
 if(b.le(y)&&y.le(H.add(maxHi).add(noise)))return '0'
 throw Error('probe reading contradicts the certified separation bands')
}
function classify(bits,command,point){
 const r=query(cells(bits),point,command,tau,eps)
 const verdict=q('1/10').le(r.small.lower)?'pass':r.large.upper.lt('1/10')?'fail':'review'
 return {bits,command,point,verdictAt01:verdict,...r}
}
function readArgs(mode,opts){
 const [u,x,y,z,fields=blank]=opts
 const bits=mode==='--probe'?fields.split(',').map(t=>identify(parse(t))).join(''):fields
 log(classify(bits,parse(u),[x,y,z].map(parse)))
}
// Independent reconstruction of triangle bounds by enumerating all
// noncrossing triangulations and evaluating barycentric coordinates.
function triangulations(P){
 if(P.length===2)return [[]]
 const out=[]
 for(let j=1;j+1<P.length;j++)for(const L of triangulations(P.slice(0,j+1)))
 for(const R of triangulations(P.slice(j)))out.push([...L,...R,[P[0],P[j],P.at(-1)]])
 return out
}
const orient=(a,b,c)=>b[0].sub(a[0]).mul(c[1].sub(a[1])).sub(b[1].sub(a[1]).mul(c[0].sub(a[0])))
const coincident=(t,p)=>t[0].eq(p[0])&&t[1].eq(p[1])
function direct(T,p){
 for(const [a,b,c] of T){
   const D=orient(a,b,c),W=[orient(p,b,c),orient(a,p,c),orient(a,b,p)].map(x=>x.div(D))
   if(W.some(t=>t.lt(0)))continue
   const result=[-1,1].map(sign=>[a,b,c].reduce((acc,t,i)=>{
     const bend=t[0].sub(p[0]).sq().add(t[1].sub(p[1]).sq()).mul(k).div(2)
     return acc.add(W[i].mul(t[2].add(t[3].add(bend).mul(sign))))
   },zero))
   return result
 }
 return null
}
function compare(P,edge=[]){
 const all=triangulations(polygon(P)).filter(T=>edge.every(E=>
    T.some(F=>E.every(p=>F.some(a=>coincident(a,p))))))
 assert(all.length)
 const C=lift(P,k,edge),w=vertical(C)
 let cnt=0
 function check(p){
    const values=all.map(T=>direct(T,p)).filter(t=>t!==null)
    if(!values.length)return
    assert.equal(values.length,all.length)
    const x=height(C,p)
    eq(x[0],values.map(t=>t[0]).reduce(min));eq(x[1],values.map(t=>t[1]).reduce(max))
    assert(x[1].sub(x[0]).le(w.spread))
    cnt++
 }
 check(w.xy)
 const B=height(C,w.xy)
 eq(w.spread,B[1].sub(B[0]))
 const X=P.map(t=>q(t[0])),Y=P.map(t=>q(t[1]))
 for(const i of seq(13))for(const j of seq(13)){
   const val=(V,n)=>V.reduce(min).mul(12-n).add(V.reduce(max).mul(n)).div(12)
   check([val(X,i),val(Y,j)])
 }
 return {edge,triangulations:all.length,checked:cnt,vertical:w}
}

function run(){
 const planeSquare=q('21/250').sq().add(q('9/200').sq())
 assert(planeSquare.lt(q('12/125').sq())&&q('12/125').div(2).add(tau).add('1/1000000000').lt(eps))
 log({check:'world',n,currentDiameterMax:'12/125',highMax:maxHi,lowNowMin:loNow,
    lowAfterMin:loAfter,reportedHighMax:a,reportedLowMin:b,taskThreshold:'1/10'})
 for(const e of [zero,eta]){
    const W=vertical(cells(blank,e)),B=vertical(cells('1'.repeat(n),e))
    eq(W.spread,H.add(k.add(e).mul(2)));eq(B.spread,k.add(e).mul(2))
    log({check:'max-vertical',vertexError:e,unknown:W,retained:B})
 }
 const choices=[
    [blank,0,target(0)],[blank,1,target(0)],
    ['1'+'?'.repeat(n-1),1,target(0)],['0'+'?'.repeat(n-1),1,target(0)],
    [blank,'1/2',[0,3,9]],[blank,'1/3',['-3/7','1/5',14]],
    [blank,0,[0,'-15/4',-3]],[blank,1,[0,1,5]]]
 for(const [i,[bits,u,p]] of choices.entries()){
    const out=classify(bits,u,p)
    if(i<4)assert.equal(out.status,i===1?'impossible':'certified')
    if(i===2||i===3)assert.equal(out.verdictAt01,i===2?'fail':'pass')
    if(i===6){eq(out.small.plSquared,out.large.plSquared);eq(out.small.plSquared,'265/16')}
    if(i===7){eq(out.small.plSquared,0);eq(out.large.plSquared,0)}
    log({check:'material',...out})
 }
 let exact=0,noisy=0,tests=0
 assert(n<=8)
 for(const z of seq(2**n)){
    const bits=z.toString(2).padStart(n,'0')
    const geometry=cells(bits,zero,zero)
    const readings=[]
    for(const i of order){
       // Affine exact members. On the V-shaped lower patch
       // the orthogonal feet stay inside the central square.
       const m0=query(geometry,target(i),0,tau,eps)
       const m1=query(geometry,target(i),1,tau,eps)
       for(const [u,r] of [[0,m0],[1,m1]]){
         const b=q('2/25'),den=one.add(b.sq()).add(q(2-2*u).add(b).sq())
         const d=bits[i]==='1'?zero:H.sq().div(den)
         eq(r.small.plSquared,d);eq(r.large.plSquared,d)
         exact+=2
       }
       // Choose both extremes of each error interval. The enclosing
       // rational sqrt cannot change the reported bit in either case.
       const upper=sqrtUp(m0.large.plSquared,1000000000n)
       const lower=max(0,upper.sub('1/1000000000'))
       for(const e of [noise,noise.neg()]){
         assert.equal(identify(lower.add(e)),bits[i])
         assert.equal(identify(upper.add(e)),bits[i])
         noisy++
       }
       readings.push(upper)
    }
    assert.equal(readings.map(identify).join(''),bits)
    tests++
 }
 log({check:'binary-patterns',tests,exactSquaredDistances:exact,noiseEndpoints:noisy})
 for(const c of [compare(record(0)),compare(record(0),locks(0,'1')),compare(record(0),locks(0,'0')),compare(extra.points),
   compare(extra.points,extra.locks),compare(extra.points,[[[4,0],[2,4]]])])
    log({check:'triangles',...c})
 log({status:'PASS'})
}
const [mode,...params]=process.argv.slice(2)
if(mode==='--query'||mode==='--probe')readArgs(mode,params)
else if(mode===undefined)run()
else throw Error('expected --query or --probe')
