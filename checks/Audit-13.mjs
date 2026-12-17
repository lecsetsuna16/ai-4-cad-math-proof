// Independent exact re-evaluation of the restricted R11 and R12 claims.
// No external review data are needed. Lengths in mm. Node.js >=18.
import {q,min,max,plus,seq,infNorm,inverse,dot,tensor,rowNorm,sqrtUp} from './SectionMath.mjs'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const log=r=>console.log(JSON.stringify(r))
const eq=(a,b)=>assert(q(a).eq(b))
const val=x=>q(x).show()
// Test the old sign restriction, the shorter bound, and the blend.
// Widths are one for this algebra check. Translation of the entire box
// by a constant height does not change the calculations.
function knots(t){
 const U=[q(-1),...t.map(q),q(1)]
 const row=u=>[q(1),q(u),...t.map(v=>q(u).sub(v).abs())]
 const R=U.map(row),I=inverse(R),p=R.length
 const P=R.map((r,j)=>r.map((x,i)=>x.mul(I[i][j])))
 const r0=q(1).div(infNorm(I)),sigma=r0.div(3)
 const aligned=P.every(r=>r.every(z=>!z.lt(0)))
 assert.equal(aligned,t.length===0||(t.length===1&&q(t[0]).eq(0)))
 const results=U.map((u,j)=>{
   const width=rowNorm(R[j]),s=rowNorm(P[j])
   const loss=P[j].map(v=>max(0,v.neg())).reduce(plus)
   eq(P[j].reduce(plus),1);eq(s,loss.mul(2).add(1))
   assert(r0.mul(s).le(width))
   const privateStep=I.map(r=>r[j].mul(r0.div(2)))
   const s0=I.map(r=>r[j].mul(sigma))
   const lo=s0.map(z=>max(0,z.neg())),hi=s0.map(z=>q(1).sub(max(0,z)))
   const term=R[j].map((v,i)=>[v.mul(lo[i]),v.mul(hi[i])])
   const length=term.map(([a,b])=>a.sub(b).abs()).reduce(plus)
   eq(length,width.sub(s.mul(sigma)))
   const moved=R.map(r=>dot(r,privateStep))
   moved.forEach((a,k)=>eq(a,j===k?r0.div(2):0))
   // The knot and segment midpoints form a sample finite table.
   // At every non-target sample the hat is <= 1/2.
   for(const right of [false,true]){
     const base=R[j].map((v,i)=>v.lt(0)===right?q(0):q(1).sub(i===0?sigma:0))
     const a=dot(R[j],base)
     const trans=base.map((v,i)=>v.add(i===0?sigma:0))
     eq(dot(R[j],trans).sub(a),sigma)
     const t=q('1/1000')
     const blend=(a,b)=>a.map((u,i)=>u.mul(q(1).sub(t)).add(t.mul(b[i])))
     const x=blend(base,privateStep.map(z=>max(0,z.neg())))
     const y=blend(trans,privateStep.map(z=>max(0,z)))
     assert([...x,...y].every(v=>q(0).le(v)&&v.le(1)))
     for(const v of [...U,...U.slice(1).map((u,i)=>u.add(U[i]).div(2))]){
        const gap=dot(row(v),y).sub(dot(row(v),x)).abs()
        assert.equal(sigma.lt(gap),v.eq(u))
     }
   }
   return {s,shorter:length,full:width.sub(sigma)}
 })
 return {knots:t,aligned,P,results}
}
const examples=[[],[0],['1/2'],['-1/2','1/2'],['-4/5','-1/2',0,'1/2','9/10']]
for(const T of examples)log(knots(T))
// First reading converted to centre m1; target transcript m1=m2=40.
const k=q('17/32'),h=q('13/4'),eta=q('1/100'),sig=eta.mul(2)
const span=sig.add(q('8/5').mul(k.add(1))),z2=q(40).add(span.div(2))
eq(span,'247/100');assert(span.lt(h))
const coef=q(3).sub(k).div(k.add(1)),risk=coef.mul(eta)
eq(risk,'79/4900');assert(risk.lt('8/425'))
const da=q(1).sub(k).mul(sig).div(k.add(1)),db=sig.mul(-2).div(k.add(1))
const pairs=[1,-1].map(i=>[q(40).add(da.mul(i).div(2)),db.mul(i).div(2)])
const probes=[[k.neg(),q('333/8')],[q(1),z2]]
for(const [a,b] of pairs){
 assert(a.sub(40).abs().le('6/5')&&b.abs().le('4/5'))
 for(const [u,z] of probes){
  const center=a.add(b.mul(u))
  assert(center.le(z)&&z.sub(center).le(h))
  eq(h.sub(z.sub(center)).sub(h.sub(z).add(40)).abs(),eta)
 }
}
eq(da.abs().add(db.abs()),risk.mul(2))
log({case:'adaptive',span,z2,risk,pairs,exactRiskForThisPolicy:true})
// Evaluate quadratic B-splines by truncated powers. Rebuild the full 6x6
// inverse, without using a stored inverse matrix or an original decoder.
function basis(T,t){
 return seq(T.length-3).map(i=>{
   const v=T.slice(i,i+4).map(q)
   return v[3].sub(v[0]).mul(v.map((b,j)=>max(0,b.sub(t)).sq().div(
     v.reduce((a,c,k)=>j===k?a:a.mul(b.sub(c)),q(1)))).reduce(plus))
 })
}
const data=JSON.parse(readFileSync(new URL('Sections-12.json',import.meta.url),'utf8'))
const coords={base:[[44,64,84],['93/2','147/2']],moved:[[153,170,'757/4'],['261/4','345/4']]}
const m=q(2),A=q('1/4'),g=q('3/4'),tol=q('1/20')
for(const [name,[x,y]] of Object.entries(coords)){
 const {X,Y}=data.cases[name]
 const V=tensor(x.map(s=>basis(X,s)),y.map(s=>basis(Y,s)))
 const I=inverse(V),N=infNorm(I)
 const width=(T,k=1)=>T.slice(k).map((u,i)=>q(u).sub(T[i])).reduce(min)
 const G=sqrtUp(q(4).div(width(X).sq()).add(q(4).div(width(Y).sq())))
 const L=A.mul(G)
 function bound(g){
   const d2=m.sq().mul(g.sq().add(1))
   const e=V.map(v=>{
      const a=A.mul(rowNorm(v))
      const w=sqrtUp(d2.add(a.sq()).add(m.mul(2).mul(a))).add(eta)
      return m.mul(L).sq().add(a.sq()).add(w.mul(eta).mul(4)).div(m.mul(4))
   })
   return I.map(r=>dot(r.map(a=>a.abs()),e).add('1/2000')).reduce(max)
 }
 const raw=bound(g),flat=bound(q(0))
 const viaSlope=N.mul(eta.add(sqrtUp(L.sq().add(1)).sub(1).mul(m.add(A).add(sig)).div(2))).add('1/2000')
 assert(tol.lt(raw)&&flat.lt(tol)&&viaSlope.lt(tol))
 assert(flat.le(name==='base'?'4346/100000':'4718/100000'))
 const d=q('5/2'),budget=d.sq().sub(d.sub('1/1000').sq())
 const current=q('19/100'),t1=current.mul(m).mul(G).sq()
 const gap1=current.mul(2).div(N.mul(sqrtUp(g.add(L).sq().add(1))))
 if(name==='base')assert(t1.lt(budget)&&q('1/10').lt(gap1))
 // Sharpen derivative bounds and keep directional tilt in the square.
 const alpha=name==='base'?current:q('23/125')
 const lx=alpha.mul(4).div(width(X,2)),ly=alpha.mul(4).div(width(Y,2))
 const ell2=lx.sq().add(ly.sq()),c=q('17/20'),J=q(1).sub(c.mul(ell2).div(q(1).sub(c)))
 assert(q(0).lt(J))
 const loss=m.sq().mul(lx.sq().div(J.add(c.mul(g.sq()))).add(ly.sq().div(J)))
 const K=sqrtUp(q(1).add(g.add(sqrtUp(ell2)).sq()))
 const task=alpha.mul(2).div(K.mul(N))
 assert(loss.lt(budget)&&q('1/10').lt(task))
 log({case:name,N,G,tilted:val(raw.mul('5/6')),tiltedNoFactor:val(raw),flat:val(flat),
  flatExactBound:flat,flatViaSlope:val(viaSlope),pointsFlat:x.flatMap(a=>y.map(b=>[a,b,12])),
  lowerCheck:{originalAt019:{lossSq:val(t1),gap:val(gap1),enough:t1.le(budget)},
    directional:{alpha,lx,ly,lossSq:val(loss),budget,K,gap:val(task)}}})
}
log({status:'PASS'})
