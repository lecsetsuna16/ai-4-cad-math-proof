// Fresh public records with a nominal reading at one UV. Grid points are
// separate instances. This does not inform the planner of the true part.
import {strict as a} from 'node:assert'
import {performance} from 'node:perf_hooks'
import {q,num,read,local,conf,at,visible} from './Shell-17.mjs'
import {design} from './Ask-17.mjs'
const d=read(local('Public-17.json')),p=conf(d,d.cases.wide)
const results=[]
for(const eta of ['0.010','0.016','0.043','0.050','0.080','0.120'])for(const mode of ['equal','weighted']){
 const base=design(d,d.cases.wide,mode).upper
 const cases=[]
 let skipped=0
 const start=performance.now()
 for(let i=-8;i<=8;i++)for(let j=-8;j<=8;j++){
   const x=[q(i).div(10),q(j).div(10)]
   if(!visible(p,x)){skipped++;continue}
   const f=at(x)
   const plan=design(d,{trim:'wide',obs:[[...x,f.nom,eta]]},mode)
   a(plan.start.status==='both')
   cases.push({x,lo:plan.lower,hi:plan.upper,rule:plan.rule,probes:plan.seq.map(f=>f.x),interfaces:plan.ids})
 }
 const ms=performance.now()-start
 const improved=cases.filter(x=>x.hi<base).length,unchanged=cases.filter(x=>x.lo===base).length
 const pending=cases.length-improved-unchanged
 const count={}
 for(const x of cases){
   const k=[x.lo,x.hi,x.rule].join('/')
   count[k]=(count[k]??0)+1
 }
 const summary={eta,mode,base,legal:cases.length,skipped,improved,unchanged,pending,count}
 console.error(JSON.stringify(summary),'elapsed_ms',ms.toFixed(1))
 results.push({summary,cases})
}
console.log(JSON.stringify(results))
