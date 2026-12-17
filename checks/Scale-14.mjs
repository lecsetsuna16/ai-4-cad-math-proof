// Scaling example. Counts are combinatorial operation counts, not timings.
import {model,range} from './FineTerrain.mjs'
import {q,seq} from './SectionMath.mjs'
import assert from 'node:assert/strict'
const n=24
const data={
 boundary:seq(n).map(i=>[i-12,(i-12)**2,q(10).add(q((i*13)%9).div(20)),0]),
 inner:[0,'1/2',11,0],kappa:0,edit:[0,0,0]
}
let catalan=1n
for(let j=0;j<n-2;j++)catalan=catalan*BigInt(4*j+2)/BigInt(j+2)
const M=model(data),r=range(M,[0,1,'52/5'],'1/20')
assert(r.near.triangles.length===n&&r.far.triangles.length===n)
assert(r.a2[0].eq(r.a2[1])&&r.b2[0].eq(r.b2[1]))
console.log(JSON.stringify({n,triangulationsAtLeast:String(catalan),query:r.query,eps:r.eps,counts:r.counts,
 minSquared:r.a2[0],maxSquared:r.b2[1],status:r.status,radius:r.radius,
 near:r.near,far:r.far,strictExclusion:r.exclusion},null,2))
