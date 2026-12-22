// Independent reading of the homogeneous net. Direct Cox-de Boor basis.
import {q,min,max,seq} from './SectionMath.mjs'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const load=s=>JSON.parse(readFileSync(new URL(s,import.meta.url),'utf8'))
const net=load('Net-17.json')
export const zero=q(0),one=q(1)
export const Q=t=>{
  const p=String(t).split('.')
  return p.length===1?q(t):q(p.join('')).div(10n**BigInt(p[1].length))
}
const sum=a=>a.reduce((r,s)=>r.add(s),zero)
export const dot=(a,b)=>sum(a.map((x,i)=>x.mul(b[i])))
export function cox(t,K){
 const k=K.map(q);assert(q(-1).le(t)&&t.lt(1))
 let r=seq(k.length-1).map(i=>q(+(k[i].le(t)&&t.lt(k[i+1]))))
 for(let d=1;d<=8;d++){
   const part=(v,h)=>h.eq(0)?zero:v.div(h)
   r=r.slice(1).map((_,i)=>part(t.sub(k[i]).mul(r[i]),k[i+d].sub(k[i]))
      .add(part(k[i+d+1].sub(t).mul(r[i+1]),k[i+d+1].sub(k[i+1]))))
 }
 assert(sum(r).eq(1));return r
}
export function visible(x){
 const s=dot(x,x)
 return q('1/16').le(s)&&s.le('16/25')
}
const cache=new Map()
export function evaluate(mode,x,requireVisible=true){
 if(requireVisible)assert(visible(x))
 const key=JSON.stringify([mode,x])
 if(cache.has(key))return cache.get(key)
 const a=cox(x[0],net.knotsU),b=cox(x[1],net.knotsV)
 const C=seq(6).map(()=>zero)
 for(let i=0;i<33;i++)if(!a[i].eq(0))for(let j=0;j<33;j++)if(!b[j].eq(0)){
   const m=a[i].mul(b[j])
   net.net[i][j].forEach((v,t)=>C[t]=C[t].add(m.mul(v)))
 }
 const [X,Y,Z,A,B,D]=C
 assert(X.eq(x[0].mul(40).mul(D))&&Y.eq(x[1].mul(30).mul(D))&&one.le(D))
 const result={Z:Z.div(D),row:[A.div(D),B.div(D),...mode.map(([i,j])=>a[i].mul(b[j]).mul(net.net[i][j][5]).div(D))]}
 cache.set(key,result)
 return result
}
export function readZ(m,x,z,requireVisible=true){
 const r=evaluate(m,x,requireVisible)
 return r.Z.add(dot(r.row,z))
}
export function H(spec,x,z){
 return readZ(spec.sites,x,z)
}
export function checkWorld(spec,z){
 assert(z.length===spec.sites.length+2)
 assert(z[0].sq().add(z[1].sq()).le('36/625'))
 assert(z.slice(2).every(x=>x.abs().le(Q(spec.range))))
 assert(z.slice(2).filter(x=>!x.eq(0)).length<=(spec.atMost??spec.sites.length))
 if(spec.sourceSame)assert(z[2].eq(z[3]))
 if(spec.global)spec.global.forEach(([a,b],i)=>assert(Q(a).le(z[i])&&z[i].le(Q(b))))
 const trace=spec.history.map(([u,v,r,k])=>{
   const f=H(spec,[Q(u),Q(v)],z),y=Q(r)
   assert(f.sub(y).abs().le(k==='L'?'1/100':'1/200'))
   return {y,ideal:f}
 })
 return trace
}
export function determinant(A){
 if(A.length===1)return A[0][0]
 return sum(A[0].map((x,i)=>x.eq(0)?zero:x.mul(i%2?-1:1)
   .mul(determinant(A.slice(1).map(row=>row.filter((_,j)=>j!==i))))))
}
export const patch=net.net.slice(8,17).map(column=>column.slice(8,17).map(p=>p.map(q)))
