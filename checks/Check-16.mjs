// Independent verifier for a public input file plus a proposed certificate.
// No dependency on History, Plan or Cert. Reconstruct the feasible set by
// endpoint sweep and the axis distance by all ridge intersections.
import assert from 'node:assert/strict'
import {q,min,max} from './SectionMath.mjs'
import {readFileSync} from 'node:fs'
const load=x=>JSON.parse(readFileSync(x,'utf8').replace(/^\uFEFF/,''))
const here=x=>new URL(x,import.meta.url)
const number=x=>{
 const z=/^(-?\d+)\.(\d+)$/.exec(x)
 return z?q(z[1]+z[2]).div('1'+'0'.repeat(z[2].length)):q(x)
}
const B=q('251/25'),r=q('249/25'),g=q('9/16'),s=q('5/4'),E=q('1/50'),e=q('1/100')
const A=q('63/250'),H=q('106/125'),C=B.div(r),n=q(0),u=q(1),p=q('1/4'),z=q('17/20')
const scale=x=>{assert(Number.isSafeInteger(x));return q(x).div(100000000)}
const F=(h,b,v)=>s.mul(b).mul(v).sub(h).sq().add(b.sq().mul(u.sub(v.sq())))
const radial=(b,w)=>F(n,b,w)
const axis=w=>q('2241/500').mul(w)
const order=sites=>[...new Set(sites.map(String))].map(q).sort((a,b)=>a.lt(b)?-1:b.lt(a)?1:0)
const covers=(P,t)=>P.parts.some(([x,y])=>x.le(t)&&t.le(y))
function derive(raw){
 const rows=raw.map(row=>row.map(number))
 const samples=[[p,B,B],[z,B,B]]
 function invalid(){return {status:'inconsistent'}}
 for(const [x,a,b] of rows){
   if(a.sub(b).n>0n||u.lt(x.abs()))return invalid()
   if(x.le(p)||z.le(x)){
     if(a.le(B)&&B.le(b))continue
     return invalid()
   }
   samples.push([x,a,b])
 }
 for(const [x,a,b] of samples){
   if(b.lt('497/50')||q('507/50').lt(a))return invalid()
   for(const [y,l] of samples)if(b.add(x.sub(y).abs().mul(40)).lt(l))return invalid()
 }
 const test=t=>samples.every(([x,l])=>l.le(r.add(t.sub(x).abs().mul(40))))
 const knots=[A,H]
 for(const [v,l] of samples){
   const d=l.sub(r).div(40)
   if(n.lt(d))for(const t of [v.sub(d),v.add(d)])if(A.lt(t)&&t.lt(H))knots.push(t)
 }
 const parts=[]
 let prev=null
 for(const v of order(knots)){
   if(prev&&test(prev.add(v).div(2))) {
     assert(parts.at(-1)[1].eq(prev)&&test(v));parts.at(-1)[1]=v
   }else if(test(v))parts.push([v,v])
   prev=v
 }
 const possible=samples.every(row=>B.le(row[2]))
 const status=possible?(parts.length?'both':'accept'):(parts.length?'reject':'outside-promise')
 const cone=samples.filter(([,l])=>B.lt(l))
 const at=v=>cone.reduce((m,[x,l])=>max(m,l.sub(x.sub(v).abs().mul(40))),B)
 const breaks=[n,u]
 for(const [x,l] of cone){
   breaks.push(x,x.sub(l.sub(B).div(40)),x.add(l.sub(B).div(40)))
   for(const [y,b] of cone)if(x.lt(y)){
     const t=x.add(y).add(l.sub(b).div(40)).div(2)
     if(x.le(t)&&t.le(y))breaks.push(t)
   }
 }
 const entries=order(breaks).map(v=>[v,at(v)])
 const d2=w=>{
   const h=axis(w),v=w.mul(r).div(B)
   if(at(v).eq(B))return F(h,B,v)
   return entries.map(([x,b])=>F(h,b,x)).reduce(min)
 }
 return {parts,status,d2,at}
}
// sqrt(b) - sqrt(a) <= E. Never square a negative left side.
function overlap(a,b){
 const v=b.sub(a).sub(E.sq())
 return v.le(0)||v.sq().le(a.mul(4).mul(E.sq()))
}
function outside(P,k,w,t){
 if(k==='D')return overlap(F(axis(w),r,t),P.d2(w))
 const d=B.sub(r).sub(t.sub(w).abs().mul(40))
 return d.le(0)||radial(d,w).le(E.sq())
}
function omitted(P,plan,i,t){
 assert(covers(P,t))
 for(const [j,[k,W]] of plan.entries()){
   const w=scale(W)
   assert.equal(outside(P,k,w,t),i!==j,'not a private opposite decision')
 }
}
function check(rows,v){
 const P=derive(rows)
 assert.equal(v.status,P.status)
 if(v.status!=='both'){
   assert.equal(v.price,['reject','accept'].includes(P.status)?0:null)
   return P
 }
 const next=x=>{
   const idx=P.parts.findIndex(([,b])=>x.le(b))
   return idx<0?null:max(x,P.parts[idx][0])
 }
 let x=next(n)
 const bound=[x]
 assert(v.U.length===v.lower&&v.U[0]===null)
 for(let c=1;c<v.lower;c++){
   const [end,i,j]=v.U[c],y=scale(end)
   for(const [k,W,limit,cost] of [['D',i,C,70],['R',j,u,1]]){
     if(c<cost)continue
     const w=W==='cap'?limit:scale(W)
     const prev=bound[c-cost]
     assert(n.le(w)&&w.le(limit))
     assert(w.eq(limit)||prev.le(w)&&outside(P,k,w,prev))
     assert(w.le(y)&&outside(P,k,w,y))
   }
   assert(bound[c-1].le(y)&&next(y))
   bound.push(next(y))
 }
 let cost=0
 for(const [k,W,Y,G] of v.plan){
   assert(k==='D'||k==='R')
   cost+=k==='D'?70:1
   const w=scale(W), y=scale(Y),T=scale(G)
   assert(x&&x.lt(y)&&n.le(w)&&w.le(k==='D'?C:u))
   assert(e.lt(T)&&T.add(e).sq().le(k==='D'?P.d2(w):radial(B,w)))
   for(const t of [x,y]){
      const val=k==='D'?F(axis(w),r,t):radial(r.add(t.sub(w).abs().mul(40)),w)
      assert(val.lt(T.sub(e).sq()))
   }
   x=next(y)
 }
 assert(x===null&&cost===v.upper&&cost>=v.lower)
 assert.equal(v.price,cost===v.lower?cost:null)
 v.deleted?.forEach((x,i)=>{if(x!==null)omitted(P,v.plan,i,q(x))})
 return {...P,bound:bound.at(-1),end:v.plan.at(-1)[2]/1e8}
}
const src=load(process.argv[2]??here('Cases-16.json'))
const cert=load(process.argv[3]??here('Proof-16.json'))
assert(src.unit==='mm'&&src.prior==='R15-east-promised')
const old=load(here('Short-15.json')).plan
const results=new Map()
for(const [k,rows] of Object.entries(src.cases)){
 const m=check(rows,cert[k])
 results.set(k,m)
 console.log(k,m.status,cert[k].price??(m.bound?'UNRESOLVED':'-'),m.parts?.length??'-',
   m.bound?.show()??'-',m.end??'-')
}
if(!process.argv[2]){
 const same=results.get('same'),relief=results.get('relief')
 assert.deepEqual(same.parts,relief.parts)
 const w=scale(cert.relief.plan[0][1])
 assert(same.d2(w).lt(relief.d2(w)))
 assert.equal(cert.same.price-cert.relief.price,2)
 assert(outside(same,'D',w,A)&&!outside(relief,'D',w,A))
 for(const k of ['A','B','C','same','relief']){
    ['0.252','0.60','0.84425',k==='A'?'0.84675':'0.848'].map(number)
       .forEach((t,i)=>omitted(results.get(k),old,i,t))
 }
 console.log('Old plan irredundant on A B C same relief. Same residual set, different D gains:',
   Math.sqrt(same.d2(w).show()),Math.sqrt(relief.d2(w).show()))
 // Without the promise. Prove equality by the cone tip formula,
 // independent of bounding by the rectangular footprint.
 const thin=q('999/100'),t=q('1697/2000'),width=B.sub(thin).div(40)
 assert(p.lt(t.sub(width))&&t.add(width).lt(z)&&thin.lt(10))
 assert(thin.lt(B)&&r.lt(thin))
 for(const [k,W,,G] of old){
    const w=scale(W),h=axis(w)
    const sq=k==='D'?B.sq().sub(h.sq().div(g)):radial(B,w)
    if(k==='D'){
       assert(h.le(g.mul(B).div(s)))
       assert(sq.lt(F(h,thin,t)))
    }else assert(width.lt(w.sub(t).abs()))
    assert(scale(G).add(e).sq().le(sq))
    console.log('Legacy collision',k,Math.sqrt(sq.show()).toFixed(9))
 }
 assert(E.sq().lt(radial(B.sub(thin),t)))
 console.log('At hidden tip, ray gap',Math.sqrt(radial(B.sub(thin),t).show()).toFixed(9))
}
console.log('PASS second implementation, all price claims and deletion witnesses')
