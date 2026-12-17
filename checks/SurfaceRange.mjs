// Exact geometry on convex cells. Public coordinates and lengths are
// rational millimetres. No source surface or hidden incidence is read.
import assert from 'node:assert/strict'
import {q,min,max,sqrtUp} from './SectionMath.mjs'
export const zero=q(0),one=q(1)
export const dot=(a,b)=>a.reduce((s,x,i)=>s.add(q(x).mul(b[i])),zero)
const plus=(a,b)=>a.map((x,i)=>q(x).add(b[i]))
const sub=(a,b)=>a.map((x,i)=>q(x).sub(b[i]))
const times=(a,c)=>a.map(x=>q(x).mul(c))
const mix=(a,b,t)=>plus(a,times(sub(b,a),t))
const norm=a=>dot(a,a)
const unit=t=>max(0,min(1,t))
const cross=(a,b)=>a[0].mul(b[1]).sub(a[1].mul(b[0]))
const orient=(a,b,c)=>cross(sub(b,a),sub(c,a))
const next=(T,i)=>T[(i+1)%T.length]
const xy=p=>p.slice(0,2)
const inside=(T,p)=>T.every((a,i)=>zero.le(orient(a,next(T,i),p)))
const same=(a,b)=>a.every((x,i)=>x.eq(b[i]))
const order=(a,b)=>a[0].lt(b[0])?-1:b[0].lt(a[0])?1:a[1].lt(b[1])?-1:b[1].lt(a[1])?1:0
// Reconstruct cyclic order from unordered XY coordinates.
// Reject an interior sample, collinear boundary sample or duplicate.
export function polygon(raw){
 const P=raw.map(t=>t.map(q)).sort(order)
 assert(P.length>=3&&P.every((p,i)=>p.length===4&&zero.le(p[3])&&(i===0||order(P[i-1],p)!==0)))
 function chain(R){
   const v=[]
   for(const t of R){
      while(v.length>=2&&orient(v.at(-2),v.at(-1),t).le(0))v.pop()
      v.push(t)
   }
   return v.slice(0,-1)
 }
 const R=chain(P).concat(chain([...P].reverse()))
 assert.equal(R.length,P.length,'expected strictly convex boundary vertices only')
 return R
}
// A retained chord is specified by its two XY endpoints, not by hidden indices.
export function partition(raw,locks=[]){
 let P=[polygon(raw)]
 for(const endpoints of locks){
   const [p,r]=endpoints.map(t=>t.map(q))
   const k=P.findIndex(c=>c.some(t=>same(p,xy(t)))&&c.some(t=>same(r,xy(t))))
   assert(k!==-1,'crossing or unknown chord')
   const c=P[k],ids=[p,r].map(z=>c.findIndex(t=>same(z,xy(t)))).sort((i,j)=>i-j)
   const [i,j]=ids
   assert(j-i>=2&&j-i<c.length-1,'expected nontrivial, nonduplicate chord')
   P.splice(k,1,c.slice(i,j+1),c.slice(j).concat(c.slice(0,i+1)))
 }
 return P
}
function plane(P,Q,R){
 const [x,y,z]=P,a=sub(Q,P),b=sub(R,P),D=cross(a,b)
 assert(zero.lt(D))
 const u=a[2].mul(b[1]).sub(a[1].mul(b[2])).div(D)
 const v=a[0].mul(b[2]).sub(a[2].mul(b[0])).div(D)
 return [u,v,z.sub(x.mul(u)).sub(y.mul(v))]
}
const linear=(l,p)=>l[0].mul(p[0]).add(l[1].mul(p[1])).add(l[2])
// sign=+1 is the high solid, -1 the low solid. Coplanar supporting
// triples may overlap. They define the same function on the overlap.
function supports(P,k,sign){
 const D=P.map(t=>[...xy(t),t[2].add(t[3].add(k.mul(norm(xy(t))).div(2)).mul(sign))])
 const out=[]
 for(let i=0;i<D.length-2;i++)for(let j=i+1;j<D.length-1;j++)for(let l=j+1;l<D.length;l++){
   const a=plane(D[i],D[j],D[l])
   if(D.every(t=>zero.le(linear(a,t).sub(t[2]).mul(sign))))
      out.push({tri:[D[i],D[j],D[l]].map(xy),a,b:k.mul(-sign).div(2)})
 }
 assert(out.length)
 return out
}
export const value=(face,p)=>linear(face.a,p).add(face.b.mul(norm(p)))
// Exact clipping of two triangular XY domains including touching pieces.
function overlap(A,B){
 let T=A
 for(let i=0;i<3;i++){
   const out=[],s=p=>orient(B[i],next(B,i),p)
   for(let j=0;j<T.length;j++){
      const a=T[j],b=next(T,j),c=s(a),d=s(b)
      if(zero.le(c))out.push(a)
      if(c.lt(0)!==d.lt(0))out.push(mix(a,b,c.div(c.sub(d))))
   }
   T=out
 }
 return T
}
function nearestOnSegment(p,a,b){
 const v=sub(b,a)
 if(norm(v).eq(0))return a
 return mix(a,b,unit(dot(sub(p,a),v).div(norm(v))))
}
export function lift(raw,kappa,locks=[]){
 const k=q(kappa)
 assert(zero.le(k))
 return partition(raw,locks).map(P=>({hi:supports(P,k,1),lo:supports(P,k,-1)}))
}
export function vertical(cells){
 let hit
 for(const c of cells)for(const f of c.hi)for(const g of c.lo){
    const T=overlap(f.tri,g.tri)
    if(!T.length)continue
    const candidates=[...T],k=g.b.sub(f.b)
    if(zero.lt(k)){
       const center=times(sub(xy(f.a),xy(g.a)),one.div(k.mul(2)))
       if(inside(f.tri,center)&&inside(g.tri,center))candidates.push(center)
       for(let i=0;i<T.length;i++)candidates.push(nearestOnSegment(center,T[i],next(T,i)))
    }
    for(const p of candidates){
       const high=value(f,p),low=value(g,p),spread=high.sub(low)
       if(!hit||hit.spread.lt(spread))hit={xy:p,high,low,spread}
    }
 }
 assert(hit&&zero.le(hit.spread))
 return hit
}
export function height(cells,point){
 const p=point.map(q)
 const on=side=>cells.flatMap(c=>c[side].filter(f=>inside(f.tri,p))).map(f=>value(f,p))
 const pick=arr=>{assert(arr.length&&arr.every(x=>x.eq(arr[0])));return arr[0]}
 return [pick(on('lo')),pick(on('hi'))]
}

// Certified point-to-solid interval, including points inside and below.
// Truncate the quadratic interpolation of each extremal patch at tolerance tau.
// Each PL subsolid is the convex hull of bottom and top vertices.
const dist2=(p,a)=>norm(sub(p,a))
function triangleDistance2(p,a,b,c){
 const U=sub(b,a),V=sub(c,a),W=sub(p,a),u=dot(U,U),v=dot(V,V),s=dot(U,V)
 const D=u.mul(v).sub(s.sq())
 if(zero.lt(D)){
   const i=dot(W,U).mul(v).sub(dot(W,V).mul(s)).div(D)
   const j=dot(W,V).mul(u).sub(dot(W,U).mul(s)).div(D)
   if(zero.le(i)&&zero.le(j)&&i.add(j).le(1))return norm(sub(sub(W,times(U,i)),times(V,j)))
 }
 return [[a,b],[b,c],[a,c]].map(([x,y])=>dist2(p,nearestOnSegment(p,x,y))).reduce(min)
}
function prismDistance2(p,T){
 const D=T.map(t=>[...xy(t),zero])
 if(inside(T,p)&&zero.le(p[2])&&p[2].le(linear(plane(...T),p)))return zero
 let best=min(triangleDistance2(p,...T),triangleDistance2(p,...D))
 for(let i=0;i<3;i++){
   best=min(best,triangleDistance2(p,T[i],D[i],next(D,i)))
   best=min(best,triangleDistance2(p,T[i],next(T,i),next(D,i)))
 }
 return best
}
const half=(x,y)=>times(plus(x,y),q('1/2'))
function *pieces(T,b,tau){
 const L2=T.map((a,i)=>dist2(a,next(T,i))).reduce(max)
 if(b.abs().mul(L2).le(tau.mul(3))){yield T;return}
 const [a,c,d]=T,ac=half(a,c),cd=half(c,d),da=half(d,a)
 for(const Q of [[a,ac,da],[ac,c,cd],[da,cd,d],[ac,cd,da]])yield* pieces(Q,b,tau)
}
function approx(cells,side,p,u,tau){
 let count=0,D
 for(const cell of cells)for(const f of cell[side]){
    const drift=f.a[0].sub(u.mul(2)),minH=f.tri.map(t=>drift.mul(t[0]).add(f.a[1].mul(t[1])).add(f.a[2])).reduce(min)
    const r2=f.tri.map(norm).reduce(max)
    assert(zero.lt(minH.add(min(f.b,0).mul(r2))),'failed sufficient positive-thickness check')
    for(const tri of pieces(f.tri,f.b,tau)){
       const top=tri.map(t=>[...t,value(f,t).sub(u.mul(2).mul(t[0]))])
       // AABB distance is a rigorous lower bound on this convex PL prism.
       const lb=zero.add(p.map((v,k)=>{
          const c=top.map(t=>t[k]),l=k===2?zero:c.reduce(min),h=c.reduce(max)
          return max(0,max(l.sub(v),v.sub(h))).sq()
       }).reduce((x,y)=>x.add(y)))
       if(D!==undefined&&D.le(lb))continue
       const d=prismDistance2(p,top)
       D=D===undefined?d:min(D,d)
       count++
    }
 }
 assert(D!==undefined)
 const root=sqrtUp(D,1000000000n)
 return {plSquared:D,lower:max(zero,root.sub('1/1000000000').sub(tau)),upper:root.add(tau),evaluated:count}
}
// Edits for this experiment only: f(x,y) -> f(x,y)-2*u*x.
export function query(cells,point,command=0,tolerance='1/2000',epsilon='1/20'){
 const u=q(command),tau=q(tolerance),p=point.map(q)
 assert(zero.lt(tau)&&zero.le(u)&&u.le(1)&&p.length===3)
 const small=approx(cells,'hi',p,u,tau),large=approx(cells,'lo',p,u,tau)
 const l=small.lower,r=large.upper
 const radius=r.sub(l).div(2)
 const impossible=q(epsilon).mul(2).lt(large.lower.sub(small.upper))
 return {small,large,answer:l.add(r).div(2),radius,status:impossible?'impossible':radius.le(epsilon)?'certified':'refine'}
}
