// Generate small, exact, replayable proof objects. Links to truth live here,
// never in Plan. Covers use a fixed reference, independent of actual reports.
import {writeFileSync} from 'node:fs'
import {q,num,one,zero,seq,assert,read,local,value,height,max,norm,ten,id,input,init,points,condition,inside,lipPoint,limit,fail,pass,test,putReport,unit,baseline,brackets} from './Domain-19.mjs'
import {cover,bb,prove} from './Bound-19.mjs'
import {design,tighten} from './Plan-19.mjs'
import {check,lipschitz} from './Judge-19.mjs'
import {derivative} from './Field-18.mjs'
import {readZ} from './Cox-18.mjs'
const doc=read(local('Public-19.json')),pname=id=>input(doc,id)
const result={unit:'mm',limit,histories:{},positive:{},opposites:{},regression:{}}
for(const n of ['test4','test6']){
 const p=pname(n),C=init(p),X=[['0.0975','0.123',0,0],['0.105','0.126',0,0]].map(a=>a.map(num))
 assert(check(C).status==='both'&&check(C,true).status==='pass')
 const checks=X.map(z=>{
   assert(inside(C,z))
   const T=brackets(norm(z),13).map(r=>one.add(r.mul('16/25')))
   const delta=C.log.map(f=>readZ(p.modes,f.uv,z).sub(f.y))
   C.log.forEach((f,i)=>assert(delta[i].abs().le(f.e)))
   return {z,T,delta}
 })
 const diff=brackets(norm(X[0].map((x,i)=>x.sub(X[1][i]))),13)
 assert(checks[0].T[1].le(limit)&&limit.lt(checks[1].T[0])&&diff[1].add(unit).le('1/100'))
 result.regression[n]={checks,diff}
}
const replay=(C,f,z,sign=1)=>{
 const x=readZ(C.p.modes,f.uv,z)
 assert(x.eq(height(f,z)))
 const y=putReport(x.add(f.e.mul(sign)),-sign)
 assert(y.sub(x).abs().le(f.e))
 const D=condition(C,f,y)
 assert(inside(D,z))
 return [D,{uv:f.uv,Z:x,y,noise:y.sub(x),instrument:'H',status:check(D)}]
}
function evidence(p,z,cap,opts){
 const r=prove(p,z,cap,{...opts,record:true})
 assert(r.ok)
 return {z,cap,...r}
}
function example(n,count){
 const p=pname(n),A=p.anchor,C=init(p),F=design(p).slice(0,count)
 assert(check(C).status===(count?'both':'pass'))
 let D=C,B=C.B,trace=[]
 for(const f of F){
  B=tighten(B,f,A)
  const [R,t]=replay(D,f,A);D=R;trace.push(t)
 }
 assert(check(D).status==='pass')
 const V=points(B)
 const proof=cover(p,V,limit,{record:true}),plain=cover(p,V,limit,{plain:true,depth:13})
 assert(proof.ok&&plain.ok)
 const margin=limit.sub(proof.U),hull=A.map((_,i)=>V.map(z=>z[i]).reduce(max))
 const boxUV=lipPoint(p.k,q(42).div(128))
 const testBox=value(test(p,boxUV),hull)
 result.positive[n]={questions:F.map(f=>f.uv),V,proof,margin,rawNodes:plain.nodes,hull,boxUV,testBox,
  derivative:derivative(p,limit)}
 result.histories[n]={A,initial:check(C),trace,actual:cover(p,D.V,limit,{record:true})}
 if(n==='tiny')return
 const spec=n==='overlap'?[['0.27',0],[0,'0.27']]:[['0.24',0]]
 const alternatives=spec.map((ds,i)=>{
  const z=[...A.slice(0,2),...ds.map(num)]
  assert(inside(C,z))
  const k=lipPoint(p.k,num(count===2?'0.35':'0.32'))
  const uv=i?[k[1],k[0]]:k
  const peak=value(test(p,uv),z)
  assert(limit.lt(peak))
  const replayAllExcept=F.map((_,i)=>F.every((f,j)=>j===i||height(f,z).sub(trace[j].y).abs().le(f.e)))
  assert(replayAllExcept.includes(true))
  return {z,uv,peak,replayAllExcept}
 })
 const dz=A.map((x,i)=>alternatives.map(a=>a.z[i].sub(x)).reduce((x,y)=>x.add(y)))
 const bound=evidence(p,dz,num('0.0199'),{diff:true})
 result.opposites[n]={alternatives,bound}
 if(count===2){
  const f=test(p,[num('-0.17678'),num('-0.17678')])
  const [K,s]=replay(C,f,A,-1)
  const post=cover(p,K.V,limit,{record:true})
  assert(post.ok&&check(condition(D,f,s.y)).status==='pass')
  result.late={one:s,post}
 }
 console.log(n,proof.U.show(),proof.nodes,plain.nodes,bound.U.show())
}
for(const [n,count] of Object.entries({overlap:2,sparse:1,deeper:1,tiny:0}))example(n,count)
{
 const p=pname('joint'),C=init(p),A=p.anchor,dz=[0,0,'-0.131','0.30'].map(num)
 const z=A.map((x,i)=>x.add(dz[i])),uv=lipPoint(p.k,num('0.264')),peak=value(test(p,uv),z)
 assert(inside(C,z)&&limit.lt(peak)&&bb(p,A).ok)
 const bounds=[1,-1].map(s=>evidence(p,dz.map(x=>x.mul(s)),num('0.0099'),{diff:true}))
 const demo=[]
 let D=C
 for(const f of design(p).slice(0,3)){
  const y=putReport(height(f,z).add(height(f,A)).div(2))
  D=condition(D,f,y)
  assert(inside(D,A)&&inside(D,z))
  demo.push({uv:f.uv,y,both:true})
 }
 result.opposites.joint={A,z,uv,peak,bounds,demo}
}
assert(check(init(pname('contradiction'))).status==='conflict')
writeFileSync(local('Proofs-19.json'),JSON.stringify(result,null,1)+'\n')
