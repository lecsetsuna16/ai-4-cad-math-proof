// Separate audits of the slot, price certificates, boundary cases and
// the full-history paths. Arithmetic is rational except for the explicitly
// marked finite comparison against an independent slot support evaluator.
import {strict as a} from 'node:assert'
import {read,local,q,num,conf,state,label,sq,zero,one,max,min,at,visible,height} from './Shell-17.mjs'
import {table,certify} from './Arc-17.mjs'
import {design,next} from './Ask-17.mjs'
const d=read(local('Public-17.json')),P=id=>conf(d,d.cases[id])
const t=table()
let last=zero
for(const item of t){
 a(item.l.eq(last)&&last.lt(item.h))
 a(certify(last,item.h,item.n).eq(item.margin)&&num('0.020011').lt(item.margin))
 last=item.h
}
a(last.eq('3/20'))


a(num('0.13').sq().lt(num('0.171').sq().sub(num('0.11').sq())))

a(num('0.020').lt(num('0.020001').mul('999999/1000000')))
a(num('0.020001').add(num('0.00002').mul('12/25')).lt('20011/1000000'))
for(const [id,status] of Object.entries({slot:'fail',removed:'pass',emptyCenter:'both',masked:'invalid-probe',clash:'contradiction',
  first:'both',tie:'both',second:'fail',rounded:'both',void:'outside-promise',
  sameUnderWide:'fail',sameUnderRemoved:'pass',slotPartial:'both'})){
 a.equal(state(P(id)).status,status,id)
}
// A p>1/4 trim outside the exact annulus theorem. Give no false
// answer when the current outer bound leaves the question open.
const extra=structuredClone(d)
extra.trims.wide.inner='0.27'
a.equal(state(conf(extra,extra.cases.wide)).status,'unresolved')
for(const id of ['first','rounded','arc']){
 const opt=design(d,d.cases[id],'weighted')
 a(opt.lower===2&&opt.upper===2)
}
const tests=[
 ['first',['0.15','0']],['first',['0.15','0.09']],['rounded',['0.15','0.09']],
 ['arc',['0','0.15']],['arc',['0.08','0.16']],['arc',['-0.08','-0.15']],
 ['slotPartial',['0.22','0']],['slotPartial',['0.06','0.06']]]
let replayed=0
for(const [id,controls] of tests){
 const z=controls.map(num),p=P(id),plan=design(d,d.cases[id],'weighted')
 for(const [u,v,y,e] of (p.item.obs??[]).map(row=>row.map(num)))
   a(height([u,v],z).sub(y).abs().le(e))
 const truth=label(p,z)
 if(truth==='outside-promise')continue
 for(let mask=0;mask<2**plan.ids.length;mask++){
   const hist=[]
   let out
   for(;;){
     out=next(plan,hist)
     if(out.decision!=='measure')break
     const v=out.next
     a(visible(p,v.uv))
     hist.push(height(v.uv,z).add(v.eta_mm.mul((mask>>hist.length)&1?1:-1)))
   }
   a.equal(out.decision,truth)
   replayed++
 }
}
// Finite spot check. Formula for slot support is evaluated independently.
let checked=0
for(let i=-22;i<=22;i+=4)for(let j=-11;j<=11;j+=4){
 if(i*i+j*j>576)continue
 const z=[q(i).div(100),q(j).div(100)]
 const m=Math.hypot(i,j),v=(i<=.8432*m?m:.8432*i+.5376*Math.abs(j))/100
 const expected=v<=.15+1e-11?'pass':v>=.171-1e-11?'fail':'outside-promise'
 a.equal(label(P('slot'),z),expected);checked++
}
const sweep=read(local('Survey-17.json'))
for(const {summary,cases} of sweep){
 a.equal(cases.length,176)
 for(const r of cases){
   a(r.lo<=r.hi&&r.hi<=summary.base)
   for(const x of r.probes)a(visible(P('wide'),x.map(num)))
 }
}
console.error('PASS',t.length,'continuous cells,',replayed,'histories,',checked,'slot checks')
console.log(JSON.stringify(t,null,2))
