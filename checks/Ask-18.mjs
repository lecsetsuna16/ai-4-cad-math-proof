// Clean-room public selector. Inputs never include the oracle or sealed traces.
import {pathToFileURL} from 'node:url'
import {q,num,valid,assert,setup,spec,read,local,row,id,error,charge,ten,value} from './Domain-18.mjs'
import {classify,blindPair} from './Judge-18.mjs'
import {derivative} from './Field-18.mjs'
import {exchange} from './Exchange-18.mjs'
import {mirror} from './Mirror-18.mjs'
import {policy} from './Select-18.mjs'
export const action=t=>({uv:t.uv.map(String),approxUV:t.uv.map(x=>x.show()),
  xy_mm:[t.uv[0].mul(40).show(),t.uv[1].mul(30).show()],gauge:t.gauge,
  error_mm:error(t.gauge),price:charge(t.gauge),threshold:t.gate,
  thresholdApprox:t.gate?.show()})
const prices=(a,b)=>({weighted:[a,b],equal:[1,b===null?null:b/2]})
export function solve(d,name,{gauge='H',budget=3,margin=true}={}){
 const data=spec(d,name)
 if(data.branches==='opposite'){
   assert(gauge==='H'&&margin)
   const v=mirror(data)
   return {data,name,twin:v,initial:v.joint??{status:v.status},plan:v.tests??[],prior:v.priorPrices}
 }
 const p=setup(data),state=classify(p,{promise:margin})
 if(state.status!=='both'||!margin)return {p,name,initial:state,plan:[],margin,sourcePrice:p.sourceSame?1:0}
 const lower=blindPair(p)
 if(gauge==='L'&&lower)return {p,name,initial:state,plan:[],lower,lowImpossible:true}
 const x=exchange(p,gauge,budget)
 const plan=x.plan??[],cost=plan.length?plan.length*charge(gauge):null
 const prior=gauge==='H'?prices(lower?2:1,cost):{low:[1,cost]}
 return {name,p,initial:state,lower,prior,plan,x,sourcePrice:p.sourceSame?1:0}
}
export function next(plan,reports=[]){
 const {data,name,initial,prior,sourcePrice}=plan
 const base={name,prior,sourcePrice,initialStatus:initial.status}
 if(plan.twin){
   const v=mirror(data,reports)
   return {...base,history:reports,spent:reports.length*2,branches:v.views?.map(x=>x.status),status:v.status,
     next:v.next?action(v.next):null}
 }
 let p=plan.p
 const history=[]
 let state=initial,spent=0
 for(const y of reports){
   const t=plan.plan[history.length]
   assert(t&&state.status==='both','no scheduled step in this state')
   const f={...row(p.modes,t.uv),e:error(t.gauge),instrument:t.gauge,y:num(y)}
   p={...p,history:[...p.history,f]}
   spent+=charge(t.gauge)
   state=classify(p)
   history.push({uv:t.uv,gauge:t.gauge,readZ:y,state:state.status})
 }
 const act=plan.plan[history.length]
 let status=state.status
 if(status==='both'&&plan.lowImpossible)status='L-inseparable'
 if(status==='both'&&!act&&plan.x)status=plan.x.status
 return {...base,history,spent,status,current:state,lower:plan.lower,
    next:status==='both'&&act?action(act):null}
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const [name='double',values='[]',option='H',file]=process.argv.slice(2)
 const d=read(file??local('Public-18.json'))
 assert(['L','H','plain','one'].includes(option))
 const plan=solve(d,name,{margin:option!=='plain',gauge:option==='L'?'L':'H',budget:option==='one'?1:3})
 console.log(JSON.stringify(next(plan,JSON.parse(values)),null,2))
}
