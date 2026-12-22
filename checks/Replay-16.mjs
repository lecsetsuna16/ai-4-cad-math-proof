// Verification backend. Only a string of comparison bits reaches desk().
import {strict as a} from 'node:assert'
import {read,here,B,r,history,radius,h,s,g,e,L,rat,min,live,atTip,beta,reference2} from './History-16.mjs'
import {desk} from './Ask-16.mjs'
const id='A',rows=read(here('Cases-16.json')).cases[id]
const policy=desk(rows),P=history(rows)
// The policies are now fixed. Open the grading fixture only here.
const hidden=read(here('Oracle-16.json'))
a.equal(hidden.publicId,id)
const traces=[]
for(const x of hidden.worlds){
 const t=x.t?rat(x.t):null
 if(t)a(live(P.F,t))
 function profile(v){
   const b=radius(P,v)
   return t?min(b,r.add(L.mul(t.sub(v).abs()))):b
 }
 for(const [v,l,u] of rows.map(a=>a.map(rat)))a(l.le(profile(v))&&profile(v).le(u))
 const trace=[]
 let bits=''
 for(const data of x.outcomes_mm){
    const ask=policy(bits),y=rat(data)
    a.equal(ask.decision,'query')
    let d2
    if(ask.kind==='D'){
       const z=ask.point_mm[0],w=s.mul(z).div(g.mul(r))
       a(h(w).eq(z))
       d2=reference2(P,w)
       if(t)d2=min(d2,atTip(r,t,z))
    }else d2=beta(ask.w).mul(profile(ask.w).sq())
    a(y.sub(e).sq().le(d2)&&d2.le(y.add(e).sq()))
    const bit=y.lt(ask.gate_mm)?'0':'1'
    trace.push({ask,read_mm:data,bit})
    bits+=bit
 }
 const result=policy(bits)
 a.equal(result.decision,t?'reject':'accept')
 traces.push({id,trace,result})
}
a.deepEqual(traces[0].trace.slice(0,2),traces[1].trace.slice(0,2))
console.log(JSON.stringify(traces,null,2))
