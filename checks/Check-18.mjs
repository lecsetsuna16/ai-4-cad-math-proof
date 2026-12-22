// Regression fixtures and exact readback; separate from proposal code.
import assert from 'node:assert/strict'
import {q,zero,one,read,local,num,setup,valid,row,value,spec,arc,fail,pass,height,admits,error} from './Domain-18.mjs'
import {classify,proveQuestion} from './Judge-18.mjs'
import {prepare,menu,policy} from './Select-18.mjs'
import {derivative,rim,invisible,passWitness} from './Field-18.mjs'
import {mirror} from './Mirror-18.mjs'
import {checkWorld,H,evaluate,determinant,readZ,patch} from './Cox-18.mjs'
const d=read(local('Public-18.json')),cert=read(local('Proof-18.json')),choices=read(local('Choices-18.json'))
const truth=read(local('Sealed-18.json')).examples
const F=spec(d,'single'),T=spec(d,'double'),a=setup(F),b=setup(T)
const [A,B]=truth.single.map(z=>z.map(num)),[U,V,C]=truth.double.map(z=>z.map(num))
const result={}
const cmp=(S,x,z)=>{const y=H(S,x,z);assert(y.eq(height(row(S.sites,x),z)));return y}
for(const [k,S,p,z,w] of [['single',F,a,A,B],['double',T,b,U,V]]){
 const x=checkWorld(S,z),y=checkWorld(S,w)
 assert(x.slice(0,k==='single'?3:4).every((v,i)=>v.ideal.eq(y[i].ideal)))
 assert(passWitness(p,z))
 const uv=k==='single'?['-0.201','-0.151'].map(num):['-0.21','-0.136'].map(num)
 const l=cmp(S,uv,z),h=cmp(S,uv,w)
 assert(fail.add(10).lt(h)&&num('1/100').lt(h.sub(l)))
 assert.equal(num('1/50').lt(h.sub(l)),k==='single')
 result[k]={prior:x.map((r,i)=>[r.y,r.ideal,y[i].ideal]),uv,first:l,second:h,diff:h.sub(l)}
 const alt=cert[k].alternatives
 const g=alt.a.map(q),t=alt.z.map(q)
 checkWorld(S,g);checkWorld(S,t)
 assert(passWitness(p,g)&&fail.add(10).le(cmp(S,alt.uv.map(q),t)))
 assert(invisible(p,g,t,q(alt.bound)).certified)
 const menu0=menu(p)
 for(const test of Object.values(choices[k].trials)){
   const f=menu0[test.index]
   assert.deepEqual(test.uv,f.uv.map(String))
   assert.deepEqual(evaluate(S.sites,f.uv).row.map(String),f.a.map(String))
 }
}
const mat=T.history.map(([u,v])=>evaluate(T.sites,[num(u),num(v)]).row)
// Extra one-sided test at the supplied single-mode point. Rejecting
// one bad design does not certify this common reported value.
const A1=truth.single[2].map(num)
const W1={...F,history:[...F.history,['-0.201','-0.151','11.097','L']]}
checkWorld(W1,A);checkWorld(W1,A1)
assert(fail.add(10).le(H(F,arc(q('57/200')),A1)))
result.singleExtra={deltaBound:invisible(a,A,A1,num('0.019')),value:H(F,arc(q('57/200')),A1),
 thirdZ:H(F,[num('-0.201'),num('-0.151')],A1)}
assert(result.singleExtra.deltaBound.certified)
assert(mat[3][2].eq(mat[3][3])&&!mat[3][2].eq(0))
result.equalAtDiagonal=mat[3][2]
result.determinant=determinant([mat[0],mat[1],mat[3],mat[4]])
assert(!result.determinant.eq(0))
result.doubleBound=invisible(b,U,V,num('0.0175'))
assert(result.doubleBound.certified)
const outside=[num('-0.19'),num('-0.13')]
assert(!valid(outside))
result.cutGap=readZ(T.sites,outside,V,false).sub(readZ(T.sites,outside,U,false)).abs()
assert(q('1/50').lt(result.cutGap))
const lure=spec(d,'capCollision'),pt=lure.history.at(-1).slice(0,2).map(num)
checkWorld(lure,U);checkWorld(lure,C)
result.lure=[U,V,C].map(z=>cmp(T,pt,z))
assert(q('1/100').lt(result.lure[1].sub(result.lure[0])))
assert(result.lure[2].sub(result.lure[0]).lt('1/100'))
assert(fail.add(10).le(cmp(T,arc(q('49/200')),C)))
assert(cert.capCollision.state.status==='both')
assert(cert.double.repeat.certified&&cert.double.repeat.uv.map(q).every((c,i)=>c.eq(num(T.history[4][i]))))
assert(cert.freeLink.state.status==='both'&&cert.provedLink.state.status==='pass')
assert(cert.contradiction.state.status==='contradiction'&&cert.unpromised.state.status==='outside-promise')
assert(cert.boundary.state.status==='unresolved')
assert(cert.weak.state.status==='pass'&&cert.weak.noPromise.status==='both')
const W=spec(d,'weak'),h=setup(W)
result.weak=invisible(h,truth.weak[0].map(num),truth.weak[1].map(num),num('0.001'))
assert(result.weak.certified&&evaluate(W.sites,[num('-0.18'),num('-0.18')]).row[2].n!==0n)
const same=cert.twin.twin.common
const ts=spec(d,'twin')
for(const sign of [1,-1]){
 const z=[...same.a.slice(0,2).map(q),zero,zero,zero,zero]
 const anchor=sign===1?same.site:same.opposite
 z[2+ts.sites.findIndex(v=>v.join()===anchor.join())]=num(ts.range)
 const uv=arc(q(same.bad)).map(x=>x.mul(sign))
 checkWorld(ts,z);assert(fail.add(10).le(H(ts,uv,z)))
}
// Recheck the exposed one-sided H gate on the old fifth location.
const ctx=prepare(b),g=proveQuestion(b,ctx.poly,ctx.PV,b.history[4],'H')
assert(g.certified&&g.gate.eq(cert.double.repeat.gate))
result.fifth={gate:g.gate,cap:g.cap}
// With the very same double-mode history, the MPME proposal can
// separate U and V, yet this measured value still has opposite labels.
const mp=choices.double.trials.qr.uv.map(q),report=num('11.049748')
assert(num('0.010').lt(H(T,mp,U).sub(H(T,mp,V)).abs()))
const reg=classify({...b,history:[...b.history,{...row(T.sites,mp),instrument:'H',y:report,e:q('1/200')}]})
assert.equal(reg.status,'both')
const history=[...T.history,[...mp,report,'H']]
checkWorld({...T,history},reg.safe);checkWorld({...T,history},reg.bad.z)
assert(passWitness(b,reg.safe)&&fail.add(10).le(H(T,reg.bad.uv,reg.bad.z)))
result.mpme={mp,report,reg}
// Two separate trim controls, not extra history on wide. In the
// 0.35 case the active area is in a corner of the local square.
const small=num('0.021'),p0=num('0.35'),p1=num('0.36')
assert(q(2).lt(p1.mul(4).sq()))
assert(one.sub(small).sq().lt(p0.mul(4).sq().sub(1)))
const tiny=num('0.30').mul(patch[2][2][5]).mul(small.sq().mul(28).sq())
assert(tiny.lt('1/1000'))
const dir=[num('-0.249'),num('-0.249')]
assert(p0.sq().le(dir[0].sq().mul(2)))
const impact=evaluate([[10,10]],dir).row[2]
assert(zero.lt(impact))
const t=p0.sq().mul(4),d0=one.add(t)
const roof=num('1.25').div(d0).add(t.mul(4).mul('6/25').div(d0.sq())).add(tiny)
assert(roof.lt(pass))
result.thin={small,tiny,impact,roof}
console.log(JSON.stringify(result,null,2))
