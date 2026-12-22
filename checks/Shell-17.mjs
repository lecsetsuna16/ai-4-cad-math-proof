// Only the declared rational, registered graph family is supported.
// All calculations involving truth, visibility, or status use rational numbers.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {q,min,max} from './SectionMath.mjs'
export {q,min,max}
export const local=n=>new URL(n,import.meta.url)
export const read=p=>JSON.parse(readFileSync(p,'utf8').replace(/^\uFEFF/,''))
export const num=s=>{
 const a=String(s).match(/^(-?\d+)\.(\d+)$/)
 return a?q(a[1]+a[2]).div(10n**BigInt(a[2].length)):q(s)
}
export const zero=q(0),one=q(1),m=q('6/25'),c=q('5/4'),k=q('1/4')
export const dot=(a,b)=>a[0].mul(b[0]).add(a[1].mul(b[1]))
export const sq=a=>dot(a,a),times=(a,b)=>a.map(x=>x.mul(b))
export const add=(a,b)=>a.map((x,i)=>x.add(b[i]))
export function conf(doc,item){
 assert(doc.family==='R17-shell-v1'&&doc.units==='mm'&&doc.frame.datumZ===10&&doc.frame.x==='40u'&&doc.frame.y==='30v')
 assert(doc.surface.degree.join()==='8,8'&&doc.surface.elements.join()==='-1,-1/4,0,1/4,1'&&doc.surface.internalMultiplicity===8)
 assert(doc.surface.weights==='(1+4*(u^2+v^2))^2'&&num(doc.accept.controlNormLimit).eq(m))
 const trim=doc.trims[item.trim],p=num(trim.inner),outer=num(trim.outer)
 const cut=trim.cut?.map(num)
 assert(zero.lt(p)&&p.lt(outer)&&outer.le(1))
 if(cut)assert(p.eq(k)&&cut[0].eq('17/50')&&cut[1].eq('7/100')&&sq(cut).lt(outer.sq()))
 const tau=num(doc.accept.limit),mu=num(doc.accept.margin)
 assert(zero.lt(mu))
 const band=tau.sub(mu),bad=tau.add(mu)
 const t=p.sq().mul(4),d=t.add(1),K=t.mul(4).div(d.sq()),base=c.div(d)
 const A=band.sub(base).div(K),B=bad.sub(base).div(K)
 return {p,outer,cut,tau,mu,band,bad,base,K,A,B,exact:!cut&&p.le(k),item}
}
export function visible(P,x){
 const r2=sq(x)
 return P.p.sq().le(r2)&&r2.le(P.outer.sq())&&(!P.cut||P.cut.some((t,i)=>t.le(x[i].abs())))
}
export function at(x){
 const [u,v]=x,r2=sq(x),d=r2.mul(4).add(1)
 const tail=t=>max(0,t.abs().sub(k)).sq()
 const G=one.sub(r2.sub(k).sq().mul(tail(u).add(tail(v).mul(2))).div(8))
 const row=times([u.sq().sub(v.sq()),u.mul(v).mul(2)],G.mul(16).div(d.sq()))
 return {x,nom:q(10).add(c.div(d)),row,G,weight:d.sq()}
}
export const height=(x,z)=>{const f=at(x);return f.nom.add(dot(f.row,z))}
export const inside=(rows,x)=>rows.every(([n,l,u])=>{
 const t=dot(n,x);return l.le(t)&&t.le(u)
})
export function build(P,obs=[]){
 const rows=[],data=[]
 for(const [i,k] of ['a','b'].entries())if(P.item[k]){
   const [l,u]=P.item[k].map(num)
   rows.push([i?[zero,one]:[one,zero],l,u])
 }
 for(const line of [...(P.item.obs??[]),...obs]){
   const [u,v,y,e]=line.map(num)
   if(!visible(P,[u,v])||e.lt(0))return {error:'invalid-probe'}
   const f=at([u,v]),r=y.sub(f.nom)
   rows.push([f.row,r.sub(e),r.add(e)])
   data.push({...f,y,e,r})
 }
 return {rows,data}
}
// Exact distance extrema of the unbounded strip intersection. Clipping
// by the physical disk is performed only after finding both extrema.
export function region(rows){
 const walls=rows.flatMap(([n,a,b])=>[[n,a],[n,b]])
 let near=null,far=null,rank2=false
 function take(x){
   if(!inside(rows,x))return
   const r2=sq(x)
   if(!near||r2.lt(near.r2))near={x,r2}
   if(!far||far.r2.lt(r2))far={x,r2}
 }
 take([zero,zero])
 for(let i=0;i<walls.length;i++){
   const [n,l]=walls[i]
   if(!sq(n).eq(0))take(times(n,l.div(sq(n))))
   for(let j=0;j<i;j++){
     const [v,u]=walls[j],d=n[0].mul(v[1]).sub(n[1].mul(v[0]))
     if(d.eq(0))continue
     rank2=true
     take([l.mul(v[1]).sub(u.mul(n[1])).div(d),n[0].mul(u).sub(v[0].mul(l)).div(d)])
   }
 }
 if(!near)return null
 const ray=rows.find(([a])=>!sq(a).eq(0))?.[0]??[one,zero]
 return {near,far:rank2?far:null,escape:rank2?null:[ray[1].neg(),ray[0]]}
}
// Partition the coefficient plane by the normal cones of the visible
// circle arc. Extra slab endpoints +/-2 never bind on the physical disk.
function slotState(P,rows){
 const c=q('527/625'),s=q('336/625'),two=q(2)
 let pass=false,fail=false
 const sectors=[]
 function exists(rr){
   const z=region(rr)
   return !!z&&z.near.r2.le(m.sq())
 }
 for(const j of [1,-1]){
    const cut=[s.neg(),c.mul(j)]
    const rr=region([...rows,[cut,zero,two]])
    let ok=false,no=false
    if(rr&&rr.near.r2.le(m.sq())){
       ok=zero.le(P.A)&&rr.near.r2.le(P.A.sq())
       no=P.B.le(0)||P.B.sq().le(rr.far?min(m.sq(),rr.far.r2):m.sq())
    }
    sectors.push({kind:'round',j,pass:ok,fail:no})
    pass||=ok;fail||=no
    const wedge=[...rows,[[zero,q(j)],zero,two],[cut,two.neg(),zero]]
    const row=[c,s.mul(j)]
    ok=exists([...wedge,[row,two.neg(),P.A]])
    no=exists([...wedge,[row,P.B,two]])
    sectors.push({kind:'corner',j,pass:ok,fail:no})
    pass||=ok;fail||=no
 }
 return {status:pass?(fail?'both':'pass'):(fail?'fail':'outside-promise'),sectors}
}
export function state(P,obs=[]){
 const data=build(P,obs)
 if(data.error)return {status:data.error}
 const R=region(data.rows)
 if(!R||m.sq().lt(R.near.r2))return {status:'contradiction'}
 const lo=R.near.r2,hi=R.far?min(m.sq(),R.far.r2):m.sq()
 const result={lo,hi,near:R.near.x,far:R.far?.x,escape:R.escape,
   clippedFar:!R.far||m.sq().lt(R.far.r2)}
 // A sufficient outer bound valid even when part of the inner circle is cut off.
 if(!P.A.lt(0)&&hi.le(P.A.sq()))return {status:'pass',...result}
 if(!P.exact){
   if(P.cut)return {...slotState(P,data.rows),...result}
   return {status:'unresolved',...result}
 }
 const pass=!P.A.lt(0)&&lo.le(P.A.sq())
 const fail=P.B.le(0)||P.B.sq().le(hi)
 return {status:pass?(fail?'both':'pass'):(fail?'fail':'outside-promise'),...result}
}
export function label(P,z){
 assert(sq(z).le(m.sq()))
 return state({...P,item:{a:[z[0],z[0]],b:[z[1],z[1]]}}).status
}
