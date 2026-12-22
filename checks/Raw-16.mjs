// Optional replanning after raw pre-edit readings. Domain: the least
// passing reference remains feasible. Input rows [kind,w,observed_mm]
// use the common w convention (for D, the coordinate is h=4.482*w).
import {pathToFileURL} from 'node:url'
import assert from 'node:assert/strict'
import {here,read,history,rat,one,zero,beta,h,atTip,r,e,L,cuts,radius,reference2,cap} from './History-16.mjs'
import {solveState} from './Plan-16.mjs'
import {validate} from './Cert-16.mjs'
export function condition(rows,prior){
 const P=history(rows)
 if(P.status!=='both')return prior.length?
   {decision:'unresolved',reason:'conditional routine requires an initially ambiguous record'}:
   {decision:P.status}
 let inner=P.F,outer=P.F
 for(const [k,u,t] of prior){
   const w=rat(u),y=rat(t)
   assert((k==='D'||k==='R')&&zero.le(w)&&w.le(k==='D'?cap:one))
   const d2=k==='D'?reference2(P,w):beta(w).mul(radius(P,w).sq())
   if(y.lt(e)||d2.lt(y.sub(e).sq())||y.add(e).sq().lt(d2))
     return {decision:'unresolved',reason:'passing reference not certified by raw history'}
   const hit=a=>(k==='D'?atTip(r,w.add(a),h(w)):beta(w).mul(r.add(L.mul(a)).sq())).lt(y.sub(e).sq())
   if(!hit(zero))continue
   let l=zero,b=rat(2)
   assert(!hit(b))
   for(let j=0;j<48;j++){
     const v=l.add(b).div(2)
     if(hit(v))l=v
     else b=v
   }
   inner=cuts(inner,w.sub(b),w.add(b))
   outer=cuts(outer,w.sub(l),w.add(l))
 }
 if(!outer.length)return {decision:'accept',price:0}
 const lo=inner.length?solveState({...P,F:inner}):null
 const up=solveState({...P,F:outer})
 if(lo)validate({...P,F:inner},lo)
 validate({...P,F:outer},up)
 const lower=lo?.lower??0
 assert(lower<=up.upper)
 const [k,index,,gate]=up.plan[0]
 const w=rat(index).div(100000000)
 return {decision:lower===up.upper?'query':'unresolved',lower,upper:up.upper,inner,outer,
   next:{kind:k,w,coordinate_mm:k==='D'?h(w):undefined,gate_mm:rat(gate).div(100000000)},
   upperPlan:up.plan,lowerTable:lo?.U??[]}
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const [id='A',json='[["D","0.39927192","9.75"],["D","0.69529911","9.131"]]',file]=process.argv.slice(2)
 const cfg=read(file??here('Cases-16.json'))
 assert(cfg.unit==='mm'&&cfg.prior==='R15-east-promised')
 console.log(JSON.stringify(condition(cfg.cases[id],JSON.parse(json)),null,2))
}
