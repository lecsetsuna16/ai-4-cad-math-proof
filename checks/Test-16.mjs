// Finite challenges, distinct from the exact certification in Check-16.
import {strict as a} from 'node:assert'
import {here,read,h,history,pix,rat,reference2,live} from './History-16.mjs'
import {condition} from './Raw-16.mjs'
import {desk} from './Ask-16.mjs'
import {validate} from './Cert-16.mjs'
const cases=read(here('Cases-16.json')).cases,cert=read(here('Proof-16.json'))
for(const [id,rows] of Object.entries(cases)){
 const P=history(rows),v=cert[id]
 const go=desk(rows,v)
 if(P.status!=='both')continue
 a(v.price!==null)
 a(v.deleted.every(Boolean))
 const all='1'.repeat(v.plan.length)
 a.equal(go(all).decision,'accept')
 for(let j=0;j<all.length;j++){
    a.equal(go(all.slice(0,j)+'0').decision,'reject')
    const y=go(all.slice(0,j))
    a.equal(y.spent+y.remaining,v.price)
 }
}
for(const [id,status] of Object.entries({empty:'indistinguishable',noPromise:'indistinguishable',plainPass:'accept',legacyOutside:'reject'}))
 a.equal(history(cases[id]).noMargin.status,status)
a.equal(history(cases.conflict).status,'inconsistent')
a.equal(history(cases.noPromise).status,'outside-promise')
a.equal(history(cases.line).F.length,149)
a.equal(history(cases.single).F.length,1)
a(live(history(cases.single).F,rat('0.55')))
const triplet=['same','transition','relief']
a.deepEqual(triplet.map(k=>cert[k].price),[142,141,140])
for(const id of triplet){
 a.deepEqual(history(cases[id]).F,history(cases.same).F)
 cases[id].forEach(([v,x,y],i)=>{
   a.equal(v,cases.same[i][0]);a(rat(y).sub(rat(x)).eq('1/50'))
 })
}
const prior=t=>[['D','0.39927192','9.75'],['D','0.69529911',t]]
const z=condition(cases.A,prior('9.131'))
a(z.lower===1&&z.upper===1&&z.next.kind==='R')
a(live(z.inner,rat('0.8465')))
a.equal(condition(cases.A,prior('9.140')).decision,'accept')
a.equal(condition(cases.A,prior('9.160')).decision,'unresolved')
a.equal(condition(cases.A,[['R','0.0','10.04']]).upper,141)
a.equal(condition(cases.single,[['R','0.55','10.85']]).decision,'unresolved')
// Intentional corruption must not produce a certificate.
for(const fault of [v=>v.U[70][0]=25200000,v=>v.plan[0][3]+=10000000,v=>v.deleted[0]='3/5']){
 const c=structuredClone(cert.A)
 fault(c)
 a.throws(()=>validate(history(cases.A),c))
}
// Independent direct minimization at sampled world-space wall points.
// Probe placement is frozen first. For each fixed non-axis location check
// the transfer implication for many candidate alternatives, also at z != 0.
const B=10.04,r=9.96,g=.5625,s=1.25
const {abs,sqrt,min,max,hypot}=Math
let seed=7331
const rand=()=>((seed=(1664525*seed+1013904223)>>>0)/4294967296)
let trials=0,hits=0,jumps=0
for(const id of ['C','held','transition','relief']){
 const P=history(cases[id]),knots=[0,1]
 for(const [a,b] of P.M)knots.push(a.show(),b.show())
 for(const [a] of [...P.ridges,...P.valleys])knots.push(a.show())
 const radius=v=>P.ridges.reduce((b,[w,l])=>max(b,l.show()-40*abs(v-w.show())),B)
 const points=knots.map(v=>[v,radius(v)])
 // Independently minimize the nominal ellipse part using planar normals.
 function nearest(X,Y){
   let a=0,b=1
   for(let i=0;i<55;i++){
     const v=(a+b)/2
     if(g*B*v+Y*v/sqrt(1-v*v)<s*X)a=v
     else b=v
   }
   const v=(a+b)/2
   let val=Infinity,c
   for(const [u,rr] of [[v,radius(v)],...points]){
     const d=hypot(X-s*rr*u,Y-rr*sqrt(1-u*u))
     if(d<val){val=d;c=rr*u}
   }
   return {val,c}
 }
 for(let j=0;j<60;j++){
   const x=rand()*4.51,y=rand()*3,Z=rand()*3.6
   let lo=0,hi=x
   for(let i=0;i<50;i++){
     const h0=(lo+hi)/2,k=s*(x-h0)/y
     if(nearest(h0,0).c<B*k/hypot(1,k))lo=h0
     else hi=h0
   }
   const H=(lo+hi)/2,D=nearest(H,0).val
   if(nearest(H-1e-7,0).c+1e-4<nearest(H+1e-7,0).c)jumps++
   const w=pix(Math.round(H/4.482*1e8))
   a(abs(sqrt(reference2(P,w).show())-nearest(h(w).show(),0).val)<1e-7)
   // Only use a genuine reference point as an upper bound at Z and
   // sample points of the same fixed alternative as an upper bound there.
   const dn=hypot(nearest(x,y).val,max(0,Z-2))
   for(const [l,b] of P.F)for(let i=0;i<=12;i++){
     const t=l.show()+(b.show()-l.show())*i/12
     const tip=hypot(H-s*r*t,r*sqrt(1-t*t))
     let d=Infinity
     for(const dv of [-.0015,-.0003,0,.0003,.0015])for(const k of [0,.4,.8,1.2,1.6,2]){
       const v=t+dv,rr=B+(1-k*k/4)*(r+40*abs(dv)-B)
       d=min(d,hypot(x-s*rr*v,y-rr*sqrt(1-v*v),Z-k))
     }
     if(dn-d>.02000001){hits++;a(D-tip>.02-1e-7)}
     trials++
   }
 }
}
a(hits>0)
console.log('PASS bit histories, raw alternatives, same-site triplet, corruption tests')
console.log('Finite geometry checks:',trials,'tested,',hits,'strict antecedents,',jumps,'contact jumps')
