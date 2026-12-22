// Public mathematical model. All lengths in mm. Only the east shape of R15.
// Uses exact rational arithmetic, including all topology of the feasible set.
import {q,min,max} from './SectionMath.mjs'
import {strict as assert} from 'node:assert'
import {readFileSync} from 'node:fs'
export {q,min,max}
export const read=path=>JSON.parse(readFileSync(path,'utf8').replace(/^\uFEFF/,''))
export const here=s=>new URL(s,import.meta.url)
export function rat(a){
 const m=String(a).match(/^(-?\d+)\.(\d+)$/)
 return m?q(m[1]+m[2]).div(10n**BigInt(m[2].length)):q(a)
}
export const B=rat('10.04'), r=rat('9.96'), s=rat('1.25'), g=s.sq().sub(1)
export const L=q(40), p=rat('0.25'), z=rat('0.85'), e=rat('0.01'), E=e.mul(2)
export const low=rat('9.94'),high=rat('10.14'),zero=q(0),one=q(1),cap=B.div(r)
export const A=p.add(B.sub(r).div(L)),H=z.sub(B.sub(r).div(L))
export const cuts=(arr,a,b)=>{
 const out=[]
 for(const [x,y] of arr){
   if(y.le(a)||b.le(x))out.push([x,y])
   else{
     if(x.le(a))out.push([x,a])
     if(b.le(y))out.push([b,y])
   }
 }
 return out
}
export const jump=(F,x)=>{
 for(const [a,b] of F)if(x.le(b))return max(x,a)
 return null
}
export const live=(F,x)=>!!jump(F,x)?.eq(x)
// No margin. A point strictly below 10 must avoid *closed* exclusions.
// The upper envelope is >=10 everywhere iff every upper reading is >=10.
function unpromised(nodes){
 const tau=q(10)
 if(nodes.some(([,l,u])=>u.lt(tau)))return {status:'reject',price:0}
 const holes=nodes.filter(([,l])=>tau.le(l)).map(([v,l])=>{
   const b=l.sub(tau).div(L)
   return [v.sub(b),v.add(b)]
 }).sort(([a],[b])=>a.lt(b)?-1:b.lt(a)?1:0)
 let x=p.add(B.sub(tau).div(L))
 const end=z.sub(B.sub(tau).div(L))
 for(const [a,b] of [...holes,[end,end]]){
   if(end.le(x))break
   if(x.lt(a))return {status:'indistinguishable',price:'infinity',belowAt:x.add(min(a,end)).div(2)}
   x=max(x,b)
 }
 return {status:'accept',price:0}
}
export const radius=(P,v)=>P.ridges.reduce((b,[w,l])=>max(b,l.sub(L.mul(w.sub(v).abs()))),B)
export function history(rows){
 assert(Array.isArray(rows))
 const nodes=[],excluded=[],why=(reason,...indices)=>({status:'inconsistent',reason,indices})
 for(const [i,row] of rows.entries()){
   assert(Array.isArray(row)&&row.length===3)
   let [v,l,u]=row.map(rat)
   if(one.lt(v.abs())||u.lt(l))return why('direction-or-band',i)
   if(v.le(p)||z.le(v)){
     if(B.lt(l)||u.lt(B))return why('pinned',i)
     excluded.push(null);continue
   }
   const d=L.mul(min(v.sub(p),z.sub(v)))
   l=max(low,l);u=min(high,u)
   if(u.lt(l)||B.add(d).lt(l)||u.lt(B.sub(d)))return why('range-or-rim',i)
   for(const [w,a,b,j] of nodes){
     const gap=L.mul(w.sub(v).abs())
     if(u.add(gap).lt(a)||b.add(gap).lt(l))return why('incompatible-samples',j,i)
   }
   nodes.push([v,l,u,i])
   const f=l.sub(r).div(L)
   excluded.push(zero.lt(f)?[v.sub(f),v.add(f)]:null)
 }
 let F=[[A,H]],M=[[zero,one]]
 for(const c of excluded)if(c)F=cuts(F,...c)
 const pass=nodes.every(x=>B.le(x[2]))
 const status=pass?(F.length?'both':'accept'):(F.length?'reject':'outside-promise')
 const active=nodes.filter(x=>B.lt(x[1])).sort(([x],[y])=>x.lt(y)?-1:y.lt(x)?1:0)
 const ridges=[]
 for(const [v,l] of active){
   const dx=l.sub(B).div(L)
   M=cuts(M,v.sub(dx),v.add(dx))
   // Remove cones dominated everywhere. For live ordered cones the
   // left and right intercepts are monotone in opposite directions.
   while(ridges.length){
     const [w,a]=ridges.at(-1)
     if(l.lt(a.add(L.mul(v.sub(w)))))break
     ridges.pop()
   }
   if(ridges.length){
     const [w,a]=ridges.at(-1)
     if(l.le(a.sub(L.mul(v.sub(w)))))continue
   }
   ridges.push([v,l])
 }
 const valleys=[]
 for(let i=1;i<ridges.length;i++){
   const [x,a]=ridges[i-1],[y,b]=ridges[i]
   const h=a.add(b).sub(L.mul(y.sub(x))).div(2)
   if(B.lt(h))valleys.push([x.add(y).add(a.sub(b).div(L)).div(2),h])
 }
 return {status,excluded,F,pass,straight:pass&&!ridges.length,M,ridges,valleys,noMargin:unpromised(nodes)}
}
export const h=w=>g.mul(r).mul(w).div(s)
export const beta=w=>one.add(g.mul(w.sq()))
export const atTip=(b,v,x)=>beta(v).mul(b.sq()).sub(s.mul(2).mul(x).mul(b).mul(v)).add(x.sq())
// Reference at a nonnegative major-axis point. The input w fixes h.
export function reference2(P,w){
 const q0=r.mul(w)
 let pull=null
 for(const [a,b] of P.M){
   const d=max(0,max(a.mul(B).sub(q0),q0.sub(b.mul(B))))
   pull=pull===null?d:min(d,pull)
   if(pull.eq(0))break
 }
 let extra=g.mul(pull.sq())
 if(!extra.eq(0))for(const [v,b] of P.valleys){
   extra=min(extra,b.sq().sub(B.sq()).add(g.mul(b.mul(v).sub(q0).sq())))
 }
 return B.sq().sub(h(w).sq().div(g)).add(extra)
}
// Test width <= gap, including equality. On F the R window uses B even
// if the passing reference is taller. In such directions no t can hit it.
export function narrow(P,k,w,gap){
 if(gap.lt(0))return false
 if(k==='R'){
   const a=B.sub(r).sub(L.mul(gap))
   return a.le(0)||a.sq().mul(beta(w)).le(E.sq())
 }
 assert(k==='D')
 const d2=reference2(P,w)
 const v=d2.add(E.sq()).sub(r.sq().sub(h(w).sq().div(g))).sub(g.mul(r.sq()).mul(gap.sq()))
 return v.le(0)||v.sq().le(E.sq().mul(d2).mul(4))
}
export const cost=k=>k==='D'?70:1
export const sum=plan=>plan.reduce((n,[k])=>n+cost(k),0)
export const grid=100000000
export function pix(i){assert(Number.isSafeInteger(i));return q(i).div(grid)}
