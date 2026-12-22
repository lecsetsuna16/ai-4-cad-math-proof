// Status at this prefix only. A failed upper proof is never a rejection.
import {q,num,seq,zero,one,ten,id,init,cut,points,norm,limit,pass,fail,baseline,inside,lipPoint,row,value,assert,max,strictRootBound} from './Domain-19.mjs'
import {bb} from './Bound-19.mjs'
const cache=new WeakMap()
const memoSq=new WeakMap()
function ns(z){
 if(!memoSq.has(z))memoSq.set(z,norm(z))
 return memoSq.get(z)
}
function less(a,b){return a.n*b.d<a.d*b.n}
function checks(p,z,L,strict){
 if(!cache.has(p))cache.set(p,new Map())
 const M=cache.get(p),key=String(L)+'/'+strict+'/'+id(z)
 if(!M.has(key))M.set(key,bb(p,z,L,strict))
 return M.get(key)
}
const avg=V=>V[0].map((_,i)=>V.reduce((s,z)=>s.add(z[i]),zero).div(V.length))
// A deliberately optimistic candidate polytope for passing pieces.
// Every admitted passing surface satisfies each cut; emptiness suffices.
function relax(C,L,where){
 const {p}=C
 let B=C.B
 function restrict(a,b){
  B=B.map(R=>cut(R,a,b)).filter(R=>R.V.length)
  return B.length
 }
 // Outside the local span all directions are available, up to sign.
 for(const j of [16,12,20,8,24,0,32,4,28,14,18,10,22]){
   const t=q(j).div(32),x=one.sub(t.sq()).div(one.add(t.sq())),y=t.mul(2).div(one.add(t.sq()))
   for(const s of [1,-1]){
    const a=[x.sq().sub(y.sq()),x.mul(y).mul(2*s),...p.modes.map(()=>zero)]
    if(!restrict(a,L.sub(1).div('16/25')))return []
   }
 }
 const X=[...(Array.isArray(where)?[row(p.modes,where)]:[]),...C.log.slice(-3)]
 for(const j of [20,22,24,18,26,28,16,30,32,34,14,12,36,38,40,42,44,46])
   X.push(row(p.modes,lipPoint(p.k,q(j).div(64))))
 for(const f of X)if(!restrict(f.a,L.sub(f.c)))return []
 return B
}
export function check(C,promise=false){
 const {p,V,log}=C,n=V.length
 if(!n)return {status:'conflict',n}
 let g=zero,m=zero
 for(const z of V){
  if(less(g,ns(z)))g=ns(z)
  for(const t of z.slice(2))if(less(m,t))m=t
 }
 if(!g.le('36/625'))return {status:'numeric',reason:'disk-cut-required',n}
 const low=promise?pass:limit,high=promise?fail:limit
 const far=V.reduce((a,b)=>less(ns(a),ns(b))?b:a)
 const upper=baseline(far).add(m)
 const direct=log.some(f=>low.lt(f.y.sub(f.e).sub(ten)))
 let bad=null,good=null,unknown=false,cells=0,tries=0
 const methods=new Set()
 // First separate "all <= limit" (or all < F) from "there exists a violation".
 for(const z of [far,...V.filter(x=>x!==far)]){
  const a=checks(p,z,high,promise)
  cells+=a.count;tries++
  if(a.bad){
   bad={z,at:a.bad}
   if(Array.isArray(a.bad)){
    const v=value(row(p.modes,a.bad),z)
    assert(promise?high.le(v):high.lt(v))
   }
   break
  }
  if(!a.ok)unknown=true
  else methods.add(a.method)
 }
 const excludes=!bad&&!unknown
 const common={n,upper:excludes?high:upper,strict:promise&&excludes,
   globalSq:g,localPositive:m,excluded:excludes,direct,cells,tries,methods:[...methods]}
 if(!promise&&excludes)return {...common,status:'pass',good:V[0]}
 if(!promise&&direct)return {...common,status:'fail',bad}
 let empty=direct
 function tryGood(z){if(z&&checks(p,z,low,false).ok)good=z}
 function seek(B,W){
   const h=low.sub(1).div("16/25").sq();const lo=W.filter(z=>!less(h,ns(z)))
   lo.sort((a,b)=>a.slice(2).reduce((s,v)=>s+v.show(),0)-b.slice(2).reduce((s,v)=>s+v.show(),0))
   for(const z of lo){tryGood(z);if(good)return}
   for(const b of B){tryGood(avg(points([b]).slice(0,4)));if(good)return}
 }
 if(!empty){
  if(p.anchor&&inside(C,p.anchor))tryGood(p.anchor)
  if(!good)seek(C.B,V)
  if(!good){
    const B=relax(C,low,bad?.at)
    if(B.length)seek(B,points(B))
    else empty=true
  }
 }
 const status=good&&bad?'both':excludes&&good?'pass':empty&&bad?'fail':
   empty&&excludes?'outside-promise':'numeric'
 return {...common,status,good,bad,noGood:empty}
}
// Lipschitz baseline. A single retained witness above threshold blocks this
// certificate. Otherwise use a conservative diameter bound or leave open.
export function lipschitz(C,L=limit){
 const u=q('-4/5'),zeroAt=[u,zero]
 let v=null,b=null
 for(const f of C.log){
  const r=f.y.sub(ten).add(f.e)
  const t=r.add(f.uv[0].sub(u).abs().mul(74))
  v=v===null?t:t.lt(v)?t:v
  const w=r.add(q('8/5').mul(74))
  b=b===null?w:w.lt(b)?w:b
 }
 if(!v||L.lt(v))return 'obstructed'
 return b.le(L)?'pass':'numeric'
}
