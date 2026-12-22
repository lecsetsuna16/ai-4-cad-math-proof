// Exact polynomial sign tests. Boolean false means not certified, never
// by itself a counterexample. Dyadic splits preserve signs by scaling.
import {q,num,one,zero,ch,w,seq,r,pass,fail,norm,assert} from './Domain-18.mjs'
import {integers} from './Poly-18.mjs'
const comb=[ [1n] ]
for(let i=1;i<=32;i++)comb[i]=seq(i+1).map(j=>(comb[i-1][j-1]??0n)+(comb[i-1][j]??0n))
const power=(i,k)=>q(comb[i][k]??0n).div(comb[8][k])
const m2=seq(9).map(i=>power(i,2)),m4=seq(9).map(i=>power(i,4))
const ij=seq(81).map(k=>[Math.floor(k/9),k%9])
const radius4=(i,j)=>m4[i].add(m4[j]).add(m2[i].mul(m2[j]).mul(2))
function halves(c){
 const n=c.length-1,a=[],b=[]
 for(let level=n;level>=0;level--){
   a.push(c[0]<<BigInt(level));b.push(c[level]<<BigInt(level))
   if(level)c=c.slice(1).map((x,i)=>c[i]+x)
 }
 return [a,b.reverse()]
}
function split(A){
 const t=[[],[]]
 for(let i=0;i<9;i++)halves(A.slice(i*9,i*9+9)).forEach((z,k)=>t[k].push(...z))
 return t.flatMap(B=>{
   const C=[[],[]]
   for(let j=0;j<9;j++)halves(seq(9).map(i=>B[9*i+j])).forEach((z,h)=>{
     z.forEach((x,i)=>C[h][9*i+j]=x)
   })
   return C
 })
}
function tensor(fields,ok,depth=13){
 const all=integers(fields.flat()).slice(0,-1)
 const start=fields.map((_,j)=>all.slice(81*j,81*(j+1)))
 let cells=0,trim=0,peak=0
 function visit(C,x,y,n,k){
   cells++;peak=Math.max(peak,k)
   if(cells>50000)return false
   if((x+1)**2+(y+1)**2<n*n){trim++;return true}
   if(ok(C))return true
   if(!k&&depth===0||k>=depth)return false
   const S=C.map(split)
   // split in y, then x. child index is 2*ybit+xbit
   return seq(4).every(j=>visit(S.map(u=>u[j]),2*x+j%2,2*y+(j>>1),2*n,k+1))
 }
 const certified=visit(start,0,0,1,0)
 return {certified,cells,trim,peak}
}
const cache=new Map()
// At most k active sites. On each subdivided patch bound the printed
// derivative by the sum of the k largest signed-box contributions.
export function derivative(p,level=fail){
 const key=JSON.stringify([p.modes,p.range,p.sparse,level])
 if(cache.has(key))return cache.get(key)
 const fields=[ij.map(([i,j])=>level.mul(2).sub('5/2').sub(level.mul(radius4(i,j)).div(8)))]
 for(const site of p.modes){
   const a=16-site[0],b=16-site[1],scale=w(site).mul(p.range)
   fields.push(ij.map(([i,j])=>scale.mul(
     (i===a&&j===b?a+b-2:0)-(i===a+1&&j===b?a+1:0)-(i===a&&j===b+1?b+1:0))))
 }
 const result=tensor(fields,([A,...B])=>A.every((c,i)=>{
   if(c>=0n)return false
   const v=B.map(d=>d[i]<0n?-d[i]:d[i])
   if(p.sparse<v.length)v.sort((x,y)=>x<y?1:x>y?-1:0)
   for(let j=0;j<p.sparse;j++)c+=v[j]
   return c<0n
 }))
 cache.set(key,result)
 return result
}
// Bound the absolute difference over retained surface; no local motion
// outside this span, where global gain is <=1. Test closed endpoints.
export function invisible(p,a,b,cap){
 const dz=a.map((x,i)=>x.sub(b[i]))
 if(cap.sq().lt(norm(dz)))return {certified:false}
 const f=ij.map(([i,j])=>{
    let v=dz[0].mul(m2[i].sub(m2[j])).add(dz[1].mul(i*j).div(32))
    p.modes.forEach((s,h)=>{if(i===16-s[0]&&j===16-s[1])v=v.add(dz[h+2].mul(w(s)))})
    return v
 })
 const W=ij.map(([i,j])=>one.add(m2[i].add(m2[j]).div(2)).add(radius4(i,j).div(16)).mul(cap))
 return tensor([f,W],([a,b])=>a.every((c,i)=>c<=b[i]&&-c<=b[i]))
}
function mult(a,b){
 let x=Array(a.length+b.length-1).fill(0n)
 a.forEach((f,i)=>b.forEach((g,j)=>x[i+j]+=f*g))
 return x
}
function exp(a,n){let x=[1n];while(n-->0)x=mult(x,a);return x}
const den=[1n,0n,1n],Den=exp(den,16),D14=exp(den,14)
const gl1=mult(D14,[1n,0n,-6n,0n,1n]), gl2=mult(D14,[0n,4n,0n,-4n])
// For x=(1-t^2)/(1+t^2), y=2t/(1+t^2) the full numerator
// over (1+t^2)^16 is a degree <=32 univariate polynomial.
function modePower(site){
 const i=16-site[0],j=16-site[1]
 const m=BigInt(ch[i]*ch[j])<<BigInt(8-i+j)
 return mult(Array(2*(8-i)+j).fill(0n).concat(m),
   mult(exp([1n,-1n],i+16-2*j),exp([1n,1n],i)))
}
const convert=C=>seq(33).map(i=>{
 let s=0n
 for(let j=0;j<=i;j++)s+=(C[j]??0n)*comb[i][j]*(fact/comb[32][j])
 return s
})
const fact=comb[32].reduce((x,y)=>x*y,1n)
const tab=new Map()
export function rimNet(p,z,level){
 const key=JSON.stringify(p.modes)
 if(!tab.has(key))tab.set(key,[Den,gl1,gl2,...p.modes.map(modePower)].map(convert))
 const M=tab.get(key)
 const coeff=integers([one.sub(level).mul('25/16'),z[0],z[1],...p.modes.map((v,i)=>w(v).mul(z[i+2]))])
 return seq(33).map(i=>M.reduce((s,m,j)=>s+m[i]*coeff[j],0n))
}
export function rim(p,z,level=fail,strict=true){
 const test=strict?c=>c<0n:c=>c<=0n
 let count=0
 function rec(A,i,n){
   count++
   if(A.every(test))return {ok:true}
   if(!test(A[0]))return {bad:q(i).div(n)}
   if(!test(A.at(-1)))return {bad:q(i+1).div(n)}
   if(n>=2**24||count>2000)return {unknown:true}
   const [a,b]=halves(A)
   if(!test(b[0]))return {bad:q(2*i+1).div(2*n)}
   const l=rec(a,2*i,2*n)
   if(l.bad)return l
   const h=rec(b,2*i+1,2*n)
   return h.bad?h:l.ok&&h.ok?{ok:true}:{unknown:true}
 }
 const res=rec(rimNet(p,z,level),0,1)
 return {...res,count}
}
export function passWitness(p,z){
 if(!norm(z).le('9/400'))return false
 if(z.slice(2).every(x=>x.le(0)))return true
 return derivative(p,pass).certified&&!!rim(p,z,pass,false).ok
}
export function upper(p,vertices,level=fail){
 assert(vertices.length)
 let tests=0
 const bound=level.sub(1).mul('25/16').sq()
 if(vertices.some(x=>bound.le(norm(x))))return {result:'outside-rim-check'}
 if(!derivative(p,level).certified)return {result:'uncertified-transport'}
 let unknown=false
 for(const z of vertices){
   const r=rim(p,z,level,true)
   tests+=r.count
   if(r.bad)return {result:'counterexample',z,t:r.bad,tests}
   if(!r.ok)unknown=true
 }
 return {result:unknown?'unresolved':'bounded',tests}
}
