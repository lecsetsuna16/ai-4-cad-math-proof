// Offline evaluator, separate from Plan and Judge. Never read by the selector.
import {writeFileSync} from 'node:fs'
import {q,num,seq,assert,read,local,N,id,norm,input,init,condition,inside,row,limit,pass,fail,ten,putReport,height,value,max} from './Domain-19.mjs'
import {evaluate,readZ} from './Cox-18.mjs'
import {check,lipschitz} from './Judge-19.mjs'
import {design} from './Plan-19.mjs'
import {bb} from './Bound-19.mjs'
const clock=()=>performance.now()
const t0=clock(),pub=read(local('Public-19.json')),priv=read(local('Sealed-19.json')),old=read(local(priv.old))
const rows=[],excluded=[],plans={},times={}
function truth(p,z){
 const a=bb(p,z,limit),b=bb(p,z,pass),c=bb(p,z,fail,true)
 if(!(a.ok||a.bad)||!(b.ok||b.bad)||!(c.ok||c.bad))throw Error('unresolved truth: '+p.name+' '+id(z)+' '+JSON.stringify([a,b,c]))
 return {label:a.ok?'pass':'fail',promise:b.ok?'pass':c.bad?'fail':'gap'}
}
function* worlds(n,p){
 if(n.startsWith('test')){
  for(const g of old.globalRows)for(const a of old.grid)for(const b of old.grid)yield [...g,a,b].map(num)
 }else for(const a of priv.newGrid)for(const b of p.n===3?['0']:priv.newGrid){
  const z=[...p.anchor.slice(0,2),...[a,b].slice(0,p.n-2).map(num)]
  if(z.slice(2).filter(x=>!x.eq(0)).length<=p.sparse)yield z
 }
}
function payload(p,z){
 const net=N.net.map((r,i)=>r.map(([X,Y,Z,a,b,D],j)=>{
  const k=p.modes.findIndex(([u,v])=>u===i&&v===j)
  const h=q(Z).add(z[0].mul(a)).add(z[1].mul(b)).add(k<0?0:z[k+2].mul(D))
  return [X,Y,String(h),D]
 }))
 return bytes(['net',net])
}
const bytes=x=>Buffer.byteLength(JSON.stringify(x))
const status=r=>r==='pass'||r==='fail'
const stepID=(i,y)=>[i,y].join('/')
for(const n of Object.keys(pub.cases)){
 if(n==='contradiction'||process.argv.length>2&&!process.argv.slice(2).includes(n))continue
 const p=input(pub,n),C0=init(p),t=clock(),plan=design(p)
 const pts=plan.map(f=>f.uv)
 plans[n]=pts
 const pre=clock()-t
 const stage=n.startsWith('test')?'old':priv.hold.includes(n)?'held':priv.transfer.includes(n)?'transfer':'dev'
 for(const f of [...p.history,...plan]){
  const c=evaluate(p.modes,f.uv)
  assert(c.Z.eq(f.c.add(ten))&&id(c.row)===id(f.a))
 }
 const initial=[check(C0,false),check(C0,true)]
 // Reuse only identical public prefixes. Each path is graded against one fixed z.
 const memo=new Map()
 let calc=0,grader=0,checks=0
 for(const z of worlds(n,p)){
  if(!inside(C0,z)){excluded.push({n,z,reason:'history'});continue}
  const {label,promise}=truth(p,z),netBytes=payload(p,z)
  const u=clock(),ideal=plan.map(f=>readZ(p.modes,f.uv,z));grader+=clock()-u
  for(const noise of stage==='old'?['near']:priv.noises){
   const reports=plan.map((f,i)=>{
    const r=ideal[i],y=noise==='near'?putReport(r):putReport(r.add(f.e),-1)
    assert(y.sub(r).abs().le(f.e));return y
   })
   const wire=plan.map((f,i)=>bytes(['H',...f.uv])+bytes(Number(reports[i].mul(1000000).n)))
   const path={n,stage,z,label,promise,noise,netBytes,wire,
    nm:reports.map(r=>Number(r.mul(1000000).n)),hit:reports.findIndex((y,i)=>limit.add(ten).add(plan[i].e).lt(y))+1}
   for(const prm of [false,true]){
    if(prm&&promise==='gap')continue
    const hist=[],key=prm?'guard':'raw'
    let C=C0,r=initial[+prm],hash=key
    while(true){
      if(status(r.status))assert.equal(r.status,label)
      else assert(['both','numeric'].includes(r.status))
      const U=r.upper
      const uvUpper=U?Number((U.n*1000000000n+U.d-1n)/U.d):null
      hist.push([r.status,r.n,uvUpper,r.cells,+(!!r.strict),r.bench??0])
      if(status(r.status)||C.step===plan.length)break
      const j=C.step,y=reports[j]
      hash+='/'+y
      if(!memo.has(hash)){
       const t=clock(),D=condition(C,plan[j],y),result=check(D,prm)
       const dt=clock()-t;calc+=dt;checks++
       result.bench=Math.round(dt*1000)
       memo.set(hash,[D,result])
      }
      ;[C,r]=memo.get(hash)
    }
    path[key]=hist
   }
   const finalLog=plan.map((f,i)=>({...f,y:reports[i]}))
   assert.equal(lipschitz({log:[...C0.log,...finalLog]},fail),'obstructed')
   rows.push(path)
  }
 }
 times[n]={pre,calc,checks,grader,all:clock()-t}
 console.log(n,rows.length,checks,Math.round(clock()-t),'ms')
}
const dump={unit:'mm',schema:'Zero-indexed prefixes [status,vertexCount,upper rounded up to 1e-9 mm in integer units,proofCells,strict,computeMicroseconds]. Missing guard = no promise. hit=0 if no direct threshold violation in 32. Prices and net bytes exclude shared model.',plans,excluded,times,ms:clock()-t0,rows}
const out=process.argv.length>2?'Partial-19.json':'Runs-19.json'
writeFileSync(local(out),JSON.stringify(dump)+'\n')
console.log(out,rows.length,dump.ms)
