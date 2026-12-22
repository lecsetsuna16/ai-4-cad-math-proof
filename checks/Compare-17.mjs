// Numerical comparison only. Identical budgets, gauges, stop rule and
// labels across the three methods. The tested rule never invents a label
// for an unresolved history. Nominal controls are public, worlds sealed.
import {strict as a} from 'node:assert'
import {performance} from 'node:perf_hooks'
import {q,num,read,local,visible,conf} from './Shell-17.mjs'
import {design} from './Ask-17.mjs'
const doc=read(local('Public-17.json'))
const fixed={}
for(const id of ['wide','hold','narrow'])for(const mode of ['equal','weighted']){
 const d=design(doc,doc.cases[id],mode)
 fixed[id+mode]={cost:d.cost,ids:d.ids,points:d.seq.map(f=>f.x.map(x=>x.show()))}
}
const {radii,t,seed}=read(local('Truth-17.json')).benchmark
const {abs,sqrt,min,max,atan2,sin,cos,floor,PI}=Math
let rng=seed
const random=()=>((rng=(Math.imul(rng,1664525)+1013904223)>>>0)/2**32)
const pool=[[0,0,'pass']]
for(const r of radii.map(Number))for(const w of t.map(x=>num(x).show())){
 let x=r*(1-w*w)/(1+w*w),y=r*2*w/(1+w*w)
 for(let i=0;i<4;i++){pool.push([x,y,r<=.15?'pass':'fail']);[x,y]=[-y,x]}
}
function row([u,v]){
 const r2=u*u+v*v,f=(1-(r2-.25)**2*(max(0,abs(u)-.25)**2+2*max(0,abs(v)-.25)**2)/8)*16/(1+4*r2)**2
 return [f*(u*u-v*v),f*2*u*v]
}
function status(list){
 // Pad instead of accepting near-boundary floating-point decisions.
 const ok=(x,y)=>list.every(([i,j,l,h])=>l-1e-11<=i*x+j*y&&i*x+j*y<=h+1e-11)
 let lo=Infinity,hi=0,rank=false
 function use(x,y){if(ok(x,y)){const d=x*x+y*y;lo=min(lo,d);hi=max(hi,d)}}
 use(0,0)
 for(const [i,j,l,h] of list)for(const r of [l,h]){
   const v=i*i+j*j
   use(i*r/v,j*r/v)
   for(const [k,m,o,p] of list)if(abs(i*m-j*k)>1e-10){
     rank=true
     for(const a of [o,p])use((r*m-j*a)/(i*m-j*k),(i*a-k*r)/(i*m-j*k))
   }
 }
 if(!rank)hi=Infinity
 a(lo<=.24**2+1e-8)
 return lo>.15**2+1e-9?'fail':hi<.171**2-1e-9?'pass':'review'
}
const reports=[]
for(const id of ['wide','hold','narrow'])for(const mode of ['equal','weighted']){
 const P=conf(doc,doc.cases[id]),cfg=fixed[id+mode],n=cfg.ids.length
 const lattice=[]
 for(let i=-8;i<=8;i++)for(let j=-8;j<=8;j++){
    const x=[q(i).div(10),q(j).div(10)]
    if(visible(P,x))lattice.push(x.map(w=>w.show()))
 }
 for(const method of ['uniformUV','trimAngles','policy']){
   const rounds=method==='uniformUV'?12:1
   const t0=performance.now()
   let count=0,unresolved=0,miss=0,falseReject=0,reads=0,spent=0,over=0
   for(let round=0;round<rounds;round++){
     let pts
     if(method==='uniformUV'){
       const remaining=lattice.slice()
       pts=cfg.ids.map(()=>remaining.splice(floor(random()*remaining.length),1)[0])
     }else if(method==='trimAngles'){
       const r=(P.p.show()+P.outer.show())/2
       pts=cfg.ids.map((_,j)=>[r*cos(PI*j/(2*n)),r*sin(PI*j/(2*n))])
     }else pts=cfg.points
     for(const [x,y,truth] of pool)for(let mask=0;mask<2**n;mask++){
       const obs=[],est=[]
       let out='review',bill=0
       for(const [j,key] of cfg.ids.entries()){
         let pt=pts[j]
         if(!pt){
           const w=atan2(est[1],est[0])/2,r=min(P.outer.show(),.5)
           pt=[cos(w),sin(w)].map(t=>Math.sign(t)*floor(abs(t)*r*1e6)/1e6)
         }
         const rr=pt[0]**2+pt[1]**2
         a(P.p.show()**2<=rr+1e-13&&rr<=P.outer.show()**2+1e-13)
         const [i,k]=row(pt),e=Number(doc.gauges[key].eta),v=i*x+k*y+(((mask>>j)&1)?e:-e)
         obs.push([i,k,v-e,v+e]);reads++;bill+=doc.prices[mode][key]
         if(method==='policy'&&j<2)est.push(v/(j===0?i:k))
         out=status(obs);if(out!=='review')break
       }
       a(bill<=cfg.cost)
       count++;spent+=bill
       if(out==='review'){unresolved++;if(truth==='fail')over++}
       if(out==='pass'&&truth==='fail')miss++
       if(out==='fail'&&truth==='pass')falseReject++
     }
   }
   a(miss===0&&falseReject===0)
   if(method==='policy')a(unresolved===0)
   const result={id,mode,method,priceLimit:cfg.cost,n,validSites:lattice.length,rounds,count,
     reads,spent,miss,falseReject,unresolved,unresolvedFails:over}
   reports.push(result)
   console.error(id,mode,method,'milliseconds',Math.round(performance.now()-t0))
 }
}
console.log(JSON.stringify(reports,null,2))
