// Independent small-instance checks. Enumerate noncrossing edge sets,
// not cyclic neighbour paths. Verify curved distances by a scalar dual
// and a planar projection, not by the cubic or subdivision solver.
import {readFileSync} from 'node:fs'
import assert from 'node:assert/strict'
import {q,seq,dot,min,max} from './SectionMath.mjs'
import {model,range,score,optimize,distance2,surface} from './FineTerrain.mjs'
import {pyramid} from './Pyramid14.mjs'
const read=f=>JSON.parse(readFileSync(f,'utf8').replace(/^\uFEFF/,''))
const cfg=read(new URL('Cases-14.json',import.meta.url))
const proof=read(process.argv[2]??new URL('Proof-14.json',import.meta.url))
const log=v=>console.log(JSON.stringify(v))
const Z=q(0),I=q(1),eq=(a,b)=>assert(q(a).eq(b),String(a)+' != '+String(b))
const minus=(a,b)=>a.map((x,i)=>q(x).sub(b[i])),plus=(a,b)=>a.map((x,i)=>q(x).add(b[i]))
const mul=(a,t)=>a.map(x=>q(x).mul(t)),n2=a=>dot(a,a)
const proj=p=>p.slice(0,2),id=(...v)=>v.sort((a,b)=>a-b).join('-')
const O=(a,b,c)=>b[0].sub(a[0]).mul(c[1].sub(a[1])).sub(b[1].sub(a[1]).mul(c[0].sub(a[0])))
const fmt=X=>X.map(t=>q(t).show())
const counts={rings:0,synthetic:0,checks:0,dual:0,coneCandidates:0,edgeAnswers:0}
function independent(d,u=0){
 const [h,i,j]=d.edit.map(q)
 return [...d.boundary,d.inner].map(row=>{
   const [x,y,z,e]=row.map(q)
   return [x,y,z.sub(x.mul(h).add(y.mul(i)).add(j).mul(u)),e]
 })
}
function forEachTriple(points,cb){
 for(let i=0;i<points.length;i++)for(let j=i+1;j<points.length;j++)
   for(let k=j+1;k<points.length;k++)cb(i,j,k)
}
function bary([a,b,c],x){
 const t=O(a,b,c)
 return [O(b,c,x).div(t),O(c,a,x).div(t),O(a,b,x).div(t)]
}
function enumerate(V){
 const n=V.length-1,edgeSet=new Set(),optional=[]
 for(let i=0;i<n;i++)for(let j=i+1;j<=n;j++){
   if(j===i+1&&j<n||i===0&&j===n-1)edgeSet.add(id(i,j))
   else optional.push([i,j])
 }
 const flip=(a,b,c,d)=>O(V[a],V[b],V[c]).mul(O(V[a],V[b],V[d])).lt(0)
 const crossing=optional.map(([a,b])=>optional.map(([c,d])=>flip(a,b,c,d)&&flip(c,d,a,b)))
 const empty=[]
 forEachTriple(V,(i,j,k)=>{
   if(k<n&&bary([V[i],V[j],V[k]],V[n]).every(t=>Z.lt(t)))return
   empty.push({name:id(i,j,k),need:[id(i,j),id(j,k),id(k,i)]})
 })
 const triangles=[],chosen=[]
 function go(start){
   if(chosen.length===n){
     const edges=new Set(edgeSet)
     for(const k of chosen)edges.add(id(...optional[k]))
     const faces=empty.filter(f=>f.need.every(e=>edges.has(e))).map(f=>f.name)
     assert.equal(faces.length,n)
     triangles.push({faces,edges})
     return
   }
   for(let s=start;s<=optional.length-(n-chosen.length);s++)if(!chosen.some(j=>crossing[s][j])){
     chosen.push(s);go(s+1);chosen.pop()
   }
 }
 go(0)
 assert(triangles.length>0)
 for(const f of empty)assert(triangles.some(t=>t.faces.includes(f.name)))
 return triangles
}
const filtered=(T,E)=>E?T.filter(t=>t.edges.has(id(E.a,E.b))===E.present):T
const witness=(T,F)=>assert(T.some(t=>F.length===t.faces.length&&new Set(F).size===F.length&&F.every(f=>t.faces.includes(f))))
const opt=(T,cost,f)=>T.map(t=>t.faces.map(i=>q(cost[i])).reduce(min)).reduce(f)
function project(T,p){
 if(bary(T,p).every(x=>Z.le(x)))return p
 let best
 for(let i=0;i<3;i++){
   const a=proj(T[i]),e=minus(proj(T[(i+1)%3]),a)
   const x=plus(a,mul(e,max(Z,min(I,dot(e,minus(p,a)).div(n2(e))))))
   if(!best||n2(minus(p,x)).lt(n2(minus(p,best))))best=x
 }
 return best
}
function dual(V,name,p,kappa,sign){
 counts.dual++
 const T=name.split('-').map(i=>V[+i]),c=q(kappa).mul(-sign).div(2)
 const h=x=>dot(bary(T,x),T.map(v=>v[2].add(v[3].mul(sign)).sub(c.mul(n2(proj(v)))))).add(c.mul(n2(x)))
 const z=p[2],p0=proj(p),o=h([Z,Z])
 if(z.le(0)){const d=n2(minus(p0,project(T,p0))).add(z.sq());return [d,d]}
 const a=[[I,Z],[Z,I]].map(x=>h(x).sub(o).sub(c))
 // For the certificate cases this expression is positive for every
 // lambda in [0,z]. A witness lambda gives a valid lower bound directly.
 assert(c.mul(2).mul(z).lt(1))
 function trial(lam){
   const v=I.sub(c.mul(2).mul(lam))
   const x=project(T,mul(plus(p0,mul(a,lam)),I.div(v)))
   const r=z.sub(h(x)),s=n2(minus(p0,x))
   const lo=s.add(lam.mul(2).mul(r)).sub(lam.sq())
   const hi=s.add(max(Z,r).sq())
   assert(lo.le(hi))
   return {lo:max(Z,lo),hi,d:r.sub(lam)}
 }
 let l=Z,r=z,t=trial(l),lo=t.lo,hi=t.hi
 if(t.d.le(0))return [lo,hi]
 for(let b=0;b<40;b++){
   const s=l.add(r).div(2)
   t=trial(s);lo=max(lo,t.lo);hi=min(hi,t.hi)
   if(t.d.lt(0))r=s;else l=s
 }
 assert(lo.le(hi)&&hi.sub(lo).le('1/1000000000000'),name+' residual '+hi.sub(lo).show())
 return [lo,hi]
}
function closes(A,B,t){
 const x=q(A),y=q(B),e=q(t).mul(2)
 if(y.le(x.add(e.sq())))return true
 return y.sub(x).sub(e.sq()).sq().le(x.mul(4).mul(e.sq()))
}
function verifyResult(name,d,r){
 const V=independent(d,r.command),p=r.query.map(q),T=filtered(enumerate(V),r.edge)
 const keys=[...new Set(T.flatMap(t=>t.faces))]
 const prices=(s,j)=>Object.fromEntries(keys.map(f=>[f,q(r.weights[f][s][j])]))
 witness(T,r.near.triangles);witness(T,r.far.triangles)
 const A=[0,1].map(i=>opt(T,prices('high',i),min))
 const B=[0,1].map(i=>opt(T,prices('low',i),max))
 eq(r.a2[0],A[0]);eq(r.a2[1],A[1]);eq(r.b2[0],B[0]);eq(r.b2[1],B[1])
 eq(A[1],r.near.triangles.map(f=>q(r.weights[f].high[1])).reduce(min))
 eq(B[0],r.far.triangles.map(f=>q(r.weights[f].low[0])).reduce(min))
 assert(!T.some(t=>t.faces.every(f=>B[1].lt(r.weights[f].low[1]))))
 // Check all complete triangulations against the stored strict upper certificate.
 const arcs=r.exclusion.arcs,reach=r.exclusion.reach,n=V.length-1
 // Independent boolean cap recursion, strict only. Check even sectors
 // which cannot be used in any complete all-strict triangulation.
 const possible=(i,j,k)=>{const row=r.weights[id(i,j,k)];return row&&B[1].lt(row.low[1])}
 function outer(i,j){
   if((i+1)%n===j)return true
   for(let l=(i+1)%n;l!==j;l=(l+1)%n)
     if(possible(i,l,j)&&outer(i,l)&&outer(l,j))return true
   return false
 }
 for(let i=0;i<n;i++)for(let j=0;j<n;j++)if(i!==j)
   assert.equal(arcs[i].includes(j),!!(O(V[i],V[j],V[n]).n>0n&&possible(i,j,n)&&outer(i,j)))
 for(let root=0;root<n;root++){
   assert(reach[root].includes(0)&&!reach[root].includes(n))
   for(let h of reach[root])for(const t of arcs[(root+h)%n]){
     const j=h+(t-root-h+2*n)%n
     if(j<=n)assert(reach[root].includes(j))
   }
 }
 const D={high:[],low:[]}
 for(const [s,sgn] of [['high',1],['low',-1]]){
   const costs={}
   for(const f of keys){
     const d2=dual(V,f,p,d.kappa,sgn)
     const [l,h]=r.weights[f][s].map(q)
     assert(l.le(h)&&l.le(d2[1])&&d2[0].le(h),name+' '+f+' '+s)
     costs[f]=d2
   }
   for(const j of [0,1])D[s].push(opt(T,Object.fromEntries(keys.map(f=>[f,costs[f][j]])),s==='high'?min:max))
 }
 const status=closes(A[0],B[1],r.eps)?'certified':closes(A[1],B[0],r.eps)?'refine':'impossible'
 for(const [sq,band] of [[A,r.a],[B,r.b]]){
   assert(q(band[0]).sq().le(sq[0])&&sq[1].le(q(band[1]).sq()))
 }
 eq(r.radius[0],max(0,q(r.b[0]).sub(r.a[1]).div(2)))
 eq(r.radius[1],q(r.b[1]).sub(r.a[0]).div(2))
 eq(r.answer.roundedMid,q(r.a[0]).add(r.b[1]).div(2))
 assert.equal(r.status,status)
 const check=closes(D.high[0],D.low[1],r.eps)?'certified':closes(D.high[1],D.low[0],r.eps)?'refine':'impossible'
 if(!r.exactBoundary&&r.status!=='refine')assert.equal(r.status,check)
 if(name==='regression'||name==='closedTie'){eq(A[0],0);eq(B[1],'4/625')}
 if(name==='worst'){eq(A[0],0);eq(B[1],'16/49')}
 counts.checks++
 log({name,triangulations:T.length,lower:fmt(r.a),upper:fmt(r.b),radius:fmt(r.radius),status,dualStatus:check})
}

// A second cone oracle enumerates triples enclosing P. For each triple
// use cross products for plane feet, and explicit ray projections.
function cross3(x,y){
 return seq(3).map(i=>x[(i+1)%3].mul(y[(i+2)%3]).sub(x[(i+2)%3].mul(y[(i+1)%3])))
}
function triples(V){
 const inner=V.at(-1).slice(0,3),P=V.slice(0,-1),W=P.map(w=>minus(w.slice(0,3),inner))
 let best=Z
 forEachTriple(P,(i,j,k)=>{
   const J=[i,j,k]
   if(!bary(J.map(x=>P[x]),inner).every(t=>Z.lt(t)))return
   for(const [z,x] of W.entries()){
     counts.coneCandidates++
     if(J.includes(z))continue
     let d=n2(x)
     for(let l=0;l<3;l++){
        const a=W[J[l]],b=W[J[(l+1)%3]],normal=cross3(a,b)
        if(Z.lt(dot(x,a)))d=min(d,n2(x).sub(dot(x,a).sq().div(n2(a))))
        // Orthogonal projection lies between the two rays.
        if(Z.le(dot(cross3(a,x),normal))&&Z.le(dot(cross3(x,b),normal)))
          d=min(d,dot(normal,x).sq().div(n2(normal)))
     }
     best=max(best,d)
   }
 })
 return best
}
function bowl(n){
 const r=Math.floor(n/2)
 const boundary=seq(n).map(i=>[i-r,(i-r)**2,8,0])
 return {boundary,inner:[0,'1/2',10,0],edit:[0,0,0],kappa:0,epsilon:'1/20'}
}
function enumerationCheck(d){
 const V=independent(d),N=model(d),T=enumerate(V),n=N.n
 const all=[...new Set(T.flatMap(t=>t.faces))].sort()
 assert.deepEqual(N.T.map(f=>f.id).sort(),all)
 for(let seed=0;seed<16;seed++){
   // Include constant values, ties and discarded triangles.
   const W=Object.fromEntries(all.flatMap((k,i)=>{
     const v=(i+11)*(seed*37+7)+13*seed+i*i
     return (seed>9&&v%7<2)?[]:[[k,q(seed===0?7:v%17)]]
   }))
   const legal=T.filter(t=>t.faces.every(f=>W[f]!==undefined))
   for(const high of [false,true]){
     const m=optimize(N,W,high)
     if(legal.length===0)assert(m===null)
     else {
       assert(m);eq(m.w,opt(legal,W,high?max:min))
       witness(legal,m.triangles)
     }
     counts.synthetic++
   }
 }
 const P={...d,kappa:0,boundary:d.boundary.map(x=>[x[0],x[1],10,0]),inner:[d.inner[0],d.inner[1],11,0]}
 const cone=pyramid(model(P)),check=triples(independent(P))
 eq(cone.rho2,check);witness(T,cone.far);witness(T,cone.near)
 counts.rings++
 log({name:'edge-subsets',n,triangulations:T.length,empty:all.length,coneRho2:check})
}
for(const [name,r] of Object.entries(proof)){
 if(name==='pyramid'){
    eq(r.rho2,'16/9');eq(r.radius[0],'2/7');eq(r.radius[1],'2/7')
    continue
 }
 const d=name==='hex'?cfg.hex:['regression','closedTie','worst'].includes(name)?cfg.regression:cfg.bent
 verifyResult(name,d,r)
}
for(const D of [cfg.regression,cfg.bent,cfg.hex,...[3,4,5,6,7,8,9].map(bowl)])enumerationCheck(D)
for(const n of [10,11,14,19]){
 const d=bowl(n),c=pyramid(model(d))
 eq(c.rho2,triples(independent(d)))
}
const ray=pyramid(model(cfg.ray))
assert.equal(ray.active.length,1)
eq(ray.rho2,triples(independent(cfg.ray)));eq(ray.rho2,'414116/1977')
log({name:'ray-projection',active:ray.active,rho2:ray.rho2})
for(const s of [1,2,8,64]){
  const d={...cfg.regression,boundary:cfg.regression.boundary.map(([x,y,z,e])=>[x,q(y).div(s),z,e])}
  const r=range(model(d),[0,0,'256/25'],d.epsilon)
  const right=q('6/25').sq().div(5+4*s*s)
  eq(r.b2[0],right);eq(r.b2[1],right);eq(r.a2[1],0)
  log({name:'thin',s,trueMaximumSquared:right,intersectionSquared:'36/3125'})
}
for(const [a,b] of [[0,2],[1,3],[0,4],[1,4],[2,4],[3,4]]){
 const M=model(cfg.bent,1),E=enumerate(independent(cfg.bent,1))
 const options=[]
 for(const present of [false,true]){
    const edge={a,b,present},t=filtered(E,edge)
    const result=range(M,[0,0,'256/25'],'1/20',12,edge)
    if(!t.length)assert.equal(result.status,'no-compatible-triangulation')
    else {
       witness(t,result.near.triangles);witness(t,result.far.triangles)
       eq(result.b2[1],opt(t,Object.fromEntries(Object.entries(result.weights).map(([f,w])=>[f,w.low[1]])),max))
    }
    options.push(result.status);counts.edgeAnswers++
 }
 log({name:'edge-membership',edge:id(a,b),no:options[0],yes:options[1]})
}
// Radial stationary point at an interior circle. A tall query can
// invalidate the strictly convex dual. The primal radial method remains valid.
const R={p:[[-4,-3],[4,-3],[0,5]].map(t=>t.map(q)),l:[Z,Z],t:q(10),c:q('1/2')}
const ring=distance2(R,[0,0,12].map(q))
eq(ring[0],3);eq(ring[1],3)
for(const bound of [0,1,3,6,12]){
 const b=range(model(cfg.bent),[0,0,'256/25'],'1/20',bound)
 assert(b.b2[0].le(proof.start.b2[1])&&q(proof.start.b2[0]).le(b.b2[1]))
}
log({status:'PASS',...counts})
