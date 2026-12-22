// Offline evaluator; never called by the public selector.
import {q,zero,num,assert,read,local,spec,setup,id,row,value,height,admits,error,pass,fail,norm,arc} from './Domain-18.mjs'
import {classify} from './Judge-18.mjs'
import {derivative,rim,passWitness} from './Field-18.mjs'
import {performance} from 'node:perf_hooks'
const picks=read(local('Choices-18.json')),d=read(local('Public-18.json'))
const sealed=read(local('Sealed-18.json')),rows=[],cache=new Map()
const t0=performance.now()
function classifyWorld(p,z){
 if(!admits(p,z))return 'illegal-history'
 if(passWitness(p,z))return 'pass'
 const f=rim(p,z)
 if(f.bad||num('0.171').sq().le(norm(z)))return 'fail'
 const over=norm(z).lt('9/400')?false:q('9/400').lt(norm(z))
 if(f.ok&&derivative(p,fail).certified&&(over||rim(p,z,pass,false).bad))return 'gap'
 return 'truth-unproved'
}
function round(x,way){
 const scale=1000000n,u=x.n*scale,v=x.d
 assert(u>0n)
 return q(way===1?(u+v-1n)/v:way===-1?u/v:(2n*u+v)/(2n*v)).div(scale)
}
function reply(p,z,truth,method,test,which,caseID){
 if(test.index===-1){
    assert.equal(test.state,truth)
    return {reads:0,answer:test.state}
 }
 const f=row(p.modes,test.uv.map(q)),y=height(f,z),e=error('H')
 const r=which===0?round(y,0):truth==='pass'?round(y.add(e),-1):round(y.sub(e),1)
 assert(r.sub(y).abs().le(e))
 const key=[caseID,test.index,r].join('/')
 if(cache.has(key))return cache.get(key)
 let answer
 // Same verification back-end. Certified gates already prove every
 // legal outcome; otherwise recompute the entire conditional set.
 if(test.certified)answer=q(test.gate).lt(r)?'fail':'pass'
 else answer=classify({...p,history:[...p.history,{...f,y:r,e,instrument:'H'}]}).status
 assert(['both','unresolved','pass','fail'].includes(answer))
 let out={reads:1,report:r,answer}
 cache.set(key,out)
 return out
}
const eligible={},counts={}
for(const [caseID,{trials}] of Object.entries(picks)){
 if(!caseID.startsWith('test'))continue
 const p=setup(spec(d,caseID));counts[caseID]={}
 for(const gl of sealed.globalRows)for(const x of sealed.grid)for(const y of sealed.grid){
   const z=[...gl,x,y].map(num),truth=classifyWorld(p,z)
   counts[caseID][truth]=(counts[caseID][truth]??0)+1
   if(!['pass','fail'].includes(truth))continue
   for(const which of [0,1])for(const [method,test] of Object.entries(trials)){
     const item=reply(p,z,truth,method,test,which,caseID)
     const Rec=eligible[method]??={paths:0,pre:0,reads:0,price:0,passed:0,failed:0,missed:0,falseReject:0,
       both:0,unresolved:0,reviewFails:0,cases:{}}
     Rec.paths++;Rec.reads+=item.reads;Rec.price+=item.reads*2
     if(!item.reads)Rec.pre++
     const res=Rec.cases[caseID]??={n:0,review:0}
     res.n++
     const ans=item.answer
     if(ans==='pass'){Rec.passed++;if(truth!=='pass')Rec.missed++}
     else if(ans==='fail'){Rec.failed++;if(truth!=='fail')Rec.falseReject++}
     else{Rec[ans]++;res.review++;if(truth==='fail')Rec.reviewFails++}
     rows.push({caseID,z,truth,which,method,...item})
   }
 }
}
for(const r of Object.values(eligible))assert(r.missed===0&&r.falseReject===0)
console.error('grading elapsed ms',performance.now()-t0,'unique posterior reports',cache.size)
console.log(JSON.stringify({counts,eligible,rows}))
