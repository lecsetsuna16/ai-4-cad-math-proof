// Exact classification and sufficient one-test separators.
// All functions consume only public modes and reports.
import {q,seq,num,zero,one,ten,pass,fail,limit,error,arc,row,value,norm,admits,assert,id} from './Domain-18.mjs'
import {polytopes,points,impose} from './Poly-18.mjs'
import {upper,passWitness,derivative,rim,invisible} from './Field-18.mjs'
export const trimRow=(p,t)=>row(p.modes,arc(t))
export function relaxation(p,poly,level=pass){
 // Necessary conditions only. Empty relaxations rule out the whole good class.
 const rows=[...p.history]
 for(let i=0;i<=8;i++){
    const uv=arc(q(i).div(8))
    rows.push(row(p.modes,uv),row(p.modes,uv.map(x=>x.neg())))
 }
 let rel=poly
 for(const f of rows)rel=rel.map(t=>impose(t,f,level)).filter(b=>b.V.length)
 return rel
}
function combine(z,x,l){return x.map((v,i)=>z[i].add(v.sub(z[i]).mul(l)))}
export function zeroLocal(p){
 return points(polytopes({...p,bounds:p.bounds.map((v,i)=>i<2?v:[zero,zero])}))
}
function good(p,polys,V,level){
 // Each proposed surface must pass the continuum check on its own branch.
 const tryIt=z=>admits(p,z)&&(level.eq(pass)?passWitness(p,z):
    (norm(z).le(level.sub(1).mul('25/16').sq())&&
     (z.slice(2).every(x=>x.le(0))||derivative(p,level).certified&&rim(p,z,level,false).ok)))
 for(const list of [zeroLocal(p),V,...polys.map(b=>points([b]))]){
   const x=list.find(tryIt)
   if(x)return x
   if(list.length){
     const mid=list.reduce((u,v)=>u.map((x,i)=>x.add(v[i]))).map(x=>x.div(list.length))
     if(tryIt(mid))return mid
   }
 }
 return null
}
export function classify(p,{promise=true}={}){
 const poly=polytopes(p),V=points(poly)
 if(!V.length)return {status:'contradiction',vertices:0}
 if(!V.every(z=>norm(z).le('36/625')))return {status:'unresolved',reason:'global disk not redundant'}
 const low=promise?pass:limit,hi=promise?fail:limit
 const R=relaxation(p,poly,low),PV=points(R)
 const safe=PV.length?good(p,R,PV,low):null
 const th=hi.sub(1).mul('25/16').sq()
 const x=V.find(z=>promise?th.le(norm(z)):th.lt(norm(z)))
 // An unmodified antipode is available even with negative offsets.
 const cert=x?null:upper(p,V,hi)
 let bad=x?{z:x,location:'unmodified antipode'}:null
 if(cert?.result==='counterexample'){
   const uv=arc(cert.t),v=value(row(p.modes,uv),cert.z)
   if(promise?hi.le(v):hi.lt(v))bad={z:cert.z,uv,deviation:v}
 }
 if(!bad&&!promise)for(const z of V){
   const t=rim(p,z,hi,false).bad
   if(t){bad={z,uv:arc(t),deviation:value(trimRow(p,t),z)};break}
 }
 const noPass=!PV.length,noFail=cert?.result==='bounded'
 assert(!safe||!noPass)
 assert(!bad||!noFail)
 const status=safe&&bad?'both':noPass&&noFail?'outside-promise':
   noPass&&bad?'fail':noFail&&safe?'pass':'unresolved'
 return {status,vertices:V.length,relaxedVertices:PV.length,safe,bad,
   noPass,noFail,proof:cert?.result??'global',visits:cert?.tests??0}
}
export function proveQuestion(p,poly,PV,f,gauge){
 assert(PV.length)
 const peak=PV.map(v=>value(f,v)).reduce((a,b)=>a.lt(b)?b:a)
 const cap=peak.lt(pass)?peak:pass
 const e=error(gauge),gate=cap.add(ten).add(e)
 const J=poly.map(b=>impose(b,f,cap.add(e.mul(2))))
 const V=points(J)
 assert(V.length)
 const test=upper(p,V)
 return {gauge,uv:f.uv,cap,gate,n:V.length,test,certified:test.result==='bounded'}
}
// Search along segments within a single support branch. No point supplied
// by the evaluator is used. Exact tests are repeated after interpolation.
export function blindPair(p,gauge='L'){
 const bound=error(gauge).mul(2).sub('1/100000')
 const candidates=zeroLocal(p).filter(z=>passWitness(p,z))
 for(const B of polytopes(p)){
  const V=points([B])
  for(const a of candidates)for(const b of V){
    if(!admits(p,a)||!admits(p,b)||!rim(p,b).bad)continue
    let l=zero,h=one
    for(let j=0;j<8;j++){
      const mid=l.add(h).div(2)
      if(rim(p,combine(a,b,mid)).bad)h=mid
      else l=mid
    }
    const z=combine(a,b,h),t=rim(p,z).bad
    if(!admits(p,z)||!t)continue
    const proof=invisible(p,a,z,bound)
    if(proof.certified)return {a,z,t,uv:arc(t),low:value(trimRow(p,t),a),
      high:value(trimRow(p,t),z),bound,proof}
  }
 }
 return null
}
