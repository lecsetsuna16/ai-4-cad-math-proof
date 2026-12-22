// No imports from selector, conditional polytope, subdivision or classifier.
// Independent intersection of pairs of lines. Rebuild each leaf directly
// from its box and the original net by two blossom evaluation matrices.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {q,seq} from './SectionMath.mjs'
import {patch,Q,one,zero,evaluate,readZ,checkWorld,dot} from './Cox-18.mjs'
const read=f=>JSON.parse(readFileSync(new URL(f,import.meta.url),'utf8'))
const D=read('Public-19.json'),P=read('Proofs-19.json'),T=Q('1.10272'),H=Q('0.005')
const ix=seq(9),key=z=>z.join('|')
function valid(p,uv){
 const [x,y]=uv.map(a=>a.mul(-4)),s=x.sq().add(y.sq()),k=Q(p.trim)
 assert(one.le(s)&&s.le('256/25'))
 if([x,y].every(t=>zero.le(t)&&t.le(1))){
  const a=x.mul(one.sub(k)).div(one.sub(x.mul(k)))
  assert(one.le(a.sq().add(y.sq())))
 }
}
function projected(p,F,obs){
 const z=p.anchor.map(Q)
 p.global.forEach(([a,b],i)=>assert(Q(a).eq(z[i])&&Q(b).eq(z[i])))
 assert(p.sites.length===2&&z.slice(2).every(x=>x.eq(0)))
 const V=new Set()
 for(const i of p.atMost===1?[0,1]:[2]){
  const r=Q(p.range),a=i===1?zero:r,b=i===0?zero:r
  const rows=[[one,zero,a],[one.neg(),zero,a],[zero,one,b],[zero,one.neg(),b]]
  for(const [j,uv] of F.entries()){
   valid(p,uv)
   const [, ,x,y]=evaluate(p.sites,uv).row
   assert(zero.le(x)&&zero.le(y))
   const e=obs?Q(obs[j].y).sub(readZ(p.sites,uv,z)):H
   assert(e.abs().le(H))
   rows.push([x,y,H.add(e)])
   if(obs)rows.push([x.neg(),y.neg(),H.sub(e)])
  }
  for(const [a,b,c] of rows)for(const [d,e,f] of rows){
   const det=a.mul(e).sub(b.mul(d))
   if(det.eq(0))continue
   const x=c.mul(e).sub(f.mul(b)).div(det),y=f.mul(a).sub(c.mul(d)).div(det)
   if(rows.every(([g,h,k])=>g.mul(x).add(h.mul(y)).le(k)))V.add(key([z[0],z[1],x,y]))
  }
 }
 return V
}
const cache=new Map()
function basis(l,r){
 const k=key([l,r])
 if(cache.has(k))return cache.get(k)
 const M=ix.map(i=>{
  let A=[one]
  for(let j=0;j<8;j++){
   const x=j<i?r:l
   A=seq(A.length+1).map(h=>(A[h]??zero).mul(one.sub(x)).add((A[h-1]??zero).mul(x)))
  }
  assert(A.reduce((s,y)=>s.add(y),zero).eq(1))
  return A
 })
 cache.set(k,M);return M
}
function transform(F,X,Y){
 const R=X.map(a=>ix.map(j=>dot(a,F.map(t=>t[j]))))
 return R.map(row=>Y.map(b=>dot(b,row)))
}
function fields(p,z,diff){
 const k=Q(p.trim)
 const f=ix.map(i=>ix.map(j=>{
  const [,,Z,A,B,W]=patch[8-i][8-j]
  const t=p.sites.findIndex(([a,b])=>a===16-i&&b===16-j)
  const v=(diff?zero:Z.sub(W.mul(10))).add(A.mul(z[0])).add(B.mul(z[1])).add(t<0?zero:W.mul(z[t+2]))
  // coefficient of (1-k*x)^2 by counting ordered pairs
  const c=q((8-i)*(7-i)).add(one.sub(k).mul(2*i*(8-i))).add(one.sub(k).sq().mul(i*(i-1))).div(56)
  const g=one.sub(k).sq().mul(i*(i-1)).div(56).add(c.mul(j*(j-1)-56).div(56))
  return [v,W,g]
 }))
 return [0,1,2].map(t=>f.map(r=>r.map(a=>a[t])))
}
let totals=0,leaves=0,signs=0
function patchProof(p,e,cap,diff=false){
 assert(e.ok&&q(e.U).le(cap))
 const z=e.z.map(q),V=fields(p,z,diff)
 if(!diff)assert(dot(z.slice(0,2),z.slice(0,2)).le(T.sub(1).div('16/25').sq()))
 else assert(z[0].eq(0)&&z[1].eq(0))
 const table=new Map(e.book)
 assert.equal(table.size,e.book.length)
 function walk(path,x,y,N){
  if(!table.has(path)){
   assert(path.length<13&&e.book.some(([s])=>s.startsWith(path)))
   for(const h of [0,1,2,3])walk(path+h,2*x+h%2,2*y+(h>>1),2*N)
   return
  }
  leaves++
  const mul=table.get(path),L=mul===undefined?null:q(mul)
  table.delete(path)
  const bx=basis(q(x).div(N),q(x+1).div(N)),by=basis(q(y).div(N),q(y+1).div(N))
  const G=transform(V[2],bx,by)
  if(!L){assert(G.flat().every(t=>t.lt(0)));return}
  assert(zero.le(L))
  const A=transform(V[0],bx,by),B=transform(V[1],bx,by)
  for(const i of ix)for(const j of ix){
   assert(zero.lt(B[i][j]))
   assert(A[i][j].add(L.mul(G[i][j])).le(q(e.U).mul(B[i][j])))
   signs++
  }
 }
 walk('',0,0,1)
 assert(!table.size);totals++
}
function validate(p,A,F,obs){
 const S=p.sites.length===1?new Set([-1,1].map(s=>key([Q('0.09'),Q('0.12'),Q(p.range).mul(s)]))):projected(p,F,obs)
 assert(S.size&&A.ok&&q(A.U).le(T))
 assert.deepEqual(S,new Set(A.vertices.map(t=>key(t.z))))
 for(const v of A.vertices){
  patchProof(p,v,T)
  const z=v.z.slice(0,2).map(q)
  assert(q(v.U).le(q(A.U))&&one.le(q(A.U))&&dot(z,z).le(q(A.U).sub(1).div('16/25').sq()))
 }
}
for(const n of ['overlap','deeper','sparse','tiny']){
 const p=D.cases[n],pos=P.positive[n],hist=P.histories[n],a=p.anchor.map(Q),F=pos.questions.map(f=>f.map(q))
 validate(p,pos.proof,F)
 const obs=hist.trace
 assert.deepEqual(F.map(key),obs.map(v=>key(v.uv)))
 for(const [i,f] of F.entries()){
   const Z=readZ(p.sites,f,a)
   assert(q(obs[i].Z).eq(Z))
   const y=q(obs[i].y)
   assert(y.le(Z.add(H))&&Z.add(H).lt(y.add('1/1000000')))
 }
 validate(p,hist.actual,F,obs)
 if(n==='tiny')continue
 const {alternatives,bound}=P.opposites[n]
 assert.equal(alternatives.length,n==='overlap'?2:1)
 const sum=a.map(()=>zero)
 for(const b of alternatives){
  const z=b.z.map(q),uv=b.uv.map(q)
  checkWorld({...p,history:[]},z)
  valid(p,uv)
  assert(T.add(10).lt(readZ(p.sites,uv,z)))
  z.forEach((t,i)=>{assert(a[i].le(t));sum[i]=sum[i].add(t.sub(a[i]))})
  const misses=F.map((x,j)=>H.lt(readZ(p.sites,x,z).sub(obs[j].y).abs()))
  assert.equal(misses.filter(Boolean).length,1)
 }
 assert.equal(alternatives.length,new Set(alternatives.map(b=>key(b.z))).size)
 for(const j of F.keys()){
   assert(alternatives.some(b=>F.every((x,i)=>i===j||readZ(p.sites,x,b.z.map(q)).sub(obs[i].y).abs().le(H))))
 }
 assert.equal(key(sum),key(bound.z))
 patchProof(p,bound,Q('0.0199'),true)
}
{
 const p=D.cases.overlap,o=P.late.one
 validate(p,P.late.post,[o.uv.map(q)],[o])
 const h=P.opposites.joint,w=D.cases.joint,z=h.z.map(q),a=h.A.map(q)
 checkWorld({...w,history:[]},z)
 assert.equal(key(a),key(w.anchor.map(Q)))
 const uv=h.uv.map(q);valid(w,uv)
 assert(T.add(10).lt(readZ(w.sites,uv,z)))
 for(const [i,b] of h.bounds.entries()){
  assert.equal(key(z.map((v,j)=>v.sub(a[j]).mul(i?-1:1))),key(b.z))
  patchProof(w,b,Q('0.0099'),true)
 }
 assert(h.bounds.length===2)
 for(const d of h.demo){
   const f=d.uv.map(q);valid(w,f)
   for(const x of [a,z])assert(readZ(w.sites,f,x).sub(q(d.y)).abs().le(H))
 }
}
console.log('PASS full covers, one-sided and actual intersections, difference bounds, replay and deletion.',{totals,leaves,signs})
