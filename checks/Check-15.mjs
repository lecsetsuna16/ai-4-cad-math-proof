// Independent exact checker. No floating point search or triangulation
// enumeration for the bore. The bent regression reuses R14's range routine.
import {strict as a} from 'node:assert'
import {readFileSync} from 'node:fs'
import {q} from './SectionMath.mjs'
import {bent} from './BentCheck-15.mjs'
const read=p=>JSON.parse(readFileSync(p,'utf8').replace(/^\uFEFF/,''))
const c=read(new URL('Cases-15.json',import.meta.url))
const cert=read(process.argv[2]??new URL('Proof-15.json',import.meta.url))
const B=q(c.nominal), r=q(c.critical).sub(c.margin), m=q(c.minRadius),L=q(c.lipschitz)
const e=q(c.noise),Z=q(0),G=c.storageGrid
a(Number.isSafeInteger(G)&&G>0)
const pixel=x=>{a(Number.isSafeInteger(x));return q(x).div(G)}
a(q(c.critical).add(c.margin).eq(B)&&m.le(r)&&Z.lt(m))
a(Z.lt(e)&&Z.lt(L)&&e.mul(2).lt(B.sub(r)))
a(B.le(c.maxRadius)&&Z.lt(c.halfHeight))
function check(o,result){
 const {U,solutions,simple}=result
 const s=q(o.s),g=s.sq().sub(1),cap=B.div(r)
 const A=q(o.p).add(B.sub(r).div(L)),H=q(o.q).sub(B.sub(r).div(L))
 const b2=B.sq(),r2=r.sq(),gR=g.mul(B)
 a(o.sign===1||o.sign===-1)
 a.equal(o.name,result.name)
 a(Z.lt(o.p)&&A.lt(H)&&q(o.q).lt(1))
 a(Z.lt(g)&&s.mul(c.maxRadius).lt(c.halfBox))
 a(b2.lt(m.sq().mul(g.mul(q(o.p).sq()).add(1)))) // no competing pre-edit tip
 a(gR.lt(r)&&g.mul(b2).mul(4).le(L.mul(2).mul(r.sub(gR))))
 a(e.mul(2).lt(B.div(s)))
 const radMin2=b2.sub(r2).sub(e.mul(4).mul(B)).add(e.sq().mul(4)).div(g.mul(r2))
 a(Z.lt(radMin2))
 // |width'| < 1 on the entire center ranges
 a(e.mul(2).mul(cap).sq().lt(s.sq().mul(b2).mul(radMin2)))
 a(e.mul(2).mul(g).lt(L))
 const h=w=>g.mul(r).mul(w).div(s)
 const ref2=(k,w)=>k==='D'?b2.sub(h(w).sq().div(g)):b2.mul(g.mul(w.sq()).add(1))
 // Verify width_k(w) <= gap exactly. When squaring, check the sign first.
 function fits(k,w,gap){
   if(gap.lt(0))return false
   if(k==='D'){
     const v=b2.sub(r2).add(e.sq().mul(4)).sub(g.mul(r2).mul(gap.sq()))
     return v.le(0)||v.sq().le(e.mul(4).sq().mul(ref2(k,w)))
   }
   const v=B.sub(r).sub(L.mul(gap))
   return v.le(0)||v.sq().mul(g.mul(w.sq()).add(1)).le(e.mul(2).sq())
 }
 function step(k,t,x,y){
   const end=k==='D'?cap:q(1),w=t==='cap'?end:pixel(t)
   a(Z.le(w)&&w.le(end)&&x.le(H))
   // Every admissible center w' whose open interval hits x is <=w.
   a(w.eq(end)||fits(k,w,w.sub(x)),'outer left bound')
   a(fits(k,w,y.sub(w)),'outer right bound')
 }
 function verifyPlan(plan,i,j,err=e){
   let x=A
   for(const [k,index,end,gate] of plan){
     const w=pixel(index),y=pixel(end),T=pixel(gate)
     a((k==='D'||k==='R')&&Z.le(w)&&w.le(k==='D'?cap:1))
     a(x.lt(y)&&err.lt(T)&&T.add(err).sq().le(ref2(k,w)),'false rejection risk')
     // Actual material contains a radius-r point at any failed direction.
     // Convex in t; strict test at both endpoints handles the closed segment.
     for(const t of [x,y]){
       const bad2=k==='D'?
         g.mul(t.sq()).add(1).mul(r2).sub(s.mul(2).mul(h(w)).mul(t).mul(r)).add(h(w).sq()):
         g.mul(w.sq()).add(1).mul(r.add(L.mul(w.sub(t).abs())).sq())
       a(bad2.lt(T.sub(err).sq()),'missed failed direction')
     }
     x=y
     if(k==='D')i--
     else j--
   }
   a(i===0&&j===0&&H.le(x),'incomplete or mispriced plan')
   return x
 }
 a(Array.isArray(U)&&U.length===solutions.length&&U.length>0)
 a(pixel(U[0][0][0]).eq(A))
 const costs=[]
 for(let i=0;i<U.length;i++){
   const sol=solutions[i],n=U[i].length-1
   a(n>=0&&sol.D===i&&sol.R===n&&(!i||n<solutions[i-1].R))
   for(let j=0;j<=n;j++){
     const [end,d,rp]=U[i][j],y=pixel(end)
     if(i>0)step('D',d,pixel(U[i-1][j][0]),y)
     if(j>0)step('R',rp,pixel(U[i][j-1][0]),y)
     if(j<n)a(y.le(H),'no certified lower bound')
   }
   const x=verifyPlan(sol.plan,i,n)
   const prev=n?U[i][n-1][0]/G:'-'
   costs.push(i*c.prices.D+n*c.prices.R)
   console.log(o.name,'D',i,'R',n,'upper with one fewer R',prev,'covered to',x.show())
 }
 a.equal(solutions.at(-1).R,0)
 verifyPlan(simple,solutions.at(-1).D,0)
 const short=read(new URL('Short-15.json',import.meta.url))
 if(short.shape===o.name){
   // A second, small lower certificate for equal prices.
   const middle=A.add(H).div(2)
   a(A.eq('63/250')&&middle.eq('11/20')&&H.eq('106/125'))
   a(fits('D',cap,q('1515/10000'))&&fits('D',q('351/500'),q('1489/10000')))
   a(fits('R',q(1),q('19/10000'))&&q('73/500').sq().lt(radMin2))
   a(short.D===2&&short.R===2&&q(short.extraSlack).eq('1/10000'))
   a(solutions.some(v=>v.D===short.D&&v.R===short.R))
   verifyPlan(short.plan,short.D,short.R,e.add(short.extraSlack))
   a.equal(short.privateFailures.length,short.plan.length)
   short.privateFailures.map(q).forEach((t,i)=>{
     a(A.le(t)&&t.le(H))
     short.plan.forEach(([k,index],j)=>{
       const w=pixel(index)
       // One fixed failing surface for each deletion. On every surviving
       // test its full closed observation band overlaps the nominal one.
       a.equal(fits(k,w,w.sub(t).abs()),i!==j)
     })
   })
   console.log('PASS short plan, guard band and all four private alternatives')
 }
 a(c.prices.D>0&&c.prices.R>0)
 console.log(o.name,'least price',Math.min(...costs),'simplified probe positions (mm)',
   simple.map(row=>String(h(pixel(row[1])).mul(o.sign))))
 return {h,s,g,A,H}
}
a.deepEqual(cert.bent,JSON.parse(JSON.stringify(bent())))
console.log('PASS bent scalar/threshold/exact/noisy regressions')
a.equal(cert.bores.length,c.shapes.length)
const [east,west]=c.shapes.map((o,i)=>check(o,cert.bores[i]))
// Transfer. The old D queries are still on the west geometry's medial axis.
// At t=-0.55 the distances at all three are exactly nominal.
const t=q('-11/20')
a(west.A.le(t.neg())&&t.neg().le(west.H)&&c.shapes[1].sign===-1&&c.shapes[0].sign===1)
for(const row of cert.bores[0].simple){
 const h=east.h(pixel(row[1]))
 a(h.le(west.g.mul(B).div(west.s)))
 const ds=B.sq().sub(h.sq().div(west.g))
 const tip=west.g.mul(t.sq()).add(1).mul(r.sq()).sub(west.s.mul(2).mul(h).mul(t).mul(r)).add(h.sq())
 a(ds.le(tip))
}
console.log('PASS upper and lower certificates, threshold gates, transfer collision')
