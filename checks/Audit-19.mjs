// Cross-check prefix labels. All release prefixes are also tested using full
// two-dimensional bounds, bypassing the fast radial implication entirely.
import {read,local,input,init,condition,num,q,zero,one,ten,test,norm,value,height,inside,limit,pass,fail,assert,legal,lipPoint} from './Domain-19.mjs'
import {check} from './Judge-19.mjs'
import {cover,bb} from './Bound-19.mjs'
import {readZ} from './Cox-18.mjs'
import {createHash} from 'node:crypto'
import {readFileSync} from 'node:fs'
for(const [module,sha] of Object.entries({
 Plan:'B7F18A88C9B605269C6367EB5117069CF1EC3275E08A3108FD9765AF9C523FED',
 Bound:'62AECEF0D13C60660957C70C65E090CEE126B1FA0297C1DEA0E5F27464486F2D',
 Judge:'2690C7F4A511CB8781E6FABC694EF998B6839CDBFC165386619C32FC57E476F2',
 Domain:'4CBB3F6E6F73E8EDB2F595B903D5E6528E0DE5AE46B6865D461446431853C5C1'})){
 assert.equal(createHash('sha256').update(readFileSync(local(module+'-19.mjs'))).digest('hex').toUpperCase(),sha)
}
const D=read(local('Public-19.json')),R=read(local('Runs-19.json'))
const tally={raw:0,guard:0,addresses:0,checks:0,terminalVertices:0,unresolved:0}
const errors=[]
for(const [n,UV] of Object.entries(R.plans)){
 const p=input(D,n)
 const F=UV.map(u=>test(p,u.map(q)))
 assert.equal(F.length,32)
 tally.addresses+=F.length
 for(const r of R.rows.filter(r=>r.n===n)){
  const z=r.z.map(q),C0=init(p)
  assert(inside(C0,z))
  for(const f of C0.log)assert(readZ(p.modes,f.uv,z).sub(f.y).abs().le(f.e))
  const y=r.nm.map(x=>q(x).div(1000000))
  for(const [i,f] of F.entries()){
   const w=readZ(p.modes,f.uv,z)
   assert(w.sub(y[i]).abs().le(f.e)&&w.eq(height(f,z)));tally.checks++
  }
  assert.equal(!!r.guard,r.promise!=='gap')
  for(const k of ['raw','guard']){
   const h=r[k]
   if(!h)continue
   if(h.at(-1)[0]!=='pass')continue
   assert(r.label==='pass')
   let C=C0
   for(let i=0;i<h.length-1;i++)C=condition(C,F[i],y[i])
   const rr=check(C,k==='guard')
   assert(rr.status==='pass'&&inside(C,rr.good))
   tally[k]++;tally.terminalVertices+=C.V.length
   const b=cover(p,C.V,k==='guard'?fail:limit,{strict:k==='guard',depth:14})
   if(!b.ok){assert(!b.bad);tally.unresolved++;errors.push([n,k,z])}
  }
 }
}
assert.equal(R.rows.length,321)
assert.equal(R.excluded.length,1)
for(const g of R.excluded)assert(!inside(init(input(D,g.n)),g.z.map(q)))
// Exact boundary of a *new synthetic unit test*: T=1.10272 at a=0.1605, b=0.
// No local movement. This tests the non-strict endpoint, and guard consistency.
const toy={family:'R19-Z',unit:'mm',cases:{eq:{sites:[[10,12]],range:'0',global:[['0.1605','0.1605'],[0,0]],trim:'0.09'}}}
const E=init(input(toy,'eq'))
assert.equal(check(E).status,'pass')
assert.equal(check(E,true).status,'outside-promise')
const v=input(D,'deeper')
assert(!legal(v,[num('-0.18'),num('-0.175')]))
assert(legal(v,lipPoint(v.k,q('1/3'))))
assert.equal(check(init(input(D,'contradiction'))).status,'conflict')
console.log('PASS hashes, complete replies, release and boundary checks',tally)
if(errors.length)console.log('Additional tensor test unresolved in',errors.length,'paths',errors.slice(0,2))
