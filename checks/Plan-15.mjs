// Untrusted numerical proposer. Check-15.mjs checks all continuum bounds
// with exact integer/rational arithmetic. The only input is public geometry.
import {readFileSync} from 'node:fs'
import {q} from './SectionMath.mjs'
import {bent} from './BentCheck-15.mjs'
const num=x=>q(x).show()
export function plan(c,o){
 const G=c.storageGrid, g=num(o.s)**2-1, B=num(c.nominal), r=num(c.critical)-num(c.margin)
 const eta=num(c.noise), L=num(c.lipschitz)
 const a=Math.round(G*(num(o.p)+(B-r)/L)), b=Math.round(G*(num(o.q)-(B-r)/L))
 const cap=k=>k==='D'?B/r:1
 const ref=(k,w)=>k==='D'?Math.sqrt(B*B-g*r*r*w*w/(1+g)):B*Math.sqrt(1+g*w*w)
 function width(k,w,e){
   return k==='D'?Math.sqrt((B*B-r*r-4*e*ref(k,w)+4*e*e)/(g*r*r)):
     (B-r-2*e/Math.sqrt(1+g*w*w))/L
 }
 function step(k,x,out){
   const e=eta+(out?0:1/G)
   let lo=0,hi=cap(k)
   for(let j=0;j<52;j++){
     const w=(lo+hi)/2
     if(w-width(k,w,e)<x/G)lo=w
     else hi=w
   }
   const t=out?Math.ceil(hi*G)+1:Math.floor(lo*G)-1
   const clipped=t/G>=cap(k),w=clipped?cap(k):t/G
   const y=G*(w+width(k,w,e))
   return out?[Math.ceil(y)+1,clipped?'cap':t]:
     [Math.floor(y)-1,[k,t,Math.floor(y)-1,Math.floor((ref(k,w)-eta)*G)]]
 }
 // At (i,j) we have spent exactly i distance and j ray tests.
 // U stores upper supersolutions; V stores actual covered prefixes.
 const U=[],V=[],solutions=[]
 for(let i=0;i<100;i++){
   U.push([]);V.push([])
   for(let j=0;j<10000;j++){
     if(i+j===0){U[0][0]=[a,null,null];V[0][0]=[a,[]];continue}
     let D=null,R=null,best=-Infinity,path
     for(const [k,s,t] of [['D',i-1,j],['R',i,j-1]]){
       if(s<0||t<0)continue
       if(!U[s][t]||U[s][t][0]>b)throw Error('cannot certify this staircase')
       const up=step(k,U[s][t][0],true)
       if(k==='D')D=up
       else R=up
       const v=V[s][t], [x,action]=step(k,v[0],false)
       if(x>best){best=x;path=v[1].concat([action])}
     }
     U[i][j]=[Math.max(D?.[0]??-Infinity,R?.[0]??-Infinity),D?.[1]??null,R?.[1]??null]
     V[i][j]=[best,path]
     if(best>=b){
       solutions.push({D:i,R:j,plan:path})
       break
     }
     if(U[i][j][0]>b)throw Error('unresolved at current proposal precision')
   }
   if(solutions.at(-1)?.D!==i)throw Error('increase search limit')
   if(solutions.at(-1).R===0)break
 }
 if(solutions.at(-1)?.R!==0)throw Error('increase search limit')
 // Include simple symmetric plans as independent, easy-to-program options.
 const n=solutions.at(-1).D, simple=[]
 for(let j=0;j<n;j++){
   const y=Math.round(a+(j+1)*(b-a)/n), w=Math.round(a+(j+.5)*(b-a)/n)
   simple.push(['D',w,y,Math.floor((ref('D',w/G)-eta)*G)])
 }
 return {name:o.name,U,solutions,simple}
}
const c=JSON.parse(readFileSync(new URL('./Cases-15.json',import.meta.url),'utf8'))
const certificate={bent:bent(),bores:c.shapes.map(o=>plan(c,o))}
process.stdout.write(JSON.stringify(certificate)+'\n')
