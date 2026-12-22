// Propose a regular angle frame, then verify the whole indistinguishable
// difference polygon over the reals by exact strip intersection.
import {read,local,conf,state,q,num,zero,one,sq,region,visible,at,m,add,times,dot} from './Shell-17.mjs'
import {choose,ring,design,next,gap} from './Ask-17.mjs'
import {strict as a} from 'node:assert'
import {pathToFileURL} from 'node:url'
export function frame(P,e,n){
 const probes=[],strips=[]
 for(let i=0;i<n;i++){
   const v=[Math.cos(i*Math.PI/n),Math.sin(i*Math.PI/n)].map(x=>q(Math.round(1e8*x)))
   const f=choose(P,v)
   probes.push(f.x);strips.push([f.row,e.mul(-2),e.mul(2)])
 }
 const poly=region(strips),d=P.B.sub(P.A)
 const worst=poly.far?.r2
 return {n,probes,worst,ok:!!worst&&worst.lt(d.sq()),delta:poly.far?.x}
}
function verify(doc){
 const proof={}
 for(const id of ['wide','hold','narrow']){
   const it=doc.cases[id],P=conf(doc,it),{K,floor}=ring(P)
   const gap=P.B.sub(P.A),L=num(doc.gauges.L.eta),H=num(doc.gauges.H.eta)
   a(gap.eq('21/1000')&&L.eq('1/100')&&H.eq('1/200'))
   const u=K.mul(gap).sq()
   // cos^2(pi/10)=(5+sqrt(5))/8 < 181/200.
   a(q(5).lt(q(181).mul(8).div(200)))
   a(q(5).lt(q(181).mul(8).div(200).sub(5).sq()))
   a(u.mul('181/200').le(L.sq().mul(4))) // no five L
   a(u.le(L.sq().add(H.sq()).mul(4)))  // cannot use a mixed pair
   const h=frame(P,H,2)
   a(h.ok)
   const blind=u.le(L.sq().mul(4))
   const fixed=blind?null:frame(P,L,6)
   if(!blind)a(fixed.ok)
   const adv=design(doc,it,'low')
   if(!blind){
     a(adv.lower===3&&adv.upper===3)
     a(adv.bar.sq().add(adv.sqErr).lt(P.B.sq()))
   }else a.equal(adv.decision,'impossible')
   const p=design(doc,it,'weighted')
   a(p.upper===p.lower&&p.upper===(blind?4:3))
   const eq=design(doc,it,'equal')
   a(eq.upper===2&&eq.lower===2)
   proof[id]={K,floor,A:P.A,B:P.B,blind,lowFrame:fixed,highFrame:h,
     upper:blind?null:{error2:adv.sqErr,bar:adv.bar},weighted:p.cost,
     fixedPrices:{low:blind?'infinity':6,equal:2,weighted:4}}
 }
 return proof
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const doc=read(local('Public-17.json'))
 const proofs=verify(doc)
 const responses={}
 for(const [id,item] of Object.entries(doc.cases)){
   const P=conf(doc,item),out=state(P)
   const plans=Object.fromEntries(Object.keys(doc.prices).map(t=>{
     const d=design(doc,item,t)
     return [t,{bounds:[d.lower,d.upper],rule:d.rule??d.decision,first:d.seq?.[0].x}]
   }))
   responses[id]={out,plans}
 }
 const w=conf(doc,doc.cases.wide)
 const d=at([q('2/5'),zero])
 const delta=q('210127/10000000')
 a(d.row[0].mul(delta).lt('1/50')&&q('1/50').lt(d.row[0].mul(delta).div(d.G)))
 // Slot: all designs violate at one of four corners but the pointwise
 // minimum of the two endpoint designs is below even the safe bound.
 const z=conf(doc,doc.cases.slot),x=q('6/25'),y=q('7/100')
 a(visible(z,[x,y])&&visible(z,[x,y.neg()]))
 a(z.bad.le(z.base.add(z.K.mul('527/625').mul('209/1000'))))
 a(q('21/100').sq().add(q('11/100').sq()).le(m.sq()))
 const small=y.div('8/25')
 a(q('21/100').mul(one.sub(small.sq().mul(2))).sub(q('11/100').mul('21/50')).lt('3/20'))
 a(q('21/50').sq().lt(small.sq().mul(one.sub(small.sq())).mul(4)))
 a.equal(responses.removed.out.status,'pass')
 a.equal(responses.clash.out.status,'contradiction')
 a.equal(responses.first.out.status,'both')
 a.equal(responses.second.out.status,'fail')
 a.equal(responses.rounded.out.status,'both')
 // The very same first report and equal noise are compatible with both.
 const f=at([q('1/2'),zero])
 for(const [a0,b0] of [['0.15','0'],['0.15','0.09']]){
   const r=f.nom.add(dot(f.row,[num(a0),num(b0)]))
   a(r.sub('107849/10000').abs().le('1/100'))
 }
 console.log(JSON.stringify({proofs,responses},null,2))
}
