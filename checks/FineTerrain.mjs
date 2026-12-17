// Certified local point-to-solid distance. Coordinates in mm.
// Input scalars are integers or rational "n/d" strings.
// The arithmetic module is reused from round 12.
import assert from 'node:assert/strict'
import {q,seq,min,max,dot,sqrtUp} from './SectionMath.mjs'
export const zero=q(0),one=q(1)
export const plus=(a,b)=>a.map((u,i)=>u.add(b[i]))
export const minus=(a,b)=>a.map((u,i)=>u.sub(b[i]))
export const scale=(a,b)=>a.map(u=>u.mul(b))
export const xy=v=>v.slice(0,2), norm2=v=>dot(v,v)
export const cross=(a,b)=>a[0].mul(b[1]).sub(a[1].mul(b[0]))
export const ori=(a,b,c)=>cross(minus(xy(b),xy(a)),minus(xy(c),xy(a)))
export const cyclic=(v,i)=>v[(i+1)%v.length]
export const key=t=>[...t].sort((a,b)=>a-b).join('-')
export const decodeKey=t=>t.split('-').map(Number)
export const inside=(T,p)=>T.every((a,j)=>!ori(a,cyclic(T,j),p).lt(0))
const clamp=(x,l=zero,r=one)=>min(r,max(x,l))
const mid=(x,y)=>x.add(y).div(2)
const pair=x=>[x,x]
const merge=(a,b)=>[min(a[0],b[0]),min(a[1],b[1])]

export function model(data,u=0){
 const n=data.boundary.length
 assert(n>=3&&data.inner.length===4)
 const k=q(data.kappa),command=q(u)
 assert(!k.lt(0)&&!command.lt(0)&&command.le(1))
 const edit=data.edit.map(q)
 const V=[...data.boundary,data.inner].map(row=>{
   const v=row.map(q)
   assert(v.length===4&&!v[3].lt(0))
   return [...xy(v),v[2].sub(command.mul(dot(edit,[...xy(v),one]))),v[3]]
 })
 for(let i=0;i<n;i++)for(let j=0;j<=n;j++)if(j!==i&&j!==(i+1)%n)
   assert(zero.lt(ori(V[i],V[(i+1)%n],V[j])),'expected strictly convex CCW boundary and one strict interior point')
 const T=[]
 for(let a=0;a<n-1;a++)for(let b=a+1;b<n;b++)for(let c=b+1;c<=n;c++){
   const o=ori(V[a],V[b],V[c])
   assert(!o.eq(0),'three collinear points')
   const ids=o.lt(0)?[a,c,b]:[a,b,c]
   const tri=ids.map(i=>V[i])
   if(c!==n&&inside(tri,V[n]))continue
   const longest=tri.map((p,j)=>norm2(minus(xy(p),xy(cyclic(tri,j))))).reduce(max)
   assert(k.mul(longest).div(6).lt(tri.map(p=>p[2].sub(p[3])).reduce(min)),
    'sufficient positive thickness test failed; model not certified')
   T.push({id:key(ids),ids,tri})
 }
 return {n,k,V,T,command}
}

// Construct I(z +/- eta +/- kappa*|x|^2/2) -/+ kappa*|x|^2/2.
// On an edge both adjacent triangles give exactly the same trace.
export function surface(face,k,sign){
 const p=face.tri.map(x=>xy(x))
 const z=face.tri.map((v,i)=>v[2].add(v[3].add(k.mul(norm2(p[i])).div(2)).mul(sign)))
 const U=minus(p[1],p[0]),V=minus(p[2],p[0]),d=cross(U,V)
 const a=z[1].sub(z[0]),b=z[2].sub(z[0])
 const l=[a.mul(V[1]).sub(b.mul(U[1])).div(d),b.mul(U[0]).sub(a.mul(V[0])).div(d)]
 const c=k.mul(-sign).div(2),t=z[0].sub(dot(l,p[0]))
 return {p,z,l,c,t}
}
export const height=(f,x)=>f.t.add(dot(f.l,x)).add(f.c.mul(norm2(x)))

// Minimum on an interval, squared distance F=A+[B]_+^2, A and B
// quadratic. Nonactive stationary points minimize A. All other
// candidates are roots of a cubic isolated by Bernstein subdivision.
function segment(f,p,z,x,y,depth){
 const v=minus(y,x),w=minus(x,p)
 const a=norm2(w),b=dot(w,v).mul(2),c=norm2(v)
 const h=z.sub(height(f,x))
 const j=dot(plus(f.l,scale(x,f.c.mul(2))),v).neg(),k=f.c.mul(c).neg()
 const F=t=>a.add(t.mul(b.add(c.mul(t)))).add(max(0,h.add(t.mul(j.add(k.mul(t))))).sq())
 if(c.eq(0))return pair(F(zero))
 let best=min(F(zero),F(one))
 const check=t=>{best=min(best,F(clamp(t)))}
 check(b.neg().div(c.mul(2)))
 const g0=b.add(h.mul(j).mul(2)),g1=c.mul(2).add(j.sq().mul(2)).add(h.mul(k).mul(4))
 const g2=j.mul(k).mul(6),g3=k.sq().mul(4)
 if(k.eq(0)){
    check(g0.neg().div(g1))
    return pair(best)
 }
 const initial=[g0,g0.add(g1.div(3)),g0.add(g1.mul(2).div(3)).add(g2.div(3)),g0.add(g1).add(g2).add(g3)]
 let unresolved=false
 function visit(C,l,r,d){
   if(C.every(a=>!a.lt(0))||C.every(a=>a.le(0)))return
   const t=mid(l,r)
   check(t)
   if(!d){unresolved=true;return}
   const a=mid(C[0],C[1]),b=mid(C[1],C[2]),c=mid(C[2],C[3])
   const u=mid(a,b),v=mid(b,c),w=mid(u,v)
   visit([C[0],a,u,w],l,t,d-1)
   visit([w,v,c,C[3]],t,r,d-1)
 }
 visit(initial,zero,one,depth)
 if(!unresolved)return pair(best)
 // F' is Lipschitz even where B changes sign. At a missed interior
 // minimizer F'=0. Its distance to the last midpoint is <= 2^(-depth-1).
 const M=max(c.mul(2),g1.abs().add(g2.abs().mul(2)).add(g3.abs().mul(3)))
 const err=M.div(8n*(4n**BigInt(depth)))
 return [max(0,best.sub(err)),best]
}

function horizontalRange(T,p){
 const largest=T.map(t=>norm2(minus(t,p))).reduce(max)
 const smallest=inside(T,p)?zero:T.map((t,i)=>{
    const e=minus(cyclic(T,i),t),v=minus(p,t)
    return norm2(minus(v,scale(e,clamp(dot(v,e).div(norm2(e))))))
 }).reduce(min)
 return [smallest,largest]
}
// Minimum on a triangle reduced to three sides and one line, or a
// radial interval. This works for both signs of the quadratic.
export function distance2(f,Q,depth=16){
 assert(Number.isInteger(depth)&&depth>=0&&depth<=60)
 const p=xy(Q),z=Q[2],T=f.p
 if(z.le(0))return pair(horizontalRange(T,p)[0].add(z.sq()))
 if(inside(T,p)&&z.le(height(f,p)))return pair(zero)
 const g=plus(f.l,scale(p,f.c.mul(2)))
 if(norm2(g).eq(0)){
   const [l,r]=horizontalRange(T,p)
   const d=z.sub(height(f,p))
   const F=t=>t.add(max(0,d.sub(f.c.mul(t))).sq())
   let best=min(F(l),F(r))
   if(zero.lt(f.c))best=min(best,F(clamp(d.sub(one.div(f.c.mul(2))).div(f.c),l,r)))
   return pair(best)
 }
 let ans=T.map((t,i)=>segment(f,p,z,t,cyclic(T,i),depth)).reduce(merge)
 // Clip p + t*g to the closed triangle using its three halfplanes.
 let l=null,r=null
 for(const [i,a] of T.entries()){
   const edge=minus(cyclic(T,i),a),d=cross(edge,minus(p,a)),s=cross(edge,g)
   if(s.eq(0)){if(d.lt(0))return ans;continue}
   const root=d.neg().div(s)
   if(zero.lt(s))l=l===null?root:max(l,root)
   else r=r===null?root:min(r,root)
 }
 assert(l!==null&&r!==null)
 if(l.le(r))ans=merge(ans,segment(f,p,z,plus(p,scale(g,l)),plus(p,scale(g,r)),depth))
 return ans
}
export function score(M,Q,depth=16){
 const p=Q.map(q)
 const out={}
 for(const face of M.T)out[face.id]={
   high:distance2(surface(face,M.k,1),p,depth),
   low:distance2(surface(face,M.k,-1),p,depth)}
 return out
}
export function sqrtBounds(x,digits=12){
 if(q(x[0]).eq(x[1])){
    const a=q(x[0]),s=sqrtUp(a,a.d)
    if(s.sq().eq(a))return [s,s]
 }
 const s=10n**BigInt(digits)
 const t=sqrtUp(q(x[0]),s)
 return [t.sq().eq(x[0])?t:t.sub(one.div(s)),sqrtUp(q(x[1]),s)]
}

// For each oriented chord keep the optimal cap value. Then optimize
// one exact circuit of the neighbours of the required interior point.
// No assumption about regular triangulations is used.
export function optimize(M,weights,maximize=true){
 const {n,V}=M
 const choose=(x,y)=>maximize?y.lt(x):x.lt(y)
 const inf=Object.values(weights).reduce(max).add(1)
 const val=(i,k,j)=>weights[key([i,k,j])]
 const C=seq(n).map(()=>Array(n)),S=seq(n).map(()=>Array(n))
 let capChoices=0,pathChoices=0
 for(let d=1;d<n;d++)for(let i=0;i<n;i++){
   const j=(i+d)%n
   if(ori(V[i],V[j],V[n]).le(0))continue
   let best=d===1?{w:inf}:null
   for(let t=1;t<d;t++){
     const k=(i+t)%n
     if(!val(i,k,j)||!C[i][k]||!C[k][j])continue
     const w=min(val(i,k,j),min(C[i][k].w,C[k][j].w))
     capChoices++
     if(!best||choose(w,best.w))best={w,k}
   }
   if(!best)continue
   C[i][j]=best
   if(val(i,j,n))S[i][j]=min(best.w,val(i,j,n))
 }
 let opt
 for(let root=0;root<n;root++){
   const best=[{w:inf}]
   for(let v=1;v<=n;v++)for(let h=0;h<v;h++){
     const edge=S[(root+h)%n][(root+v)%n]
     if(!edge||!best[h])continue
     pathChoices++
     const w=min(edge,best[h].w)
     if(!best[v]||choose(w,best[v].w))best[v]={w,h}
   }
   if(!best[n])continue
   if(!opt||choose(best[n].w,opt.w)){
     const cycle=[]
     for(let v=n;v>0;v=best[v].h)cycle.push((root+best[v].h)%n)
     opt={w:best[n].w,cycle:cycle.reverse()}
   }
 }
 if(!opt)return null
 const triangles=[]
 function writeCap(i,j){
   const k=C[i][j].k
   if(k===undefined)return
   triangles.push(key([i,k,j]));writeCap(i,k);writeCap(k,j)
 }
 for(const [h,i] of opt.cycle.entries()){
   const j=cyclic(opt.cycle,h)
   triangles.push(key([i,j,n]));writeCap(i,j)
 }
 assert.equal(triangles.length,n)
 assert(opt.w.eq(triangles.map(k=>weights[k]).reduce(min)))
 // A strict exclusion certificate: the remaining sectors do not
 // allow even one length-n traversal (not just a root-specific failure).
 let strict
 if(maximize){
   const arcs=seq(n).map(i=>seq(n).filter(j=>S[i][j]&&opt.w.lt(S[i][j])))
   const reach=seq(n).map(root=>{
     const seen=Array(n+1).fill(false);seen[0]=true
     for(let i=0;i<n;i++)if(seen[i]){
       const a=(root+i)%n
       for(const b of arcs[a]){
         const j=i+(b-a+n)%n
         if(j<=n)seen[j]=true
       }
     }
     assert(!seen[n])
     return seq(n).filter(i=>seen[i])
   })
   strict={arcs,reach}
 }
 return {...opt,triangles,strict,capChoices,pathChoices}
}
export function compareGap(A,B,t){
 // Compare sqrt(B)-sqrt(A) with t (nonnegative). Do not round a tie.
 assert(!t.lt(0))
 const v=B.sub(A).sub(t.sq())
 if(v.lt(0))return -1
 const s=v.sq().sub(t.sq().mul(A).mul(4))
 return s.lt(0)?-1:s.eq(0)?0:1
}
// Optional single, externally supplied edge membership. The caller must
// account for how the identity and the Boolean answer are communicated.
export function permits(M,tri,edge){
 if(!edge)return true
 const {a,b,present}=edge
 assert(Number.isInteger(a)&&Number.isInteger(b)&&0<=a&&a<b&&b<=M.n&&typeof present==='boolean')
 if(!present)return !(tri.includes(a)&&tri.includes(b))
 const diff=(u,v,i,j)=>ori(M.V[u],M.V[v],M.V[i]).mul(ori(M.V[u],M.V[v],M.V[j])).lt(0)
 return !tri.some((i,t)=>diff(a,b,i,cyclic(tri,t))&&diff(i,cyclic(tri,t),a,b))
}
export function range(M,Q,eps,depth=16,edge=null){
 const weights=Object.fromEntries(Object.entries(score(M,Q,depth)).filter(([id])=>permits(M,decodeKey(id),edge)))
 const run=(side,j,mode)=>optimize(M,Object.fromEntries(Object.entries(weights)
   .map(([k,v])=>[k,v[side][j]])),mode)
 const near=run('high',1,false),far=run('low',0,true),ceil=run('low',1,true)
 if(!near)return {status:'no-compatible-triangulation',edge}
 const floor=run('high',0,false).w
 if(!edge)assert(near.w.eq(Object.values(weights).map(w=>w.high[1]).reduce(min)))
 const a2=[floor,near.w],b2=[far.w,ceil.w],t=q(eps).mul(2)
 const pass=compareGap(a2[0],b2[1],t),fail=compareGap(a2[1],b2[0],t)
 const a=sqrtBounds(a2),b=sqrtBounds(b2)
 const status=pass<=0?'certified':fail>0?'impossible':'refine'
 const R=[max(0,b[0].sub(a[1]).div(2)),b[1].sub(a[0]).div(2)]
 // Symbolic midpoint of the outer interval; use the rational approximation
 // for a guaranteed answer only if the outward-rounded bound permits.
 const answer={leftSquared:a2[0],rightSquared:b2[1],roundedMid:mid(a[0],b[1]),
   roundedCertified:R[1].le(eps)}
 return {status,exactBoundary:pass===0&&fail===0,eps:q(eps),query:Q,command:M.command,depth,edge,
  a2,b2,a,b,radius:R,answer,
  near:{triangles:near.triangles,cycle:near.cycle},far:{triangles:far.triangles,cycle:far.cycle},
  exclusion:ceil.strict,counts:{faces:M.T.length,capChoices:ceil.capChoices,pathChoices:ceil.pathChoices},weights}
}
