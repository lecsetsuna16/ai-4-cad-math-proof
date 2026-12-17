// Search with no access to a specimen. All candidates are generated
// by refining the known polynomial pieces, with no peak list.
import assert from 'node:assert/strict'
import {readFileSync,writeFileSync} from 'node:fs'
import {q,min,max,seq,infNorm,inverse,row,tensor,sqrtUp,dot,nullVector} from './SectionMath.mjs'
function *sets(n,k,start=0){
 if(k===0){yield [];return}
 for(let j=start;j<=n-k;j++)
   for(const s of sets(n,k-1,j+1))yield [j,...s]
}
function splineAxis(T,subdivision){
 const nodes=T.slice(1).flatMap((t,i)=>seq(subdivision).map(j=>q(t).sub(T[i]).mul(j).div(subdivision).add(T[i]))).slice(1)
 return axis(nodes,nodes.map(t=>row(T,t)),T.length-3)
}
function axis(nodes,rows,k){
 let best,checked=0,nonsingular=0
 for(const S of sets(nodes.length,k)){
    checked++
    const M=S.map(i=>rows[i]),V=inverse(M)
    if(!V)continue
    nonsingular++
    const cost=infNorm(V)
    if(!best||cost.lt(best.cost))best={nodes:S.map(i=>nodes[i]),M,V,cost}
 }
 assert(best,'no invertible choice on the candidate grid')
 return {...best,checked,nonsingular,candidates:nodes.length}
}

const width=T=>T.slice(1).map((x,i)=>q(x).sub(T[i])).reduce(min)
const divide=(n,a,b)=>seq(n+1).map(i=>q(b).sub(a).mul(i).div(n).add(a))
function weights(B,u){
 if(!B.edit)return [q(1)]
 const t=q(u).sub(B.edit[0]).div(q(B.edit[1]).sub(B.edit[0]))
 return [q(1).sub(t),t]
}
function command(B,n){
 const us=B.edit?divide(n,...B.edit):[q(0)]
 return axis(us,us.map(u=>weights(B,u)),B.edit?2:1)
}
function geometry(P,B){
 const {H,A,m,slope:g}=P,shift=q(m).mul(g)
 assert(q(0).le(g)&&q(0).lt(A)&&q(A).lt(m)&&q(A).lt(H))
 assert(q(0).lt(P.noise)&&q(0).lt(P.eps))
 if(B.edit)assert(q(B.edit[0]).lt(B.edit[1]))
 for(const [j,T] of [B.X,B.Y].entries()){
   assert(T.length>=4&&q(0).lt(width(T)))
   assert((j===0?shift:q(0)).lt(T[0])&&q(T.at(-1)).lt(P.plate[j]))
 }
 const G=sqrtUp(q(4).div(width(B.X).sq()).add(q(4).div(width(B.Y).sq())))
 const L=q(A).mul(G),K=sqrtUp(q(g).add(L).sq().add(1))
 const ml=L.mul(m),rho=ml.add(sqrtUp(ml.sq().add(q(A).sq())))
 const d2=q(m).sq().mul(q(g).sq().add(1))
 assert(ml.sq().lt(d2))
 return {G,L,K,rho,d2,shift}
}
const margin=(geom,N)=>q(1).div(N).sub(geom.G.mul(geom.rho))
function score(P,geom,N){
 const mu=margin(geom,N),C=q(0).lt(mu)?geom.K.div(mu):null
 return {N,mu,C,answer:C?.mul(P.noise)??null,pass:!!C&&C.mul(P.noise).le(P.eps)}
}
function site(P,u,x,y){
 return {u,x,y,point:[q(x).sub(q(P.m).mul(P.slope)),q(y),q(P.H).add(q(x).mul(P.slope)).add(P.m)]}
}
function rows(B,sites){
 return sites.map(({u,x,y})=>tensor([weights(B,u)],tensor([row(B.X,x)],[row(B.Y,y)]))[0])
}
const stations=(P,X,Y,U)=>U.flatMap(u=>X.flatMap(x=>Y.map(y=>site(P,u,x,y))))
function plan(P,B){
 const geom=geometry(P,B),history=[]
 let best=null
 for(const n of P.refine){
   const X=splineAxis(B.X,n),Y=splineAxis(B.Y,n),U=command(B,n)
   const quality=score(P,geom,X.cost.mul(Y.cost).mul(U.cost))
   history.push({n,quality,trials:[U,X,Y].map(t=>[t.candidates,t.checked,t.nonsingular])})
   if(!best||quality.N.lt(best.quality.N))best={n,U,X,Y,quality}
 }
 const {U,X,Y,quality}=best
 const tests=stations(P,X.nodes,Y.nodes,U.nodes)
 const status=quality.pass?'certified':'bound-inconclusive'
 const worstLower=q(P.A).mul(2).div(quality.N.mul(geom.K))
 const nullBand=band(P,geom,q(0))
 const minimal=quality.pass&&nullBand.ok&&q(P.eps).mul(2).lt(worstLower)
 return {status,geom,history,...best,tests,worstLower,nullBand,minimal}
}
// The row selection above is complete before any counterexample is made.
// Find two different designs compatible with each submitted table.
// All inequalities below use outward rounding. No nearest-point optimizer.
function band(P,{d2,L},v){
 const swing=q(P.m).mul(v).mul(2)
 const lower=d2.sub(swing).sub(L.mul(P.m).sq())
 const lo=q(0).lt(lower)?max(0,sqrtUp(lower).sub('1/1000000')):q(0)
 const hi=sqrtUp(d2.add(swing).add(v.sq()))
 const common=hi.add(lo).div(2)
 return {lo,hi,common,ok:hi.sub(lo).le(q(P.noise).mul(2))}
}
function witness(P,B,d,S,vector){
 const F=rows(B,S),n=d.tests.length
 let w=vector??nullVector(F,n)
 if(!w)return {status:'full-rank-only'}
 const plus=w.map(v=>v.mul(P.A))
 const v=F.map(r=>dot(r,plus).abs()).reduce(max,q(0))
 const box=band(P,d.geom,v)
 const highs=rows(B,d.tests).map(r=>dot(r,plus))
 const biggest=highs.map(v=>v.abs()).reduce(max)
 const i=highs.findIndex(a=>a.abs().eq(biggest))
 const {u,x,y}=d.tests[i],sign=highs[i].lt(0)?-1:1
 const z=q(P.H).add(q(P.slope).mul(x)).add(biggest)
 const gap=biggest.mul(2).div(d.geom.K)
 const status=box.ok&&q(P.eps).mul(2).lt(gap)?'collision':'bound-inconclusive'
 return {status,one:plus.map(a=>a.mul(sign)),other:'negative of one',v,box,future:{u,x,y,z,gap}}
}
function uniform(a,b,n){return seq(n).map(j=>q(b).sub(a).mul(2*j+1).div(2*n).add(a))}
// Comparator only. Chebyshev abscissae rounded to nearest micrometre.
function cheb(T,n){
 const l=q(T[0]).show(),r=q(T.at(-1)).show()
 return seq(n).map(j=>q(Math.round(1000*((l+r)/2-(r-l)/2*Math.cos((2*j+1)*Math.PI/(2*n))))).div(1000))
}
function audit(P,B,d,reuse){
 const T=d.tests
 const W=S=>witness(P,B,d,S)
 const drop=T.map((_,i)=>W(T.filter((_,j)=>j!==i)))
 const lines=d.U.nodes.flatMap(u=>d.X.nodes.map(x=>{
   const t=T.filter(p=>!q(u).eq(p.u)||!q(x).eq(p.x))
   const alias=W(t)
   // Check all coefficients of the restricted curve, not just its samples.
   const lineTests=t.filter((_,j)=>j%d.Y.nodes.length===0)
   assert(lineTests.every(s=>seq(d.Y.nodes.length).every(i=>{
     const R=tensor([weights(B,s.u)],tensor([row(B.X,s.x)],[seq(d.Y.nodes.length).map(j=>q(+(i===j)))]))[0]
     return dot(R,alias.one).eq(0)
   })))
   return {u,x,alias}
 }))
 const post=S=>({sites:S,witness:W(S)})
 const nx=d.X.nodes.length,ny=d.Y.nodes.length
 const regular=post(stations(P,uniform(d.geom.shift,P.plate[0],nx),uniform(0,P.plate[1],ny),d.U.nodes))
 const C=stations(P,cheb(B.X,nx),cheb(B.Y,ny),d.U.nodes)
 const alternatives=seq(T.length).map(i=>witness(P,B,d,C,seq(T.length).map(j=>q(+(i===j)))))
 const chosen=alternatives.find(w=>w.status==='collision')??alternatives[0]
 const out={drop,lines,regular,chebyshev:{sites:C,witness:chosen}}
 if(reuse)out.reused=post(reuse)
 if(B.edit)out.noEdit=post(stations(P,d.X.nodes,d.Y.nodes,[q(B.edit[0]).add(B.edit[1]).div(2)]))
 return out
}
const [input,output]=process.argv.slice(2)
const P=JSON.parse(readFileSync(input??new URL('Sections-12.json',import.meta.url),'utf8').replace(/^\uFEFF/,''))
const results=Object.fromEntries(Object.entries(P.cases).map(([key,B])=>[key,plan(P,B)]))
for(const [key,d] of Object.entries(results)){
 const b=P.cases[key]
 d.audit=audit(P,b,d,results[b.reuse]?.tests)
}
const s=JSON.stringify(results,null,2)+'\n'
if(output)writeFileSync(output,s)
else process.stdout.write(s)
