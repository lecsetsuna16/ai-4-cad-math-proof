// Certified task transition for Geometry-13.json. Units: mm, command u in [0,1].
// Candidate generation uses floating point. Verification uses exact rationals
// and does not call the numerical solver. See Research-13.md, section 5.
import {q,min,max} from './SectionMath.mjs'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const read=f=>JSON.parse(readFileSync(f,'utf8').replace(/^\uFEFF/,''))
const d=read(new URL('Geometry-13.json',import.meta.url))
const k=q(d.kappa),eta=q(d.vertexError),r=q(d.epsilon).mul(2),one=q(1),zero=q(0)
const beta=q('2/25'),V=beta.add(k).add(eta).mul(2)
const dot=(v,w)=>v[0].mul(w[0]).add(v[1].mul(w[1]))
const scale=(a,v)=>v.map(x=>x.mul(a))
const add=(v,w)=>v.map((x,i)=>x.add(w[i]))
const sq=v=>dot(v,v)
const outer=r.mul(3).mul(k)
assert(outer.sq().lt(beta.sq().mul(2))&&k.mul(r).lt(1))
assert(V.sub(beta.mul(2).mul(one.sub(r))).le(r))
assert(r.eq('1/10')&&V.eq('51/250')&&k.eq('1/50'))
// The two plane slopes, 2 and 0, come from the visible shear.
// For 0 <= g <= 9/100 even the upper bound on G(0) is below V.
const lowG=q('9/100')
assert(beta.add(r.mul(k)).lt(lowG))
assert(r.sq().mul(beta.add(lowG).sq().add(beta.sq()).add(1)).lt(
  V.sub(k.mul(r.sq()).div(2)).sq()))
function verify(item){
 const u=q(item.u),g=one.sub(u).mul(2),t=q(item.t)
 assert(zero.le(u)&&u.le(1)&&t.sq().mul(2).le(r.sq()))
 function test(tau,entry){
   const w=entry.w.map(q),z=q(entry.z)
   assert(w.length===2&&zero.lt(z)&&sq(w).add(z.sq()).eq(r.sq()))
   const b=beta.mul(tau),a=[g.add(b).add(k.mul(t)),b.add(k.mul(t))]
   const v=dot(a,w).add(z).add(k.mul(sq(w)).div(2))
   const err=add(a,scale(k.sub(one.div(z)),w))
   const gap=sq(err).div(one.div(r).sub(k).mul(2))
   const l=t.sq().mul(k).mul(2).add(b.mul(t).mul(2)).add(v)
   return {lo:l,hi:l.add(gap),stationarityGap:gap.show()}
 }
 const rows=[test(-1,item.minus),test(1,item.plus)]
 const lo=min(...rows.map(x=>x.lo)),hi=max(...rows.map(x=>x.hi))
 const status=V.le(lo)?'sufficient':hi.lt(V)?'insufficient':'unknown'
 return {status,u:String(u),g:String(g),t:String(t),margin:[lo.sub(V).show(),hi.sub(V).show()],
   residuals:rows.map(x=>x.stationarityGap)}
}
function propose(u){
 const R=r.show(),K=k.show(),g=2*(1-u.show()),b=beta.show()
 function branch(t,sign){
   const x=g+sign*b+K*t,y=sign*b+K*t
   let a=0,c=0,z=R
   for(let i=0;i<16;i++){
     const i1=x+K*a,i2=y+K*c
     z=R/Math.hypot(i1,i2,1);a=i1*z;c=i2*z
   }
   return {a,c,z,val:2*sign*b*t+2*K*t*t+x*a+y*c+z+K*(a*a+c*c)/2}
 }
 let l=-R/Math.SQRT2,h=-l
 for(let i=0;i<60;i++){
   const t=(l+h)/2
   if(branch(t,1).val>=branch(t,-1).val)h=t
   else l=t
 }
 const rat=x=>q(Math.round(x*1e10)).div(10000000000)
 const t=rat((l+h)/2)
 function sphere(sign){
   const {a,c,z}=branch(t.show(),sign)
   const v=[rat(a/(R+z)),rat(c/(R+z))]
   const d=one.add(sq(v))
   return {w:scale(r.mul(2).div(d),v),z:r.mul(one.sub(sq(v))).div(d)}
 }
 return {u,t,minus:sphere(-1),plus:sphere(1)}
}
const [mode,file]=process.argv.slice(2)
const n=100000000
let list
if(mode==='--check'){
 list=read(file)
}else{
 let l=0,h=n
 while(h-l>1){
   const j=Math.floor((l+h)/2)
   const {status}=verify(propose(q(j).div(n)))
   assert.notEqual(status,'unknown')
   if(status==='sufficient')l=j
   else h=j
 }
 list=[l,h].map(j=>propose(q(j).div(n)))
}
assert.equal(list.length,2)
const checks=list.map(verify)
assert.deepEqual(checks.map(c=>c.status),['sufficient','insufficient'])
assert(q(list[1].u).sub(list[0].u).eq(one.div(n)))
if(mode==='--check')console.log(JSON.stringify({threshold:checks,verified:true},null,2))
else console.log(JSON.stringify(list,null,2))
