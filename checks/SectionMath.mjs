// Exact arithmetic; public configuration uses millimetres. No CAD reader.
import assert from 'node:assert/strict'
const gcd=(a,b)=>b?gcd(b,a%b):a<0n?-a:a
export class Q {
 constructor(n,d=1n){
   if(n instanceof Q)return n
   if(typeof n!=='bigint'){
     assert(/^-?\d+(\/\d+)?$/.test(String(n)))
     const t=String(n).split('/')
     d=BigInt(t[1]??1);n=BigInt(t[0])
   }
   assert(d!==0n)
   const k=gcd(n,d)*(d<0n?-1n:1n)
   this.n=n/k;this.d=d/k
 }
 add(b){b=q(b);return new Q(this.n*b.d+this.d*b.n,this.d*b.d)}
 neg(){return new Q(-this.n,this.d)}
 sub(b){return this.add(q(b).neg())}
 mul(b){b=q(b);return new Q(this.n*b.n,this.d*b.d)}
 div(b){b=q(b);return new Q(this.n*b.d,this.d*b.n)}
 abs(){return this.n<0n?this.neg():this}
 sq(){return this.mul(this)}
 lt(b){return this.sub(b).n<0n}
 le(b){return this.sub(b).n<=0n}
 eq(b){return this.sub(b).n===0n}
 toJSON(){return String(this)}
 toString(){return ''+this.n+(this.d===1n?'':'/'+this.d)}
 show(){return Number(this.n)/Number(this.d)}
}
export const q=x=>new Q(x)
export const plus=(a,b)=>q(a).add(b),min=(a,b)=>q(a).le(b)?q(a):q(b),max=(a,b)=>q(a).le(b)?q(b):q(a)
export const seq=n=>Array.from({length:n},(_,i)=>i)
export const dot=(r,x)=>r.map((a,i)=>q(a).mul(x[i])).reduce(plus)
export const rowNorm=r=>r.map(a=>q(a).abs()).reduce(plus)
export const infNorm=M=>M.map(rowNorm).reduce(max)
export const tensor=(X,Y)=>X.flatMap(a=>Y.map(b=>a.flatMap(x=>b.map(y=>q(x).mul(y)))))
export const sqrtUp=(a,den=1000000n)=>{
 assert(q(0).le(a))
 let l=0n,r=1n
 while(new Q(r,den).sq().lt(a))r*=2n
 while(l<r){const m=(l+r)/2n;if(new Q(m,den).sq().lt(a))l=m+1n;else r=m}
 return new Q(r,den)
}
// Quadratic B-spline rows by Cox-de Boor, strictly increasing simple knots.
// Only complete basis functions on the supplied window can vary.
export function row(T,t){
 let b=T.slice(1).map((z,i)=>q(+(!q(t).lt(T[i])&&q(t).lt(z))))
 for(let j=1;j<=2;j++)b=b.slice(1).map((_,i)=>
  q(t).sub(T[i]).div(q(T[i+j]).sub(T[i])).mul(b[i]).add(
  q(T[i+j+1]).sub(t).div(q(T[i+j+1]).sub(T[i+1])).mul(b[i+1])))
 return b
}
export function inverse(M){
 const n=M.length
 const A=M.map((r,i)=>r.map(q).concat(seq(n).map(j=>q(+(i===j)))))
 for(let i=0;i<n;i++){
   const k=A.findIndex((r,j)=>j>=i&&!r[i].eq(0))
   if(k<0)return null
   ;[A[k],A[i]]=[A[i],A[k]]
   A[i]=A[i].map(x=>x.div(A[i][i]))
   for(let j=0;j<n;j++)if(i!==j)A[j]=A[j].map((x,l)=>x.sub(A[i][l].mul(A[j][i])))
 }
 return A.map(r=>r.slice(n))
}
export function nullVector(M,n){
 const A=M.map(r=>r.map(q)),P=[]
 for(let i=0;i<n;i++){
  const j=P.length,k=A.findIndex((r,k)=>k>=j&&!r[i].eq(0))
  if(k<0)continue
  ;[A[k],A[j]]=[A[j],A[k]]
  A[j]=A[j].map(x=>x.div(A[j][i]))
  for(let l=0;l<A.length;l++)if(l!==j)A[l]=A[l].map((x,h)=>x.sub(A[j][h].mul(A[l][i])))
  P.push(i)
 }
 if(P.length===n)return null
 const j=seq(n).find(k=>!P.includes(k)),x=seq(n).map(k=>q(+(k===j)))
 P.forEach((k,i)=>x[k]=A[i][j].neg())
 const m=x.map(a=>a.abs()).reduce(max)
 return x.map(a=>a.div(m))
}
