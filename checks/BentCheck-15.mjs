// All comparisons deciding a class use exact squares, not displayed decimals.
import {strict as assert} from 'node:assert'
import {readFileSync} from 'node:fs'
import {q} from './SectionMath.mjs'
import {model,range} from './FineTerrain.mjs'
const cases=JSON.parse(readFileSync(new URL('./Cases-14.json',import.meta.url),'utf8').replace(/^\uFEFF/,''))
export function classify([al,ah],[bl,bh],threshold){
 const t=q(threshold)
 assert(al.le(ah)&&bl.le(bh)&&al.le(bh)&&q(0).le(al))
 if(t.le(0)||t.sq().le(al))return 'accept'
 if(bh.lt(t.sq()))return 'reject'
 if(ah.lt(t.sq())&&t.sq().le(bl))return 'split'
 return 'refine'
}
export function bent(){
 const rows={}
 function solve(id,{u=1,ac=true,exact=false,k='1/50',depth=20,source='bent'}={}){
   const data=structuredClone(cases[source])
   data.kappa=k
   if(exact)for(const row of [...data.boundary,data.inner])row[3]=0
   const edge=ac===null?null:{a:0,b:2,present:ac}
   const x=range(model(data,u),[0,0,'256/25'],'1/20',depth,edge)
   assert(x.status!=='no-compatible-triangulation')
   const decision=t=>classify(x.a2,x.b2,t)
   rows[id]={source,u,ac,exact,k,depth,scalar:x.status,t10:decision('1/10'),t14:decision('7/50'),
     a2:x.a2,b2:x.b2,a:x.a,b:x.b,radius:x.radius,near:x.near.triangles,far:x.far.triangles}
   return decision
 }
 solve('pre',{u:0,ac:null})
 solve('preAC',{u:0})
 solve('preNoAC',{u:0,ac:false})
 solve('edited',{ac:null})
 solve('noAC',{ac:false})
 solve('AC')
 solve('roughAC',{depth:0})
 solve('exact',{exact:true})
 solve('flat',{k:0})
 solve('exactFlat',{exact:true,k:0})
 solve('boundProof',{ac:null,k:'1/2000'})
 solve('looserBound',{k:'1/1000'})
 const pair=solve('commonOracle',{exact:true,k:'1/100'})
 assert.equal(pair('69/500'),'split')
 assert.equal(pair('71/500'),'split')
 const tie=solve('previousTie',{u:0,ac:null,k:0,source:'regression'})
 assert.equal(tie('2/25'),'split')
 assert.equal(tie(0),'accept')
 for(const [id,v] of Object.entries({
    pre:['reject','reject'],preAC:['reject','reject'],edited:['split','split'],noAC:['reject','reject'],
    AC:['accept','split'],roughAC:['refine','refine'],exact:['accept','split'],
    flat:['accept','reject'],exactFlat:['accept','reject'],boundProof:['split','reject'],
    looserBound:['accept','split'],commonOracle:['accept','split']})){
   const r=rows[id]
   assert.deepEqual([r.t10,r.t14],v,id)
 }
 assert.equal(rows.AC.scalar,'certified')
 assert.equal(rows.edited.scalar,'impossible')
 // One bit cut from the pre-edit distance classifies the AC bit.
 const gate=q('1/20'),eta=q('1/100')
 assert(rows.preNoAC.b[1].add(eta).lt(gate))
 assert(gate.le(rows.preAC.a[0].sub(eta)))
 return rows
}
