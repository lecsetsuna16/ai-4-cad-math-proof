// Mirror union, not the product of two independent copies. No answer
// coordinates appear in this module. The input fixes the allowed sites.
import {zero,ten,num,one,seq,assert,setup,arc,error,norm,admits,row,height,w} from './Domain-18.mjs'
import {classify,zeroLocal} from './Judge-18.mjs'
import {passWitness,invisible,rim} from './Field-18.mjs'
import {policy} from './Select-18.mjs'
const reverse=x=>x.map(t=>t.neg())
const twosite=x=>x.map(i=>32-i)
export function mirror(spec,reports=[]){
 assert(spec.atMost===1&&spec.branches==='opposite')
 const sides=spec.sites.filter(z=>z[0]<16)
 assert(sides.length*2===spec.sites.length)
 for(const site of sides){
   const other=twosite(site)
   assert(spec.sites.some(o=>o.join()===other.join())&&w(site).eq(w(other)))
 }
 const get=(reflect,extra=[])=>setup({...spec,sites:sides,history:[...spec.history,...extra].map(
    ([u,v,y,k])=>[...([u,v].map(t=>reflect?num(t).neg():num(t))),y,k])})
 const p=get(false)
 // Both prior paths use the same global rows. This simplification must
 // be rechecked if a supplied initial measurement sees either support.
 for(const r of [...p.history,...get(true).history])assert(r.a.slice(2).every(v=>v.eq(0)))
 const joint=classify(p)
 if(joint.status!=='both')return {status:joint.status,joint}
 const upper=policy(p,'task','H')
 if(!upper.cert?.certified)return {status:'unresolved'}
 const cap=num('0.01999')
 let common=null
 for(const a of zeroLocal(p)){
   if(!passWitness(p,a))continue
   for(let j=0;j<sides.length;j++){
     const b=a.slice()
     b[2+j]=p.range
     const bad=rim(p,b).bad
     if(!bad||!admits(p,b))continue
     const proof=invisible(p,a,b,cap)
     if(proof.certified){
       common={a,b,site:sides[j],opposite:twosite(sides[j]),bad,proof,cap};break
     }
   }
   if(common)break
 }
 const tests=[upper.cert.uv,reverse(upper.cert.uv)].map(uv=>({uv,gauge:'H',gate:upper.cert.gate}))
 assert(reports.length<=2)
 const extra=reports.map((y,i)=>[...tests[i].uv,y,'H'])
 const views=[false,true].map(o=>classify(get(o,extra)))
 const yes=views.some(v=>!!v.safe),no=views.some(v=>!!v.bad)
 const only=views.map(v=>v.status)
 const status=yes&&no?'both':only.includes('unresolved')?'unresolved':
   yes?'pass':no?'fail':only.every(k=>k==='contradiction')?'contradiction':'outside-promise'
 return {status,common,views,tests,priorPrices:{weighted:[common?4:1,4],equal:[common?2:1,2]},
    next:status==='both'?tests[reports.length]:undefined}
}
