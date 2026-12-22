// All rankers receive the same UV addresses and history. QR and MPME
// follow the published scores, with a documented deterministic tie rule.
import {q,zero,one,num,seq,pass,fail,ten,valid,id,arc,row,value,error} from './Domain-18.mjs'
import {polytopes,points,edges,impose} from './Poly-18.mjs'
import {classify,relaxation,proveQuestion,blindPair} from './Judge-18.mjs'
import {upper} from './Field-18.mjs'
const dp=(a,b)=>a.reduce((v,x,i)=>v+x*b[i],0)
const n2=a=>dp(a,a)
const key=f=>id(f.uv)
const fl=z=>z.map(t=>t.show())
function fast(f){return {n:fl(f.a),floatC:f.c.show()}}
export function menu(p,used=[]){
 const out=new Map()
 function add(uv){
   const k=id(uv)
   if(valid(uv)&&!out.has(k)&&!used.includes(k))out.set(k,row(p.modes,uv))
 }
 for(const f of p.history)add(f.uv)
 for(let i=0;i<=32;i++){
   const [u,v]=arc(q(i).div(32))
   add([u,v]);add([u.neg(),v.neg()])
 }
 for(let i=0;i<=16;i++)for(let j=0;j<=16;j++)add([q(-i).div(64),q(-j).div(64)])
 for(let x=-6;x<=6;x++)for(let y=-6;y<=6;y++)add([q(x).div(8),q(y).div(8)])
 return [...out.values()].map(f=>({...f,...fast(f)}))
}
function residual(n,Q){
 let v=n.slice()
 for(let k=0;k<2;k++)for(const u of Q){
   const t=dp(v,u)
   v=v.map((x,i)=>x-t*u[i])
 }
 return v
}
function weakest(X){
 const n=X[0].length,z=seq(n),V=z.map(i=>z.map(j=>+(i===j)))
 const A=z.map(i=>z.map(j=>X.reduce((s,r)=>s+r[i]*r[j],0)))
 for(let it=0;it<100*n*n;it++){
   let p=0,q=1
   for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)
     if(Math.abs(A[i][j])>Math.abs(A[p][q])){p=i;q=j}
   if(Math.abs(A[p][q])<1e-13)break
   const t=Math.atan2(2*A[p][q],A[q][q]-A[p][p])/2,c=Math.cos(t),s=Math.sin(t)
   const rotate=r=>{const x=r[p],y=r[q];r[p]=c*x-s*y;r[q]=s*x+c*y}
   A.forEach(rotate);V.forEach(rotate)
   for(let i=0;i<n;i++){
     const x=A[p][i],y=A[q][i];A[p][i]=c*x-s*y;A[q][i]=s*x+c*y
   }
 }
 const j=z.reduce((i,k)=>A[i][i]<A[k][k]?i:k)
 const v=V.map(a=>a[j])
 return {v,eigen:A[j][j]}
}
export function pivot(p,M,unit=false){
 const scale=seq(p.n).map(i=>unit?(Math.max(...M.map(f=>Math.abs(f.n[i])))||1):1)
 const normalize=n=>n.map((x,i)=>x/scale[i])
 const X=p.history.map(f=>normalize(fl(f.a))),Q=[]
 for(const x of X){
   const v=residual(x,Q),norm=Math.sqrt(n2(v))
   if(norm>1e-10)Q.push(v.map(t=>t/norm))
 }
 const w=Q.length===p.n?weakest(X):null
 const score=f=>w?dp(normalize(f.n),w.v)**2:n2(residual(normalize(f.n),Q))
 const f=M.reduce((u,t)=>score(t)>score(u)+1e-15?t:u)
 return {f,rank:Q.length,scale,criterion:w?'MPME':'QR',score:score(f),eigen:w?.eigen}
}
export function prepare(p){
 const poly=polytopes(p)
 const V=points(poly),rel=relaxation(p,poly)
 return {p,poly,V,PV:points(rel)}
}
// Numerical proposal only. Intersections are taken within each branch,
// never between a sparse solution on one support and one on another.
export function task(ctx,M,gauge,capTrials=8){
 const {p,V,poly,PV}=ctx
 const P=PV.map(fl),A=poly.map(b=>({v:b.V.map(t=>fl(t.z)),e:edges(b)}))
 const targets=[],log=[],visited=new Set()
 const add=t=>{
   const f=row(p.modes,arc(t))
   if(!targets.some(r=>r.t.eq(t)))targets.push({...fast(f),t})
 }
 add(zero);add(q('1/2'));add(one)
 const first=upper(p,V)

 if(first.t)add(first.t)
 const start=targets.map(x=>x.t)
 let choice
 for(let iter=0;iter<capTrials;iter++){
   const candidates=M.filter(f=>!visited.has(key(f)))
   if(!candidates.length)break
   const props=A.map(({v,e})=>({v,e,U:v.map(x=>targets.map(t=>t.floatC+dp(t.n,x)))}))
   const entries=candidates.map(f=>{
     const barrier=Math.min(pass.show()-f.floatC,Math.max(...P.map(x=>dp(f.n,x))))+2*error(gauge).show()
     let score=-Infinity
     for(const {v,e,U} of props){
       const a=v.map(x=>dp(x,f.n)-barrier)
       for(let j=0;j<v.length;j++)if(a[j]<=0)score=Math.max(score,...U[j])
       for(const [i,j] of e)if(a[i]*a[j]<0){
         const z=a[j]/(a[j]-a[i])
         for(let k=0;k<targets.length;k++)score=Math.max(score,U[i][k]*z+U[j][k]*(1-z))
       }
     }
     return {f,score}
   })
   entries.sort((a,b)=>a.score-b.score)
   const {f,score}=entries[0]
   visited.add(key(f))
   const cert=proveQuestion(p,poly,PV,f,gauge)
   const leak=cert.test
   log.push({uv:f.uv,finiteScore:score,actual:leak.result,extra:leak.t,remaining:leak.z})
   if(!choice||cert.certified||iter===capTrials-1)choice={f,cert}
   if(cert.certified)break
   if(leak.t)add(leak.t)
 }
 return {...choice,start,log}
}
export function policy(p,method='task',gauge='H',used=[]){
 const result=classify(p)
 if(result.status!=='both')return {result}
 const ctx=prepare(p),M=menu(p,used)
 if(!M.length)return {result,stop:'menu-exhausted'}
 let g
 if(method==='task')g=task(ctx,M,gauge)
 else{
   if(['qr','scaled'].includes(method))g=pivot(p,M,method==='scaled')
   else if(method==='sensitivity'){
     const s=f=>Math.max(...f.n.slice(2))
     g={f:M.reduce((a,b)=>s(b)>s(a)?b:a)}
   }else throw Error('unknown method')
   g.cert=proveQuestion(p,ctx.poly,ctx.PV,g.f,gauge)
 }
 const {f,...rest}=g
 return {result,menuSize:M.length,...rest}
}
export function bestPlan(p){
 const state=classify(p)
 if(state.status!=='both')return {state}
 const lower=blindPair(p)
 const L=lower?null:policy(p,'task','L')
 const picked=L?.cert?.certified?L:policy(p,'task','H')
 if(!picked.cert)return {state,lower,picked}
 const ub=picked.cert.certified?(picked.cert.gauge==='L'?1:2):null
 return {state,lower,picked,prices:{weighted:[lower?2:1,ub],equal:[1,ub?1:null]}}
}
// Fixed-budget list with terminal gates. Until the first failed upper
// bound, every actual source belongs to the shrinking conservative set.
// Exact ranking and actual reads are kept distinct.
export function batch(p,gauge='H',budget=2){
 const state=classify(p)
 if(state.status!=='both')return {state,plan:[],status:state.status}
 const ctx=prepare(p),plan=[],used=[]
 for(let j=0;j<budget;j++){
   const pick=task(ctx,menu(p,used),gauge,6)
   if(!pick.cert)break
   const {cert,f,start,log}=pick
   plan.push({uv:f.uv,gate:cert.gate,cap:cert.cap,start,log,n:cert.n,
     tests:cert.test.tests})
   if(cert.certified)return {state,plan,status:'certified'}
   used.push(key(f))
   ctx.poly=ctx.poly.map(t=>impose(t,f,cert.cap.add(error(gauge).mul(2)))).filter(t=>t.V.length)
   ctx.V=points(ctx.poly)
 }
 return {state,plan,status:'budget-without-proof'}
}
