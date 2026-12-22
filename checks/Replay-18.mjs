// Reproduce a terminal path, retaining a narrower record after every
// query. The oracle computes readings from the full homogeneous net.
import {read,local,num,q,spec,assert,setup,pass,fail,arc,error,height,row} from './Domain-18.mjs'
import {H,checkWorld} from './Cox-18.mjs'
import {solve,next} from './Ask-18.mjs'
import {classify} from './Judge-18.mjs'
import {policy} from './Select-18.mjs'
const doc=read(local('Public-18.json')),plans={}
for(const name of ['single','double','twin','weak'])plans[name]=solve(doc,name)
const q1=policy(setup(spec(doc,'test2')),'task','H')
const first=q1.cert.uv
const reference=read(local('Sealed-18.json')).examples
const output={}
const report=y=>q((y.n*2000000n+y.d)/(2n*y.d)).div(1000000)
for(const [name,p] of Object.entries(plans)){
 const S=spec(doc,name)
 output[name]=reference[name].slice(0,2).map((world,j)=>{
   const z=world.map(num)
   checkWorld(S,z)
   const steps=[],answers=[]
   let n=next(p)
   while(n.next){
     const t=n.next,uv=t.uv.map(q)
     const ideal=H(S,uv,z),y=report(ideal)
     assert(y.sub(ideal).abs().le(error(t.gauge)))
     answers.push(y)
     const old=n.status
     n=next(p,answers)
     steps.push({prior:old,action:t,ideal,observed:y,after:n.status})
   }
   const truth=name==='weak'||j===0?'pass':'fail'
   assert.equal(n.status,truth)
   return {truth,steps,spent:n.spent}
 })
}
// A synthetic held-out record that remains ambiguous after the first H.
// Re-solve from the actual record without passing the oracle to solve().
const S=spec(doc,'test2'),z=[num('0.09'),num('0.12'),q(0),q(0)]
const y=report(H(S,first,z))
const extra=[...first.map(String),String(y),'H']
const extended={...doc,cases:{continuation:{...doc.cases.test2,extra:[extra]}}}
const plan=solve(extended,'continuation')
const nextOne=next(plan)
assert(nextOne.status==='both'&&nextOne.next)
const x=nextOne.next.uv.map(q)
const candidates=[nextOne.current.safe,nextOne.current.bad.z]
const replay=candidates.map(z=>{
 checkWorld({...S,history:[...S.history,extra]},z)
 const u=report(H(S,x,z))
 return {z,response:u,verdict:next(plan,[u]).status}
})
assert.deepEqual(replay.map(x=>x.verdict),['pass','fail'])
output.replan={first,firstReport:y,oldStatus:nextOne.status,fresh:nextOne.next,replay}
console.log(JSON.stringify(output,null,2))
