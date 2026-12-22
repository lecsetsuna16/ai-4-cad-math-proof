import {cover} from './Bound-19.mjs'
// Frozen design, independent of later responses. Only a certified decision stops it.
// No evaluator import. This is a public fixed prefix with online stopping.
import {q,zero,one,seq,assert,id,test,lipPoint,value,points,cut,init,ten,max,limit} from './Domain-19.mjs'
const xy=f=>id(f.uv)
function risk(V,T){
 let sum=0,hi=-Infinity
 const A=V.map(z=>z.map(x=>x.show()))
 for(const [c,...a] of T){
  let U=-Infinity
  for(const z of A){
    let d=c
    for(let i=0;i<z.length;i++)d+=a[i]*z[i]
    if(d>U)U=d
  }
  sum+=Math.max(U-limit.show()+0.005,0)**2
  hi=Math.max(hi,U)
 }
 return hi+sum*2
}
export function tighten(B,f,z){
 const b=value(f,z).add(f.e.mul(2)).sub(f.c)
 return B.map(t=>cut(t,f.a,b)).filter(r=>r.V.length)
}
export function design(p){
 const C=init(p)
 if(!C.V.length)return []
 const each=seq(65).map(j=>test(p,lipPoint(p.k,q(j).div(64))))
 const T=each.map(f=>[f.c,...f.a].map(x=>x.show()))
 const fallback=C.V[0].map((_,i)=>i<2?C.V.reduce((s,z)=>s.add(z[i]),zero).div(C.V.length):zero)
 const z=p.anchor??fallback
 const fixed=p.bounds.slice(0,2).every(([a,b])=>a.eq(b))
 let B=C.B,order=[],seen=new Set()
 function use(f){if(!seen.has(xy(f))){seen.add(xy(f));order.push(f)}}
 // First measure the noisy global mode at its gain maximum when it is unknown.
 const ang=Math.atan2(z[1].show(),z[0].show())/2
 function outer(phi){return test(p,[Math.cos(phi),Math.sin(phi)].map(v=>q(Math.round(500000*v)).div(1000000)))}
 if(!fixed){
  const f=outer(ang);use(f)
  B=tighten(B,f,z)
 }
 // Upper-only forecast for a low-defect item. Actual online update uses BOTH inequalities.
 for(let j=0;j<2;j++){
  let best=null
  for(const f of each){
   if(seen.has(xy(f)))continue
   const S=tighten(B,f,z),V=points(S)
   if(!V.length)continue
   const score=risk(V,T)
   if(!best||score<best.score-1e-13)best={f,score,S}
  }
  if(!best)break
  B=best.S;use(best.f)
 }
 if(fixed&&p.anchor&&p.n===4&&order.length===2){
  // Compare the two-step greedy trial to the two separate sensitivity peaks.
  const pair=[2,3].map(i=>each.reduce((f,g)=>f.a[i].lt(g.a[i])?g:f))
  const P=pair.reduce((R,f)=>tighten(R,f,z),C.B)
  const ok1=cover(p,points(tighten(C.B,order[0],z))).ok
  if(!ok1&&points(P).length&&cover(p,points(P)).ok&&!cover(p,points(B)).ok){
   order=[];seen.clear();pair.forEach(use)
  }
 }
 const score=f=>Math.max(...C.V.map(z=>value(f,z).show()))
 const queue=each.map(f=>[score(f),f]).sort((a,b)=>b[0]-a[0])
 // More rim addresses at high initial conditional height, with global neighbors interleaved.
 let j=0
 for(const [,f] of queue){
   use(f)
   if(!fixed&&++j%3===0)use(outer(ang+(j%2?-1:1)*Math.ceil(j/6)/50))
   if(order.length>=32)break
 }
 assert(order.length>=32)
 return order.slice(0,32)
}
