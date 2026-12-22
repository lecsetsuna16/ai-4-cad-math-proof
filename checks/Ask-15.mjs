// Run Check-15.mjs before using the tables. Inputs are public plus the
// observed prefix of comparison bits (y >= threshold gives 1).
import {readFileSync} from 'node:fs'
import {pathToFileURL} from 'node:url'
import {strict as a} from 'node:assert'
import {q} from './SectionMath.mjs'
const read=p=>JSON.parse(readFileSync(new URL(p,import.meta.url),'utf8'))
const config=read('Cases-15.json'),tables=read('Proof-15.json'),short=read('Short-15.json')
export function next(shape='east',mode='price',bits=''){
 const o=config.shapes.find(v=>v.name===shape),t=tables.bores.find(v=>v.name===shape)
 a(o&&t&&/^[01]*$/.test(bits),'choose east or west, bits 0 or 1')
 const {D,R}=config.prices
 const cost=u=>u.D*D+u.R*R
 const best=t.solutions.reduce((v,w)=>cost(v)<=cost(w)?v:w)
 let plan
 if(mode==='price')plan=shape===short.shape&&cost(short)===cost(best)?short.plan:best.plan
 else if(mode==='count')plan=t.simple
 else if(mode==='rays')plan=t.solutions[0].plan
 else plan=t.solutions.find(v=>mode==='D'+v.D)?.plan
 a(plan&&bits.length<=plan.length,'invalid mode or too many bits')
 a(!bits.slice(0,-1).includes('0'),'test already stopped')
 const out={shape,mode,requires:'promised post-edit distance >= 10.04 or <= 9.96 mm',
   used:bits.length,spent:plan.slice(0,bits.length).reduce((v,[k])=>v+config.prices[k],0)}
 if(bits.endsWith('0'))return {...out,decision:'reject'}
 if(bits.length===plan.length)return {...out,decision:'accept'}
 const [kind,W,,G]=plan[bits.length], v=q(W).mul(o.sign).div(config.storageGrid)
 const s=q(o.s),r=q(config.critical).sub(config.margin)
 const gate=q(G).div(config.storageGrid)
 const geometry=kind==='D'?
  {point_mm:[s.sq().sub(1).mul(r).mul(v).div(s),0,0]}:
  {origin_mm:[0,0,0],direction:[s.mul(v),'sqrt('+q(1).sub(v.sq())+')',0]}
 return {...out,decision:'query',step:bits.length+1,kind,price:config.prices[kind],...geometry,
   threshold_mm:gate,one_if:'pre-edit measured length in mm >= threshold_mm'}
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 console.log(JSON.stringify(next(...process.argv.slice(2)),null,2))
}
