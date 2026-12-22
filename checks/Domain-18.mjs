// Exact public data, not a fitted mesh. Local motion is Euclidean Z.
import assert from 'node:assert/strict'
import {q,min,max,seq} from './SectionMath.mjs'
import {read,local,num,one,zero,at,visible,conf} from './Shell-17.mjs'
export {q,min,max,seq,read,local,num,one,zero,assert}
export const doc=read(local('Public-17.json')),N=read(local('Net-17.json'))
assert(N.degree.join()==='8,8'&&N.net.length===33)
export const P=conf(doc,doc.cases.wide)
export const pass=num('1.096'),fail=num('1.10944'),limit=num('1.10272')
export const ten=q(10),r=q('1/4')
export const error=id=>num(doc.gauges[id].eta)
export const charge=id=>doc.prices.weighted[id]
export const ch=[1,8,28,56,70,56,28,8,1]
export const pow=(x,n)=>n?pow(x,n-1).mul(x):one
export const w=([i,j])=>q(N.net[i][j][5])
export const dot=(a,b)=>a.reduce((v,c,i)=>v.add(c.mul(b[i])),zero)
export const norm=x=>x[0].sq().add(x[1].sq())
export const valid=x=>visible(P,x)
export const arc=t=>{const d=t.sq().add(1);return [t.sq().sub(1).mul(r).div(d),t.mul(-2).mul(r).div(d)]}
export const id=x=>x.map(String).join(',')
export const basis=(i,x)=>x.lt(-1)||zero.lt(x)?zero:
  pow(x.neg(),16-i).mul(pow(one.add(x),i-8)).mul(ch[i-8])
export function row(modes,uv){
 const f=at(uv),x=uv[0].mul(4),y=uv[1].mul(4)
 const a=[...f.row,...modes.map(z=>basis(z[0],x).mul(basis(z[1],y)).mul(w(z)).div(f.weight))]
 return {uv,c:f.nom.sub(10),a}
}
export const value=(f,z)=>f.c.add(dot(f.a,z))
export const height=(f,z)=>value(f,z).add(ten)
export function setup(input){
 const modes=input.sites
 assert(modes.length&&new Set(modes.map(p=>p.join(','))).size===modes.length)
 // Both directions strictly interior to the same central negative span.
 for(const p of modes)assert(p.length===2&&p.every(i=>Number.isInteger(i)&&9<=i&&i<=15))
 const n=modes.length+2
 const bounds=[...(input.global??[['-0.24','0.24'],['-0.24','0.24']]),...modes.map(()=>[num(input.range).neg(),num(input.range)])].map(x=>x.map(num))
 assert(bounds.length===n&&bounds.every(([a,b])=>a.le(b)))
 const history=input.history.map(([u,v,y,instrument])=>{
   const uv=[u,v].map(num);assert(valid(uv),'history outside retained surface')
   return {...row(modes,uv),y:num(y),instrument,e:error(instrument)}
 })
 const sparse=input.atMost??modes.length
 assert(Number.isInteger(sparse)&&0<=sparse&&sparse<=modes.length)
 const comb=[]
 function go(i,z){
   if(z.length===sparse){comb.push(z);return}
   for(let j=i;j<=modes.length-sparse+z.length;j++)go(j+1,z.concat(j))
 }
 go(0,[])
 if(input.sourceSame)assert(modes.length===2&&sparse===2)
 return {modes,n,history,bounds,comb,range:num(input.range),sparse,sourceSame:!!input.sourceSame}
}
export function admits(p,z){
 return z.length===p.n&&norm(z).le('36/625')&&(!p.sourceSame||z[2].eq(z[3]))&&
 z.every((x,i)=>p.bounds[i][0].le(x)&&x.le(p.bounds[i][1]))&&
 z.slice(2).filter(x=>!x.eq(0)).length<=p.sparse&&
 p.history.every(f=>height(f,z).sub(f.y).abs().le(f.e))
}
export function spec(d,name){
 assert(d.model==='R17-wide+localZ'&&d.unit==='mm'&&d.indexOrigin===0)
 const x=d.cases[name]
 assert(x&&Number.isInteger(x.take)&&x.take>=0&&x.take<=d.observations.length)
 return {...x,history:[...d.observations.slice(0,x.take),...(x.extra??[])]}
}
