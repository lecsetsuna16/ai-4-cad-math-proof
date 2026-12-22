// Re-create public plans. No reference or hidden cases.
import {spec,read,local,num,q,arc,row,pass,fail,assert,setup,zero,one} from './Domain-18.mjs'
import {classify,proveQuestion} from './Judge-18.mjs'
import {derivative} from './Field-18.mjs'
import {menu,prepare,policy} from './Select-18.mjs'
import {solve,next} from './Ask-18.mjs'
import {performance} from 'node:perf_hooks'
const d=read(local('Public-18.json')),results={}
for(const id of ['single','double','weak','group','sparse4','k25','twin','freeLink','provedLink','capCollision','contradiction','unpromised','boundary']){
 const t=performance.now()
 const v=solve(d,id)
 let inv
 if(v.p)inv={pass:derivative(v.p,pass),fail:derivative(v.p,fail)}
 const side={}
 if(id==='weak'){
   side.noPromise=classify(v.p,{promise:false})
   assert.equal(side.noPromise.status,'both')
 }
 if(id==='single'||id==='double'){
   side.proposal=policy(v.p,'task','H')
   assert.deepEqual(v.prior.weighted,[2,2])
 }
 if(id==='double'){
   const b=prepare(v.p)
   side.repeat=proveQuestion(v.p,b.poly,b.PV,v.p.history[4],'H')
   assert(side.repeat.certified)
 }
 if(id==='twin')assert.deepEqual(v.prior.weighted,[4,4])
 results[id]={state:v.initial,prior:v.prior,priceOfSourceFlag:v.sourcePrice,derivative:inv,
   alternatives:v.lower,twin:v.twin,exchange:v.x,...side}
 console.error(id,v.initial.status,JSON.stringify(v.prior??null),v.plan.length,'questions, ms',Math.round(performance.now()-t))
}
console.log(JSON.stringify(results))
