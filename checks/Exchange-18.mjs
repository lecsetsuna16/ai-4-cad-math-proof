// Witness exchange over a common finite catalog. The closure test is
// continuous. Coverage alone is NOT a certificate for the curved task.
import {pass,ten,fail,error,norm,id,value,assert,zero,one,q,num} from './Domain-18.mjs'
import {integers,points,impose} from './Poly-18.mjs'
import {upper} from './Field-18.mjs'
import {menu,prepare} from './Select-18.mjs'
import {classify} from './Judge-18.mjs'

function bestValue(f,HV){
 const L=integers(f.a),den=L.pop()
 const J=L.map((x,i)=>[x,i]).filter(([x])=>x!==0n)
 let m=null,d=1n
 for(const h of HV){
   const t=J.reduce((y,[x,i])=>y+h[i]*x,0n),e=h.at(-1)
   if(m===null||t*d>m*e){m=t;d=e}
 }
 const x=f.c.add(q(m).div(d*den))
 return pass.lt(x)?pass:x
}
function makeConstraints(ctx,gauge){
 const e=error(gauge),H=ctx.PV.map(integers)
 return menu(ctx.p).map((f,i)=>{
   const cap=bestValue(f,H)
   return {f,i,cap,limit:cap.add(e.mul(2)),gate:cap.add(e).add(ten),mask:0n,margins:[]}
 })
}
function addFail(rows,cert,j){
 const bit=1n<<BigInt(j)
 for(const r of rows){
   const slack=value(r.f,cert.z).sub(r.limit)
   if(zero.lt(slack))r.mask|=bit
   r.margins.push(slack.show())
 }
}
// Complete search through pairs, and triples when requested. Masks
// are exact. Only the order of proposing tied covers uses floats.
function propose(rows,all,limit){
 let best=null,score=-Infinity
 const consider=A=>{
   let d=Infinity
   for(let i=0;i<A[0].margins.length;i++){
     d=Math.min(d,Math.max(...A.map(r=>r.margins[i])))
   }
   if(d>score){best=A;score=d}
 }
 const set=rows.filter(t=>t.mask!==0n)
 for(const a of set)if(a.mask===all)consider([a])
 if(best||limit===1)return best
 for(let i=0;i<set.length;i++)for(let j=0;j<i;j++)
   if((set[i].mask|set[j].mask)===all)consider([set[j],set[i]])
 if(best||limit===2)return best
 for(let i=0;i<set.length;i++)for(let j=0;j<i;j++){
    const s=set[i].mask|set[j].mask
    for(let k=0;k<j;k++)if((s|set[k].mask)===all)consider([set[k],set[j],set[i]])
 }
 return best
}
export function exchange(p,gauge='H',limit=3,steps=24){
 const state=classify(p)
 if(state.status!=='both')return {state,status:state.status,plan:[]}
 const ctx=prepare(p),rows=makeConstraints(ctx,gauge)
 let test=upper(p,ctx.V)
 const witnesses=[],log=[]
 for(let j=0;j<steps;j++){
   if(!test.z||!test.t)return {state,status:'unresolved',witnesses,log}
   witnesses.push({t:test.t,z:test.z})
   addFail(rows,test,j)
   const prop=propose(rows,(1n<<BigInt(j+1))-1n,limit)
   if(!prop)return {state,status:'gate-catalog-exhausted',witnesses,log,limit}
   let R=ctx.poly
   for(const t of prop)R=R.map(poly=>impose(poly,t.f,t.limit))
   const V=points(R)
   test=upper(p,V)
   log.push({catalog:prop.map(r=>r.i),vertices:V.length,status:test.result,visits:test.tests})
   if(test.result==='bounded'){
     const plan=prop.map(t=>({index:t.i,uv:t.f.uv,cap:t.cap,gate:t.gate,gauge}))
     return {state,status:'certified',plan,witnesses,log,menuSize:rows.length,
       gateRuleMin:prop.length}
   }
 }
 return {state,status:'iteration-limit',witnesses,log}
}
