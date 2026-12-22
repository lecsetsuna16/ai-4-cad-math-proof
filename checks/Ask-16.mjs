// Query-time interface. Inputs are public records and comparator bits.
// Does not load the hidden fixtures or the offline transcript.
import {pathToFileURL} from 'node:url'
import {strict as a} from 'node:assert'
import {here,read,h,s,pix,one,cost,history} from './History-16.mjs'
import {solve} from './Plan-16.mjs'
import {validate} from './Cert-16.mjs'
export function desk(rows,proof){
 const P=history(rows),v=proof??solve(rows)
 validate(P,v)
 return (bits='')=>{
   a(/^[01]*$/.test(bits)&&!bits.slice(0,-1).includes('0'),'invalid or already stopped')
   if(P.status!=='both'){
     a(!bits)
     return {decision:P.status,cost:v.price,...(P.reason?{reason:P.reason,indices:P.indices}:{})}
   }
   const len=bits.length,plan=v.plan
   a(len<=plan.length)
   const spent=plan.slice(0,len).reduce((c,[k])=>c+cost(k),0)
   const base={history:bits,initialMin:v.price,bounds:[v.lower,v.upper],spent}
   if(bits.endsWith('0'))return {...base,decision:'reject',remaining:0}
   if(len===plan.length)return {...base,decision:'accept',remaining:0}
   const [k,i,,j]=plan[len], w=pix(i),gate=pix(j)
   const loc=k==='D'?{point_mm:[h(w),0,0],xApprox:h(w).show()}:
    {w,cosineApprox:w.show(),origin_mm:[0,0,0],direction:[s.mul(w),'sqrt('+one.sub(w.sq())+')',0]}
   return {...base,decision:'query',remaining:v.upper-spent,
      step:len+1,kind:k,cost:cost(k),...loc,gate_mm:gate,gateApprox:gate.show(),
      rule:'Return 1 iff the pre-edit observed Euclidean length in mm is >= gate_mm. 0 stops.'}
 }
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const [id='A',arg='',input]=process.argv.slice(2)
 const cfg=read(input??here('Cases-16.json'))
 a(cfg.prior==='R15-east-promised'&&cfg.unit==='mm')
 a(Object.hasOwn(cfg.cases,id),'unknown public record')
 const rows=cfg.cases[id],P=history(rows)
 const out=arg==='--history'?P:arg==='--no-margin'?(P.noMargin??P):desk(rows)(arg)
 console.log(JSON.stringify(out,null,2))
}
