// Exact power-to-Bernstein conversion on each genuine knot span.
import assert from 'node:assert/strict'
import {q,num,one,zero,local,read} from './Shell-17.mjs'
const doc=read(local('Public-17.json')),br=doc.surface.elements.map(q)
const C=[[1]]
for(let i=1;i<=8;i++)C.push(Array.from({length:i+1},(_,j)=>(C[i-1][j-1]??0)+(C[i-1][j]??0)))
const pow=(v,i)=>i?v.mul(pow(v,i-1)):one
const key=(i,j)=>i*10+j, pair=k=>[Math.floor(k/10),k%10]
function add(...polys){
 const m=new Map()
 for(const p of polys)for(const [k,v] of p)m.set(k,(m.get(k)??zero).add(v))
 return m
}
const cn=v=>new Map([[0,q(v)]]),U=new Map([[10,one]]),V=new Map([[1,one]])
const mul=(...ps)=>ps.reduce((a,b)=>{
 const p=new Map()
 for(const [i,x] of a)for(const [j,y] of b)p.set(i+j,(p.get(i+j)??zero).add(x.mul(y)))
 return p
})
const sq=a=>mul(a,a)
const r2=add(sq(U),sq(V)),d=add(cn(1),mul(cn(4),r2)),W=sq(d)
const tail=(i,x)=>i===0?sq(add(x,cn('1/4'))):i===3?sq(add(x,cn('-1/4'))):cn(0)
function terms(i,j){
 const G=add(cn(1),mul(cn('-1/8'),sq(add(r2,cn('-1/4'))),add(tail(i,U),mul(cn(2),tail(j,V)))))
 return [mul(cn(40),U,W),mul(cn(30),V,W),add(mul(cn(10),W),mul(cn('5/4'),d)),
    mul(cn(16),G,add(sq(U),mul(cn(-1),sq(V)))),mul(cn(32),G,U,V),W]
}
// Coefficient of B_i^8 in x^p on [a,b]. Blossom formula.
const inds=n=>Array.from({length:n},(_,i)=>i)
const table=inds(4).map(k=>inds(9).map(i=>inds(9).map(p=>{
 let acc=zero
 for(let j=0;j<=p;j++)if(j<=i&&p-j<=8-i)
   acc=acc.add(pow(br[k+1],j).mul(pow(br[k],p-j)).mul(C[i][j]*C[8-i][p-j]))
 return acc.div(C[8][p])
})))
const net=inds(33).map(()=>Array(33).fill(null))
for(const a of inds(4))for(const b of inds(4)){
 const polys=terms(a,b)
 for(const i of inds(9))for(const j of inds(9)){
   const item=polys.map(p=>{
     let v=zero
     for(const [k,x] of p){
       const [l,h]=pair(k)
       v=v.add(x.mul(table[a][i][l]).mul(table[b][j][h]))
     }
     return v
   })
   const col=net[a*8+i],old=col[b*8+j]
   if(old)assert(old.every((v,i)=>v.eq(item[i])))
   assert(one.le(item[5]))
   col[b*8+j]=item
 }
}
const spin=([x,y,w],turns)=>turns?spin([y.neg(),x,w],turns-1):[x,y,w]
function circle(r,ccw){
 let list=inds(4).map(i=>[[r,zero,one],[r,r,one],[zero,r.mul(2),q(2)]].map(x=>spin(x,i)))
 return ccw?list:list.reverse().map(z=>z.reverse())
}
function slot(r){
 const f=t=>[r.mul(t).mul(2),r.mul(one.sub(t.sq())),one.add(t.sq())]
 const start=f(q('-3/4')),end=f(q('3/4')),mid=f(zero).map((v,i)=>v.mul(2).sub(start[i].add(end[i]).div(2)))
 const arc=[start,mid,end]
 const y=q('7/100'),a=q('6/25'),b=q('17/50')
 const p=[a,y,one],w=[b,y,one],z=[b,y.neg(),one],v=[a,y.neg(),one]
 const part=[arc,[p,w],[w,z],[z,v]]
 return [...part,...part.map(edge=>edge.map(x=>spin(x,2)))]
}
const loops=Object.fromEntries(Object.entries(doc.trims).map(([id,t])=>[id,
 {outerCCW:circle(num(t.outer),true),innerCW:t.cut?slot(num(t.inner)):circle(num(t.inner),false)}]))
const knots=br.flatMap((x,i)=>Array((!i||i===4)?9:8).fill(x))
console.log(JSON.stringify({degree:[8,8],knotsU:knots,knotsV:knots,homogeneous:['wX','wY','wZ0','w*dZ/da','w*dZ/db','w'],
 order:'net[iu][iv]',net,trimFormat:'Rational Bezier spans in homogeneous triples [wu,wv,w]',loops}))
