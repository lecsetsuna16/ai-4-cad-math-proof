// Public input only. Floating proposals do not by themselves certify any price.
import {pathToFileURL} from 'node:url'
import {B,r,s,g,e,L,cap,here,read,history,jump,pix,grid,sum} from './History-16.mjs'
import {validate,lower,upper,missing} from './Cert-16.mjs'
const b=B.show(),rho=r.show(),G=grid,g0=g.show(),eta=e.show(),s0=s.show(),L0=L.show()
const limits={D:cap.show(),R:1}
function windows(P){
 const M=P.M.map(x=>x.map(y=>y.show())), V=P.valleys.map(x=>x.map(y=>y.show()))
 function base(k,w){
   if(k==='R')return b*b*(1+g0*w*w)
   const u=rho*w
   let gap=Infinity
   for(const [x,y] of M)gap=Math.min(gap,Math.max(0,b*x-u,u-b*y))
   let extra=g0*gap*gap
   if(extra>0)for(const [x,z] of V)extra=Math.min(extra,z*z-b*b+g0*(z*x-u)**2)
   return b*b-g0*u*u/(s0*s0)+extra
 }
 const width=(k,w,err=eta)=>{
   if(k==='R')return (b-rho-2*err/Math.sqrt(1+g0*w*w))/L0
   const d=Math.sqrt(base(k,w))
   return Math.sqrt(((d-2*err)**2-rho*rho+g0*(rho*w)**2/(s0*s0))/(g0*rho*rho))
 }
 return {base,width}
}
function propose(P,guard){
 const {base,width}=windows(P)
 function step(k,x,outer){
   const limit=limits[k]
   const E=eta+(outer?0:guard)
   let lo=0,hi=limit
   for(let i=0;i<48;i++){
     const w=(lo+hi)*.5
     if(w-width(k,w,E)<x.show())lo=w
     else hi=w
   }
   const idx=outer?Math.ceil(G*hi)+1:Math.floor(G*lo)-1
   const clipped=idx/G>=limit
   const w=clipped?limit:idx/G
   const y=G*(w+width(k,w,E))
   if(outer)return [Math.ceil(y)+1,clipped?'cap':idx]
   const T=Math.floor((Math.sqrt(base(k,w))-eta-guard*.5)*G)
   return [k,idx,Math.floor(y)-1,T]
 }
 const a=P.F[0][0],X=[a],U=[null],V=[{x:a,plan:[]}]
 for(let c=1;c<=150;c++){
   const candidates=[['R',c-1]]
   if(c>=70)candidates.push(['D',c-70])
   if(X.at(-1)!==null){
     const [R,D]=candidates.map(([k,j])=>step(k,X[j],true))
     const y=Math.max(R[0],D?.[0]??-Infinity)
     const x=jump(P.F,pix(y))
     if(x)U.push([y,D?.[1]??null,R[1]])
     X.push(x)
   }
   let best
   for(const [k,j] of candidates){
     const u=step(k,V[j].x,false)
     if(!best||u[2]>best.end)best={x:jump(P.F,pix(u[2])),end:u[2],plan:[...V[j].plan,u]}
   }
   if(best.x===null)return {U,plan:best.plan}
   V.push(best)
 }
 throw Error('could not propose a cover')
}
// Look for a single fixed alternative for each omitted test. Optional
// witnesses are found after freezing the plan and are not fed into search.
export function omissions(P,plan){
 const {width}=windows(P)
 const candidates=P.F.flatMap(([u,v])=>[u,v,u.add(v).div(2)])
 const steps=[]
 for(const [k,i] of plan){
   const w=i/G,d=width(k,w)
   steps.push(w-d,w,w+d)
 }
 steps.sort((x,y)=>x-y)
 for(let j=0;j<steps.length;j++){
   const x=steps[j],y=steps[j+1]??x
   candidates.push(pix(Math.round(G*x)),pix(Math.round(G*(x+y)/2)))
 }
 return plan.map((_,i)=>{
   const rest=plan.filter((_,j)=>i!==j)
   return candidates.find(t=>missing(P,rest,t))??null
 })
}
export function solve(rows){
 return solveState(history(rows))
}
// F can also be an inner or outer approximation of the residual set
// after measurements for which the full reference is still possible.
export function solveState(P){
 const {status}=P
 if(status!=='both')return {status,price:['accept','reject'].includes(status)?0:null}
 let best
 // Fallback to the R15 domain if a narrowly spaced boundary defeats rounding.
 for(const guard of [0.000001,0.00000003]){
   try{
     const {U,plan}=propose(P,guard)
     const high=upper(P,plan),lo=lower(P,U).length
     best={status,price:lo===high?high:null,lower:lo,upper:high,plan,U}
     if(best.price!==null)break
   }catch(err){if(err.code!=='ERR_ASSERTION')throw err}
 }
 if(!best){
   const plan=[]
   let x=P.F[0][0]
   for(const row of propose(history([]),.000001).plan){
     if(!x||pix(row[2]).le(x))continue
     plan.push(row)
     x=jump(P.F,pix(row[2]))
   }
   const high=upper(P,plan)
   best={status,price:high===1?1:null,lower:1,upper:high,plan,U:[null],fallback:'unconditioned'}
 }
 if(best.plan.length<=8)best.deleted=omissions(P,best.plan)
 validate(P,best)
 return best
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const source=read(process.argv[2]??here('Cases-16.json'))
 if(source.prior!=='R15-east-promised'||source.unit!=='mm')throw Error('unsupported prior or units')
 const cert=Object.fromEntries(Object.entries(source.cases).map(([id,rows])=>[id,solve(rows)]))
 console.log(JSON.stringify(cert))
}
