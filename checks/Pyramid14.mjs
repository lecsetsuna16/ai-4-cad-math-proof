// Exact all-query diameter for an equal-height rim and one higher point.
// A cone is translated so that the elevated point is at the origin.
// No triangulation enumeration. See Research-14.md section 6.
import assert from 'node:assert/strict'
import {q,seq,dot} from './SectionMath.mjs'
import {xy,zero,one,minus,plus,scale,norm2,inside,key,cyclic,sqrtBounds} from './FineTerrain.mjs'
export function pyramid(M){
 const {n,V,k}=M,O=V[n],rim=V[0][2],H=O[2].sub(rim),nodes=seq(n)
 assert(k.eq(0)&&zero.lt(H)&&zero.lt(rim)&&V.every(v=>v[3].eq(0)))
 assert(nodes.every(i=>V[i][2].eq(rim)))
 const G=nodes.map(i=>minus(V[i].slice(0,3),O.slice(0,3)))
 const allowed=e=>nodes.filter(i=>dot(G[i],e).le(0))
 const all=nodes.map(i=>key([i,(i+1)%n,n]))
 let best={rho2:zero,v:0,active:[0],coef:[one],residual:[zero,zero,zero]}
 let pairs=0,rays=0
 for(const v of nodes){
   const d=G[v]
   // In a one-ray contact the polar half plane can cut a boundary edge.
   // Test directly whether the surviving vertices enclose the peak.
   for(const i of nodes){
     const a=G[i],s=dot(d,a).div(norm2(a));rays++
     if(s.le(0))continue
     const e=minus(d,scale(a,s)),r2=norm2(e)
     if(e[2].le(0)||r2.le(best.rho2))continue
     const S=allowed(e)
     if(S.length>=3&&inside(S.map(j=>V[j]),O))
       best={rho2:r2,v,active:[i],coef:[s],residual:e}
   }
   // Two-ray projection. The contact chord cuts out an allowed cap
   // containing the peak iff the vertical component of e is positive.
   for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){
     const a=G[i],b=G[j],u=norm2(a),w=norm2(b),t=dot(a,b),det=u.mul(w).sub(t.sq())
     const da=dot(d,a),db=dot(d,b)
     const l=da.mul(w).sub(db.mul(t)).div(det),r=db.mul(u).sub(da.mul(t)).div(det)
     pairs++
     if(l.lt(0)||r.lt(0))continue
     const e=minus(d,plus(scale(a,l),scale(b,r))),r2=norm2(e)
     if(zero.lt(e[2])&&best.rho2.lt(r2))best={rho2:r2,v,active:[i,j],coef:[l,r],residual:e}
   }
 }
 const S=allowed(best.residual)
 assert(S.length>=3&&inside(S.map(i=>V[i]),O))
 assert(best.active.every(j=>S.includes(j)&&dot(G[j],best.residual).eq(0)))
 const far=[]
 for(const [h,i] of S.entries()){
   const j=cyclic(S,h)
   far.push(key([i,j,n]))
   for(let z=i+1;z<i+(j-i+n)%n;z++)far.push(key([i,z%n,(z+1)%n]))
 }
 assert.equal(far.length,n)
 const t=sqrtBounds([best.rho2,best.rho2],15).map(d=>d.div(H.add(d)))
 const diameter=t.map(s=>H.mul(s))
 const ans={H,...best,S,near:all,far,t,diameter,radius:diameter.map(x=>x.div(2)),pairs,rays}
 if(t[0].eq(t[1]))ans.witness=plus(O.slice(0,3),scale(G[best.v],one.sub(t[0])))
 return ans
}
