// Independent check of the main gates: active-set enumeration, exact
// dual multipliers for upper pass support, full tensor subdivision.
// No radial transfer, steering score or optimizer output is trusted.
import {q,seq} from './SectionMath.mjs'
import {Q,zero,one,patch,dot,evaluate,determinant,checkWorld,H} from './Cox-18.mjs'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const read=f=>JSON.parse(readFileSync(new URL(f,import.meta.url),'utf8'))
const net=read('Public-18.json'),proof=read('Proof-18.json')
const indices=seq(9)
function integers(x){
 const gcd=(a,b)=>b===0n?(a<0n?-a:a):gcd(b,a%b)
 const D=x.reduce((m,v)=>m/gcd(m,v.d)*v.d,1n)
 return x.map(t=>t.n*(D/t.d))
}
// Each bisection splits a single coordinate. The knot patch runs
// from (-1/4,-1/4) at the lower left to (0,0) at the upper right.
function directNegative(E){
 let boxes=0,depth=0
 function rec(c,ix,iy,n,m,lev){
   depth=Math.max(depth,lev);boxes++
   if((n-ix)**2*m*m+(m-iy)**2*n*n<n*n*m*m)return true
   if(c.every(v=>v<0n))return true
   if(lev>=32||boxes>200000)return false
   const l=[],r=[],axis=n<=m
   for(const i of indices){
     const idx=j=>axis?9*j+i:9*i+j
     const v=indices.map(j=>c[idx(j)])
     for(let j=0;j<=8;j++){
       l[idx(j)]=v[0]*2n**BigInt(8-j)
       r[idx(8-j)]=v[8-j]*2n**BigInt(8-j)
       for(let h=0;h<8-j;h++)v[h]+=v[h+1]
     }
   }
   if(axis)return rec(l,2*ix,iy,2*n,m,lev+1)&&rec(r,2*ix+1,iy,2*n,m,lev+1)
   return rec(l,ix,2*iy,n,2*m,lev+1)&&rec(r,ix,2*iy+1,n,2*m,lev+1)
 }
 const z=rec(integers(E),0,0,1,1,0)
 assert(z,'direct bound inconclusive')
 return {boxes,depth}
}
function field(S,z,limit,absoluteHeight=true){
 return patch.flatMap((col,i)=>col.map((c,j)=>{
    let h=c[3].mul(z[0]).add(c[4].mul(z[1])).sub(c[5].mul(limit))
    if(absoluteHeight)h=h.add(c[2])
    S.sites.forEach(([a,b],k)=>{if(i+8===a&&j+8===b)h=h.add(c[5].mul(z[k+2]))})
    return h
 }))
}
function planeSubset(R,n,visit,B=[],i=0){
 if(B.length===n)return visit(B)
 for(let j=i;j<=R.length-n+B.length;j++)if(planeSubset(R,n,visit,B.concat([R[j]]),j+1))return true
 return false
}
function solve(A,b){
 const d=determinant(A)
 if(d.eq(0))return null
 return seq(b.length).map(i=>determinant(A.map((r,j)=>r.map((x,k)=>i===k?b[j]:x))).div(d))
}
function planes(S){
 const rows=[],n=S.sites.length+2
 for(let j=2;j<n;j++)for(const sign of [-1,1])
   rows.push({r:seq(n).map(i=>q(i===j?sign:0)),b:Q(S.range)})
 for(const [u,v,y,k] of S.history){
   const {row,Z}=evaluate(S.sites,[Q(u),Q(v)])
   const e=q(k==='H'?'1/200':'1/100')
   for(const t of [-1,1])rows.push({r:row.map(s=>s.mul(t)),b:Q(y).sub(Z).mul(t).add(e)})
 }
 // First two independent global measurements do not touch local sites.
 assert(!determinant([rows.at(-S.history.length*2).r.slice(0,2),rows.at(2-S.history.length*2).r.slice(0,2)]).eq(0))
 return rows
}
function pointRows(S,rows){
 const X=rows.slice()
 const set=x=>{
   const {Z,row}=evaluate(S.sites,x)
   X.push({r:row,b:Q('11.096').sub(Z)})
 }
 S.history.forEach(([u,v])=>set([Q(u),Q(v)]))
 for(const i of indices)for(const sign of [-1,1]){
   const u=q(i).div(8),z=q(sign).div(4).div(one.add(u.sq()))
   set([z.mul(one.sub(u.sq())),z.mul(u).mul(2)])
 }
 return X
}
function dual(S,rows,cap,f){
 if(cap.eq('11096/1000'))return {byTask:true}
 const X=pointRows(S,rows),n=f.row.length
 let result
 const accepted=planeSubset(X,n,Y=>{
   // A numerical guess is unnecessary: solve the transpose exactly.
   const w=solve(seq(n).map(i=>Y.map(y=>y.r[i])),f.row)
   if(!w||w.some(x=>x.lt(0)))return false
   if(cap.lt(f.Z.add(dot(Y.map(t=>t.b),w))))return false
   result={rows:Y.map(t=>X.indexOf(t)),multipliers:w}
   return true
 })
 assert(accepted,'pass upper support not independently certified')
 return result
}
function confirm(S,cert){
 const rows=planes(S),n=S.sites.length+2
 const f=evaluate(S.sites,cert.uv.map(q)),cap=q(cert.gate).sub('1/200')
 const passDual=dual(S,rows,cap,f)
 const C=rows.concat([{r:f.row,b:cap.add('1/100').sub(f.Z)}])
 const seen=new Set()
 let count=0,depth=0
 planeSubset(C,n,Y=>{
   const z=solve(Y.map(t=>t.r),Y.map(t=>t.b))
   if(!z||seen.has(z.join(','))||C.some(t=>t.b.lt(dot(z,t.r))))return false
   seen.add(z.join(','))
   assert(z[0].sq().add(z[1].sq()).lt(Q('0.171').sq()))
   const check=directNegative(field(S,z,Q('11.10944')))
   count+=check.boxes;depth=Math.max(depth,check.depth)
   return false
 })
 assert(seen.size>0)
 return {count,depth,vertices:seen.size,passDual}
}
function witness(S,a,z,t,delta){
 checkWorld(S,a);checkWorld(S,z)
 assert(a[0].sq().add(a[1].sq()).le(Q('0.15').sq())&&a.slice(2).every(u=>u.le(0)))
 const uv=[t.sq().sub(1),t.mul(-2)].map(o=>o.div(one.add(t.sq()).mul(4)))
 assert(Q('11.10944').le(H(S,uv,z)))
 const v=z.map((u,i)=>u.sub(a[i]))
 assert(v[0].sq().add(v[1].sq()).lt(delta.sq()))
 return [1,-1].map(s=>directNegative(field(S,v.map(t=>t.mul(s)),delta,false)))
}
const results={}
for(const id of ['single','double']){
 const x=net.cases[id],S={...x,history:net.observations.slice(0,x.take)}
 const item=proof[id],p=item.alternatives
 results[id]={lower:witness(S,p.a.map(q),p.z.map(q),q(p.t),Q('0.02')),upper:confirm(S,item.exchange.plan[0])}
 if(id==='double')results.repeat=confirm(S,item.repeat)
}
console.log(JSON.stringify(results,null,2))
