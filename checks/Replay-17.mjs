// The online selector consumes public data and readouts only. This
// separate harness uses the frozen full control net as an exact oracle.
import {strict as a} from 'node:assert'
import {local,read,q,num,one,zero,at,height,sq,visible,label} from './Shell-17.mjs'
import {design,next} from './Ask-17.mjs'
const doc=read(local('Public-17.json')),d=design(doc,doc.cases.wide,'weighted')
const net=read(local('Net-17.json')),truth=read(local('Truth-17.json'))
a(truth.publicCase==='wide'&&truth.mode==='weighted')
const ends=doc.surface.elements.map(q)
function weights(v){
 const i=[0,1,2,3].find(h=>v.le(ends[h+1]))
 const t=v.sub(ends[i]).div(ends[i+1].sub(ends[i]))
 const pow=(x,p)=>p?x.mul(pow(x,p-1)):one
 return [1,8,28,56,70,56,28,8,1].map((n,j)=>[i*8+j,pow(t,j).mul(n).mul(pow(one.sub(t),8-j))])
}
function oracle([u,v],[a,b]){
 let Z=zero,W=zero
 for(const [i,h] of weights(u))for(const [j,k] of weights(v)){
   const [,,nom,x,y,w]=net.net[i][j].map(q)
   Z=Z.add(nom.add(a.mul(x)).add(b.mul(y)).mul(h).mul(k))
   W=W.add(w.mul(h).mul(k))
 }
 return Z.div(W)
}
const paths=[]
for(const world of truth.profiles){
 const z=[num(world.a),num(world.b)],history=[],logs=[]
 for(const y of world.z){
   const result=next(d,history)
   a(result.decision==='measure')
   const test=result.next
   a(visible(d.P,test.uv))
   const value=oracle(test.uv,z)
   a(value.eq(height(test.uv,z)))
   a(value.sub(num(y)).abs().le(test.eta_mm))
   history.push(y)
   logs.push({uv:test.uv,observed_mm:y,gauge:test.gauge,remaining:result.remainingBudget,
     currentNormSquared:[result.current.lo,result.current.hi]})
 }
 const end=next(d,history)
 a.equal(end.decision,label(d.P,z))
 paths.push({logs,decision:end.decision,spent:end.spent,normSquared:[end.current.lo,end.current.hi]})
}
a.deepEqual(paths[0].logs.slice(0,2),paths[1].logs.slice(0,2))
a.notEqual(paths[0].decision,paths[1].decision)
a.notDeepEqual(paths[0].logs[2].uv,paths[2].logs[2].uv)
console.log(JSON.stringify(paths,null,2))
