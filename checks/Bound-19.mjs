// Only rational identities authorize an answer. Floating scores are never tests.
import {q,num,zero,one,assert,N,seq,integers,max,min,value,strictRootBound,baseline,norm,id,lipPoint,row,limit} from './Domain-19.mjs'
import {derivative,rim} from './Field-18.mjs'
const IJ=seq(81).map(i=>[Math.floor(i/9),i%9])
const m=i=>q(i*(i-1)).div(56)
const cache=new Map()
function patch(k){
 const key=String(k)
 if(!cache.has(key)){
  const v=IJ.map(([i,j])=>{
   const [,,z,a,b,d]=N.net[16-i][16-j].map(q)
   const g=one.sub(k).sq().mul(m(i)).add(m(j).sub(1).mul(one.sub(k.mul(i).div(4)).add(k.sq().mul(m(i)))))
   assert(zero.lt(d))
   return [z.sub(d.mul(10)),a,b,d,g]
  })
  const F=integers(v.flat()).slice(0,-1)
  cache.set(key,seq(5).map(i=>IJ.map((_,j)=>F[5*j+i])))
 }
 return cache.get(key)
}
export function fields(p,z,diff){
 const [Z,A,B,D,G]=patch(p.k),h=integers(z),n=h.at(-1)
 const R=Z.map((v,i)=>(diff?0n:v*n)+A[i]*h[0]+B[i]*h[1])
 p.modes.forEach(([i,j],t)=>{const r=9*(16-i)+16-j;R[r]+=D[r]*h[t+2]})
 return [R,D.map(t=>t*n),G.map(t=>t*n)]
}
function halves(c){
 const a=[],b=[]
 for(let i=8;i>=0;i--){
   a.push(c[0]<<BigInt(i));b.push(c[i]<<BigInt(i))
   if(i)c=c.slice(1).map((x,j)=>c[j]+x)
 }
 return [a,b.reverse()]
}
function split(A){
 const t=[[],[]]
 for(let i=0;i<9;i++)halves(A.slice(i*9,i*9+9)).forEach((v,k)=>t[k].push(...v))
 return t.flatMap(B=>{
   const C=[[],[]]
   for(let j=0;j<9;j++)halves(seq(9).map(i=>B[9*i+j])).forEach((z,h)=>{
     z.forEach((x,i)=>C[h][9*i+j]=x)
   })
   return C
 })
}
export function raw([R,D]){
 let j=0
 for(let i=1;i<81;i++)if(R[j]*D[i]<R[i]*D[j])j=i
 return q(R[j]).div(D[j])
}
// Optimize a common multiplier per box and vertex by moving between
// high-slope and low-slope envelope lines. A nonoptimal multiplier is safe.
function multiplier(R,D,G){
 let a=0n,b=1n
 for(let it=0;it<18;it++){
  let lo=-1,hi=-1,L,H
  for(let i=0;i<81;i++){
   const m=R[i]*b+G[i]*a
   if(G[i]<0n){
    if(lo===-1||L*D[i]<m*D[lo]){lo=i;L=m}
   }else if(hi===-1||H*D[i]<m*D[hi]){hi=i;H=m}
  }
  if(lo<0||L*D[hi]===H*D[lo]||(!a&&L*D[hi]<=H*D[lo]))break
  a=R[lo]*D[hi]-R[hi]*D[lo];b=G[hi]*D[lo]-G[lo]*D[hi]
  if(a<0n){a=0n;b=1n;break}
 }
 let c=R[0]*b+G[0]*a,d=D[0]*b
 for(let i=1;i<81;i++){
  const t=R[i]*b+G[i]*a
  if(t*d>c*D[i]*b){c=t;d=D[i]*b}
 }
 return [q(c).div(d),q(a).div(b)]
}
export function prove(p,z,cap,{diff=false,strict=false,depth=11,maxNodes=6000,record=false,plain=false}={}){
 const root=fields(p,z,diff),book=record?[]:undefined
 let count=0,discard=0,mixed=0,top=null,bad=null,used=0
 const fits=v=>strict?v.lt(cap):v.le(cap)
 function rec(F,path){
  count++
  const [R,D,G]=F
  if(G.every(v=>v<0n)){discard++;book?.push([path]);return true}
  // Corners belong to the retained square if G >= 0.
  for(const i of [0,8,72,80])if(G[i]>=0n&&(strict?R[i]*cap.d>=D[i]*cap.n:R[i]*cap.d>D[i]*cap.n)){
    let x=0,y=0
    for(const c of path){x=x*2+(c&1);y=y*2+(c>>1)}
    bad=[x+(i>=72?1:0),y+(i%9===8?1:0)].map(t=>q(-t).div(4*2**path.length))
    return false
  }
  const cross=G.some(x=>x<0n)
  let U=raw(F),L=zero
  if(!plain&&cross&&!fits(U)){[U,L]=multiplier(R,D,G)}
  if(fits(U)){
   if(cross)mixed++
   if(!L.eq(0))used++
   top=top===null?U:max(top,U)
   book?.push([path,L])
   return true
  }
  if(path.length>=depth||count>=maxNodes)return false
  const S=F.map(split)
  for(let i=0;i<4;i++)if(!rec(S.map(t=>t[i]),path+i))return false
  return true
 }
 const ok=rec(root,'')
 return {ok,bad,count,discard,mixed,used,U:ok?top:raw(root),book:ok?book:undefined}
}
const lipCache=new WeakMap()
export function bb(p,z,cap=limit,strict=false,force=false){
 if(!strictRootBound(z,cap,strict))return {bad:'outer',count:0}
 if(!force&&z.slice(2).every(d=>d.le(0)))return {ok:true,count:0,method:'base'}
 if(!force&&p.k.eq(0)&&derivative(p,cap).certified){
  const a=rim(p,z,cap,strict)
  if(a.bad)return {bad:lipPoint(p.k,a.bad),count:a.count}
  if(a.ok)return {ok:true,count:a.count,method:'rim'}
 }
 if(!force){
  if(!lipCache.has(p)){
   lipCache.set(p,[...seq(65)].sort((i,j)=>Math.abs(i-24)-Math.abs(j-24)).map(i=>{
    const f=row(p.modes,lipPoint(p.k,q(i).div(64)))
    return {...f,hh:integers([f.c,...f.a])}
   }))
  }
  const H=integers(z)
  for(const f of lipCache.get(p)){
   let x=f.hh[0]*H.at(-1)
   for(let j=0;j<z.length;j++)x+=H[j]*f.hh[j+1]
   const v=x*cap.d-cap.n*f.hh.at(-1)*H.at(-1)
   if(strict?v>=0n:v>0n)return {bad:f.uv,count:0}
  }
 }
 const t=prove(p,z,cap,{strict})
 return {...t,method:'tensor'}
}
// For a completed upper proof over the whole candidate set.
export function cover(p,V,cap=limit,opt={}){
 assert(V.length)
 const vertices=[]
 let U=null,nodes=0
 for(const z of V){
  assert(norm(z).le('36/625'))
  if(!strictRootBound(z,cap,opt.strict))return {ok:false,at:z,bad:'outer',nodes}
  const a=prove(p,z,cap,opt)
  nodes+=a.count
  if(!a.ok)return {ok:false,at:z,bad:a.bad,nodes}
  const u=max(a.U,baseline(z))
  U=U===null?u:max(u,U)
  vertices.push({z,...a})
 }
 return {ok:true,U,nodes,vertices}
}
