// Exact convex clipping of low-dimensional branches with rational vertices.
// A point is [homogeneous numerator...,positive denominator] with facet mask I.
import {q,seq,id,ten,assert} from './Domain-18.mjs'
const abs=a=>a<0n?-a:a
const gcd=(x,y)=>{x=abs(x);y=abs(y);while(y){const v=x%y;x=y;y=v}return x}
export function integers(z){
 const D=z.reduce((d,x)=>d/gcd(d,x.d)*x.d,1n)
 return [...z.map(x=>x.n*(D/x.d)),D]
}
function vertex(H,I){
 const d=H.reduce(gcd,0n)
 if(d>1n)H=H.map(x=>x/d)
 const D=H.at(-1)
 assert(D>0n)
 return {H,I,z:H.slice(0,-1).map(v=>q(v).div(D))}
}
export function box(bounds){
 let z=[{v:[],mask:0n}],k=0n
 for(const [a,b] of bounds){
   z=z.flatMap(({v,mask})=>a.eq(b)?[{v:[...v,a],mask:mask|(3n<<k)}]:
   [{v:[...v,a],mask:mask|(1n<<k)},{v:[...v,b],mask:mask|(2n<<k)}])
   k+=2n
 }
 return {V:z.map(({v,mask})=>vertex(integers(v),mask)),k}
}
// In a bounded polytope two distinct vertices share an edge iff no
// third vertex contains all their common active facets.
export function edges({V}){
 const out=[]
 for(let i=0;i<V.length;i++)for(let j=0;j<i;j++)if(adj(V,i,j))out.push([i,j])
 return out
}
function adj(V,i,j){
 const I=V[i].I&V[j].I
 return !V.some((w,t)=>t!==i&&t!==j&&(w.I&I)===I)
}
export function cut({V,k},a,b){
 const L=integers([...a,b.neg()]).slice(0,-1)
 const S=V.map(({H})=>L.reduce((v,x,i)=>v+x*H[i],0n))
 const flag=1n<<k
 const out=[]
 for(let i=0;i<V.length;i++){
   if(S[i]<=0n)out.push(S[i]===0n?{...V[i],I:V[i].I|flag}:V[i])
   if(S[i]<0n)for(let j=0;j<V.length;j++)if(S[j]>0n&&adj(V,i,j)){
     const H=V[i].H.map((x,t)=>x*S[j]-S[i]*V[j].H[t])
     out.push(vertex(H,(V[i].I&V[j].I)|flag))
   }
 }
 return {V:out,k:k+1n}
}
export const impose=(poly,f,level)=>cut(poly,f.a,level.sub(f.c))
export function polytopes(p){
 const out=[]
 for(const allowed of p.comb){
   let b=box(p.bounds.map((x,i)=>i>=2&&!allowed.includes(i-2)?[q(0),q(0)]:x))
   if(p.sourceSame){
     b=cut(b,[0,0,1,-1].map(q),q(0))
     b=cut(b,[0,0,-1,1].map(q),q(0))
   }
   for(const f of p.history){
     b=impose(b,f,f.y.sub(ten).add(f.e))
     b=cut(b,f.a.map(x=>x.neg()),f.c.add(ten).add(f.e).sub(f.y))
   }
   if(b.V.length)out.push(b)
 }
 return out
}
export const points=polys=>[...new Map(polys.flatMap(b=>b.V.map(v=>[id(v.z),v.z]))).values()]
