// Public proposals only. No import of grading data.
import {read,local,spec,setup,id,assert,valid} from './Domain-18.mjs'
import {menu,policy} from './Select-18.mjs'
import {exchange} from './Exchange-18.mjs'
import {performance} from 'node:perf_hooks'
const d=read(local('Public-18.json')),out={}
for(const key of Object.keys(d.cases).filter(k=>/^test[0-9]+$/.test(k)||['single','double'].includes(k))){
 const p=setup(spec(d,key)),M=menu(p),trials={}
 for(const method of ['qr','scaled','sensitivity','exchange']){
   const t0=performance.now()
   let v
   if(method==='exchange'){
     const e=exchange(p,'H',1)
     if(e.plan?.length){
       const t=e.plan[0]
       v={result:e.state,cert:{uv:t.uv,gate:t.gate,certified:true},criterion:'certified-cover'}
     }else if(e.state.status==='both'){
       v=policy(p,'task','H')
       v.criterion='one-step-proposal'
     }else v={result:e.state}
   }else v=policy(p,method,'H')
   const c=v.cert
   let index=c?M.findIndex(f=>id(f.uv)===id(c.uv)):-1
   assert(!c||index>=0&&valid(c.uv))
   trials[method]={state:v.result.status,index,uv:c?.uv,gate:c?.gate,
       certified:c?.certified,criterion:v.criterion??method,rank:v.rank,score:v.score,
       eigen:v.eigen}
   console.error(key,method,Math.round((performance.now()-t0)*1000)/1000)
 }
 out[key]={size:M.length,trials}
}
console.log(JSON.stringify(out,null,2))
