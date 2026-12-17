// Node >=18. This file has no access to a source mesh, hidden height or
// chosen triangulation. Edit coefficients and data constraints are public.
import {q} from './SectionMath.mjs'
import {model,range} from './FineTerrain.mjs'
import {pyramid} from './Pyramid14.mjs'
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
const read=url=>JSON.parse(readFileSync(url,'utf8').replace(/^\uFEFF/,''))
const cases=read(new URL('Cases-14.json',import.meta.url))
function parse(s){
 const a=String(s).match(/^(-?\d+)\.(\d+)$/)
 return a?q(a[1]+a[2]).div(10n**BigInt(a[2].length)):q(s)
}
const out=x=>process.stdout.write(JSON.stringify(x,null,2)+'\n')
const [cmd,...args]=process.argv.slice(2)
const Q=[0,0,'256/25'],Q2=['-1/4','-1/4','21/2'],W=['-1/7','3/7','74/7']
function solve(d,pt,u=0,e=d.epsilon,depth=20,edge=null){
 return range(model(d,u),pt,e,depth,edge)
}
const get=name=>name?.startsWith('@')?read(name.slice(1)):cases[name]
const edge=(a,b,present)=>({a,b,present})
if(cmd==='--query'){
 const [name,u,x,y,z,eps,depth,mask]=args
 const d=get(name)
 let restriction=null
 if(mask!=null){
   const [a,b,outcome]=mask.split(':').map(Number)
   assert(outcome===1||outcome===0)
   restriction=edge(a,b,!!outcome)
 }
 out(solve(d,[x,y,z].map(parse),parse(u),parse(eps??d.epsilon),Number(depth??20),restriction))
}else if(cmd==='--pyramid'){
 out(pyramid(model(get(args[0]))))
}else{
 assert(cmd==null)
 const {regression:R,bent:B,hex:H}=cases
 const record={
  regression:solve(R,Q),closedTie:solve(R,Q,0,'1/25'),worst:solve(R,W),pyramid:pyramid(model(R)),
  start:solve(B,Q),middle:solve(B,Q,'1/2'),edited:solve(B,Q,1),
  yes:solve(B,Q,1,B.epsilon,20,edge(0,2,true)),no:solve(B,Q,1,B.epsilon,20,edge(0,2,false)),
  stillMissing:solve(B,Q2,1,B.epsilon,20,edge(0,2,false)),
  hex:solve(H,[0,0,'19/2'],1),
  depth0:solve(B,Q,0,B.epsilon,0)
 }
 assert.equal(record.regression.status,'certified')
 assert(record.closedTie.exactBoundary&&record.closedTie.status==='certified')
 assert.equal(record.worst.status,'impossible')
 assert.equal(record.start.status,'certified')
 assert.equal(record.edited.status,'impossible')
 assert.equal(record.yes.status,'certified');assert.equal(record.no.status,'certified')
 assert.equal(record.stillMissing.status,'impossible')
 out(record)
}
