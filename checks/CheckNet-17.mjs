// Independently evaluate every homogeneous coordinate on a unisolvent grid
// per knot rectangle. Ordinary point sampling alone would not give this test.
import {strict as a} from 'node:assert'
import {q,num,one,zero,k,sq,local,read,conf,at,visible} from './Shell-17.mjs'
const file=read(process.argv[2]??local('Net-17.json')),doc=read(local('Public-17.json'))
const knots=doc.surface.elements.map(q)
a.deepEqual(file.degree,[8,8])
for(const knot of [file.knotsU,file.knotsV])
 a.deepEqual(knot,knots.flatMap((v,i)=>Array(i%4===0?9:8).fill(String(v))))
const net=file.net.map(r=>r.map(v=>v.map(q)))
const indices=n=>Array.from({length:n},(_,i)=>i)
const u=indices(9)
const B=u.map(i=>[1,8,28,56,70,56,28,8,1].map((c,j)=>BigInt(c)*BigInt(i)**BigInt(j)*BigInt(8-i)**BigInt(8-j)))
const gcd=(x,y)=>y===0n?x:gcd(y,x%y)
let common=1n,seams=0
a.equal(net.length,33)
for(const [i,row] of net.entries()){
 a.equal(row.length,33)
 for(const [j,x] of row.entries()){
   a.equal(x.length,6);a(one.le(x[5]))
   if((i%8===0&&i>0&&i<32||j%8===0&&j>0&&j<32)&&x[3].n!==0n&&x[4].n!==0n)seams++
   for(const t of x)common=common/gcd(common,t.d)*t.d
 }
}
a(seams>0)
const A=net.map(row=>row.map(x=>x.map(t=>t.n*(common/t.d))))
const den=common*8n**16n
const point=(i,t)=>knots[i].add(knots[i+1].sub(knots[i]).mul(t).div(8))
let count=0
for(let i=0;i<4;i++)for(let j=0;j<4;j++)for(const x of u){
 const tmp=u.map(l=>indices(6).map(c=>u.reduce((w,h)=>w+A[8*i+h][8*j+l][c]*B[x][h],0n)))
 for(const y of u){
   const X=[point(i,x),point(j,y)],f=at(X)
   const expected=[X[0].mul(40),X[1].mul(30),f.nom,...f.row,one]
   expected.forEach((v,c)=>{
     const z=v.mul(f.weight),r=u.reduce((w,l)=>w+tmp[l][c]*B[y][l],0n)
     a.equal(z.n*den,r*z.d)
   })
   count++
 }
}
// A quadratic homogeneous arc is on the circle iff the resulting
// quartic circle equation vanishes at five distinct parameter values.
let arcs=0,lines=0
const xy=p=>[q(p[0]).div(p[2]),q(p[1]).div(p[2])]
const mix=(x,y,t)=>x.map((v,i)=>v.mul(one.sub(t)).add(y[i].mul(t)))
const pointAt=(arc,t)=>{
 let p=arc.map(v=>v.map(q))
 while(p.length>1)p=p.slice(1).map((_,i)=>mix(p[i],p[i+1],t))
 return xy(p[0])
}
const det=(x,y)=>x[0].mul(y[1]).sub(x[1].mul(y[0]))
for(const [key,r] of Object.entries(doc.trims)){
 const P=conf(doc,{trim:key})
 for(const name of ['outerCCW','innerCW']){
   const ccw=name==='outerCCW',ring=file.loops[key][name]
   a.equal(ring.length,!ccw&&P.cut?8:4)
   const radius=ccw?P.outer:P.p
   let sweep=0
   for(const [j,arc] of ring.entries()){
     for(const v of arc)a(zero.lt(v[2]))
     const start=xy(arc[0]),end=xy(arc.at(-1))
     a.deepEqual(end,xy(ring[(j+1)%ring.length][0]))
     let prev=start
     for(let i=0;i<=4;i++){
       const X=pointAt(arc,q(i).div(4))
       if(i){
         const d=det(prev,X)
         a(ccw?zero.lt(d):d.lt(0))
         sweep+=Math.atan2(d.show(),prev[0].mul(X[0]).add(prev[1].mul(X[1])).show())
       }
       if(arc.length===3)a(sq(X).eq(radius.sq()))
       else a(arc.length===2&&P.cut&&P.cut.some((z,h)=>X[h].abs().eq(z)))
       a(visible(P,X))
       prev=X
     }
     if(arc.length===3)arcs++;else lines++
   }
   a(Math.abs(Math.abs(sweep)-2*Math.PI)<1e-10)
 }
}
console.log('PASS',count,'tensor interpolation nodes x 6 coordinates,',seams,'shared entries with both modes')
console.log('PASS',arcs,'rational arcs and',lines,'line spans; orientation sweep checked numerically')
