// Exact checking kernel independent of how probes and bounds were proposed.
import {strict as a} from 'node:assert'
import {q,rat,B,r,L,e,zero,one,cap,beta,h,atTip,reference2,jump,live,narrow,sum,pix} from './History-16.mjs'
export function lower(P,U){
 // A frontier value always denotes a target that still has to be hit.
 a(P.status==='both'&&U.length>0&&U[0]===null)
 const X=[P.F[0][0]]
 for(let c=1;c<U.length;c++){
   const [Y,d,u]=U[c],y=pix(Y)
   function step(k,index,x,limit){
     const w=index==='cap'?limit:pix(index)
     a(zero.le(w)&&w.le(limit))
     a(w.eq(limit)||narrow(P,k,w,w.sub(x)),'outer left')
     a(narrow(P,k,w,y.sub(w)),'outer right')
   }
   step('R',u,X[c-1],one)
   if(c>=70)step('D',d,X[c-70],cap)
   a(X[c-1].le(y),'cost monotonicity')
   const next=jump(P.F,y)
   a(next!==null,'insufficient lower certificate')
   X.push(next)
 }
 return X
}
export function upper(P,plan){
 let x=P.F[0][0]
 for(const [k,index,end,gate] of plan){
   const w=pix(index),y=pix(end),T=pix(gate)
   a(x&&x.lt(y)&&(k==='D'||k==='R'))
   a(zero.le(w)&&w.le(k==='D'?cap:one))
   const d2=k==='D'?reference2(P,w):beta(w).mul(B.sq())
   a(e.lt(T)&&T.add(e).sq().le(d2),'passing band')
   for(const t of [x,y]){
     const bad=k==='D'?atTip(r,t,h(w)):beta(w).mul(r.add(L.mul(t.sub(w).abs())).sq())
     a(bad.lt(T.sub(e).sq()),'strict failure band')
   }
   x=jump(P.F,y)
 }
 a(x===null,'uncovered closed component')
 return sum(plan)
}
export function missing(P,plan,t){
 return live(P.F,t)&&plan.every(([k,w])=>narrow(P,k,pix(w),pix(w).sub(t).abs()))
}
export function validate(P,c){
 a.equal(P.status,c.status)
 if(c.status!=='both'){
   a.equal(c.price,['accept','reject'].includes(P.status)?0:null)
   return
 }
 const high=upper(P,c.plan), X=lower(P,c.U)
 a.equal(c.upper,high);a.equal(c.lower,X.length);a(X.length<=high)
 a.equal(c.price,high===X.length?high:null)
 if(c.deleted){
   a.equal(c.deleted.length,c.plan.length)
   c.deleted.forEach((t,i)=>{
     if(t!==null)a(missing(P,c.plan.filter((_,j)=>i!==j),rat(t)),'invalid omission witness')
   })
 }
 return X
}
