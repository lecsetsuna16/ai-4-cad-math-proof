// Direct decoder for the supplied examples. Lengths in mm.
// Inputs: certified plan, public prior and readings only.
// No numerical projection or true control values are used for decoding.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {q,seq,tensor,dot,min,max,rowNorm,sqrtUp} from './SectionMath.mjs'
const read=f=>JSON.parse(readFileSync(new URL(f,import.meta.url),'utf8').replace(/^\uFEFF/,''))
const P=read('Sections-12.json'),D=read('SectionProof-12.json')
const a=q(P.A),eta=q(P.noise),m=q(P.m),g=q(P.slope)
const step=q('1/1000'),round=x=>{
 const p=q(x).div(step)
 const b=p.abs(),h=(2n*b.n+b.d)/(2n*b.d)
 return q(p.n<0n?-h:h).mul(step)
}
function prepare(key){
 const B=P.cases[key],d=D[key]
 assert(d.status==='certified')
 const M=tensor(d.U.M,tensor(d.X.M,d.Y.M))
 const V=tensor(d.U.V,tensor(d.X.V,d.Y.V))
 const {L,d2}=d.geom
 const beta=m.mul(L).sq(),t=q(d2)
 assert(q('2/3').le(g.sub(L))&&q(B.X.at(-1)).lt(P.plate[0]))
 assert(eta.mul(2).sq().le(t.sub(m.mul(2).mul(a)).sub(beta)))
 const A=M.map(v=>a.mul(rowNorm(v)))
 const high=A.map(b=>sqrtUp(t.add(b.sq()).add(m.mul(2).mul(b))).add(eta))
 function radii(readings){
   const r=readings.map((w,i)=>beta.add(A[i].sq()).add(q(w).mul(4).mul(eta)).div(m.mul(4)))
   const perCoeff=V.map(row=>dot(row.map(x=>x.abs()),r).add(step.div(2)))
   return {perCoeff,answer:perCoeff.reduce(max).mul('5/6')}
 }
 const worst=radii(high)
 assert(worst.answer.le(P.eps),'uniform certificate failed')
 function decode(record){
   const w=record.map(q)
   assert(w.length===M.length&&w.every((x,i)=>eta.le(x)&&x.le(high[i])),'reading count or range')
   const values=w.map((v,i)=>{
     const lo=t.sub(beta).sub(v.add(eta).sq()).div(m.mul(2))
     const hi=t.add(A[i].sq()).sub(v.sub(eta).sq()).div(m.mul(2))
     assert(lo.le(hi)&&lo.le(A[i])&&A[i].neg().le(hi))
     return lo.add(hi).div(2)
   })
   const theta=V.map(row=>min(a,max(a.neg(),round(dot(row,values)))))
   return {theta,readingBound:radii(w).answer,uniformBound:worst.answer}
 }
 return {M,beta,t,decode,worst}
}
const [key,record]=process.argv.slice(2)
if(key){
 const ans=prepare(key).decode(record.split(',').map(t=>{
   const s=t.trim(),a=s.match(/^(\d+)\.(\d+)$/)
   return a?q(a[1]+a[2]).div(10n**BigInt(a[2].length)):q(s)
 }))
 console.log(JSON.stringify(ans))
}else{
 // A separate, post-selection test fixture. The measured intervals
 // certify that each candidate reading really can come from the body.
 const fixture=[150,-200,180,100,-170,230,-180,50,120,-200,200,90].map(n=>q(n).div(1000))
 for(const k of Object.keys(D)){
   const {M,beta,t,decode,worst}=prepare(k)
   const z=fixture.slice(0,M.length)
   function replay(truth,i=0){
     const readings=M.map((row,j)=>{
       const v=dot(row,truth)
       const lo=sqrtUp(t.sub(beta).sub(m.mul(2).mul(v))).sub('1/1000000')
       const hi=sqrtUp(t.add(v.sq()).sub(m.mul(2).mul(v)))
       const w=round(lo.add(hi).div(2).add(q((j+i)%2?-3:3).div(1000)))
       assert(w.sub(lo).le(eta)&&hi.sub(w).le(eta),'uncertified synthetic observation')
       return w
     })
     const ans=decode(readings)
     const err=ans.theta.map((v,i)=>v.sub(truth[i]).abs()).reduce(max)
     assert(err.mul('5/6').le(ans.readingBound)&&ans.readingBound.le(worst.answer))
     return {readings,truth,...ans,coeffMaxError:err}
   }
   const main=replay(z)
   for(let i=0;i<4;i++)replay(seq(z.length).map(j=>(i<2?i===1:(i+j)%2)?a:a.neg()),i)
   console.log(JSON.stringify({case:k,...main,uniformBoundMM:worst.answer.show(),fixturesChecked:5}))
 }
}
