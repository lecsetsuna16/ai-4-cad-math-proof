// Independent certificate check for Sections-12.json.
// Shares rational arithmetic only. Uses divided differences, determinants
// and collocation identities, not the synthesis code.
import {q} from './SectionMath.mjs'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
const read=p=>JSON.parse(readFileSync(p,'utf8').replace(/^\uFEFF/,''))
const P=read(process.argv[3]??new URL('Sections-12.json',import.meta.url))
const plan=read(process.argv[2]??new URL('SectionProof-12.json',import.meta.url))
const examples=Object.fromEntries(readFileSync(new URL('../evidence/Decoder-12.jsonl',import.meta.url),'utf8')
 .replace(/^\uFEFF/,'').trim().split(/\r?\n/).map(line=>{const d=JSON.parse(line);return [d.case,d]}))
const a=q(P.A),m=q(P.m),g=q(P.slope),eta=q(P.noise),eps=q(P.eps),H=q(P.H)
const zero=q(0),one=q(1),log=x=>console.log(JSON.stringify(x))
const idx=n=>[...Array(n).keys()]
const add=(x,y)=>q(x).add(y),sub=(x,y)=>q(x).sub(y)
const max=(x,y)=>q(x).le(y)?q(y):q(x),min=(x,y)=>q(x).le(y)?q(x):q(y)
const eq=(x,y)=>assert(q(x).eq(y),String(x)+' != '+String(y))
function same(a,b){assert.equal(a.length,b.length);a.forEach((x,i)=>eq(x,b[i]))}
const product=(r,t)=>r.flatMap(a=>t.map(b=>q(a).mul(b)))
const calc=(r,t)=>r.map((x,i)=>q(x).mul(t[i])).reduce(add,zero)
const ordered=(x,y,z)=>q(x).le(y)&&q(y).le(z)
// Normalized second degree B-splines by third divided differences
// of the positive part squared.
function basis(T,s){
 const b=idx(T.length-3).map(i=>{
   const t=T.slice(i,i+4).map(q)
   const sum=t.map((v,j)=>{
      const d=t.filter((_,k)=>j!==k).reduce((z,t)=>z.mul(v.sub(t)),one)
      return max(0,v.sub(s)).sq().div(d)
   }).reduce(add)
   return t[3].sub(t[0]).mul(sum)
 })
 assert(b.every(x=>zero.le(x))&&b.reduce(add).le(1))
 return b
}
function control(B,u){
 if(!B.edit){eq(u,0);return [one]}
 const [l,r]=B.edit
 assert(ordered(l,u,r))
 return [sub(r,u).div(sub(r,l)),sub(u,l).div(sub(r,l))]
}
function feat(B,s){
 return product(control(B,s.u),product(basis(B.X,s.x),basis(B.Y,s.y)))
}
const minor=(M,i,j)=>M.filter((_,k)=>k!==i).map(r=>r.filter((_,k)=>k!==j))
function det(M){
 return M.length===0?one:M[0].map((x,j)=>x.mul(j%2?-1:1).mul(det(minor(M,0,j)))).reduce(add)
}
function cost(M){
 const D=det(M).abs()
 if(D.eq(0))return null
 return M[0].map((_,j)=>M.map((_,i)=>det(minor(M,i,j)).abs()).reduce(add)).reduce(max).div(D)
}
let combinations=0,knotChecks=0,collisions=0,fields=0
function table(record,evaluate,n){
 assert.equal(record.nodes.length,n)
 const mat=record.nodes.map(evaluate)
 mat.forEach((r,i)=>same(r,record.M[i]))
 for(let i=0;i<n;i++)for(let j=0;j<n;j++)
   eq(calc(mat[i],record.V.map(t=>t[j])),+(i===j))
 const b=cost(mat)
 assert(b);eq(b,record.cost)
 return b
}
function grid(T,n){
 return T.slice(0,-1).flatMap((l,i)=>idx(n).map(j=>q(l).mul(n-j).add(q(T[i+1]).mul(j)).div(n))).slice(1)
}
function best(points,k,evaluate,counters){
 const rows=points.map(evaluate)
 let trials=0,good=0,small=null
 function visit(M,start){
   if(M.length===k){
     trials++
     const v=cost(M)
     if(v){good++;small=small===null?v:min(small,v)}
   }else for(let i=start;i<points.length;i++)visit([...M,rows[i]],i+1)
 }
 visit([],0);assert(small)
 assert.deepEqual([points.length,trials,good],counters)
 combinations+=trials
 return small
}
function pools(B,n){
 const us=B.edit?idx(n+1).map(i=>q(B.edit[0]).mul(n-i).add(q(B.edit[1]).mul(i)).div(n)):[zero]
 return [us,grid(B.X,n),grid(B.Y,n)]
}
// Insert one knot into the x direction and transfer all input coefficient
// vectors linearly. Three exact tests per interval prove equality of
// the degree-two polynomial pieces.
function knotInsertion(T){
 const v=add(T[2],T[3]).div(2),R=[...T.slice(0,3),v,...T.slice(3)].map(q)
 const n=T.length-3
 assert(n>=3)
 let checks=0
 for(let i=0;i<n;i++){
   const c=idx(n).map(j=>q(+(i===j)))
   const d=idx(n+1).map(j=>{
     if(j===0)return c[0]
     if(j>=3)return c[j-1]
     const w=v.sub(T[j]).div(sub(T[j+2],T[j]))
     return c[j].mul(w).add(c[j-1].mul(one.sub(w)))
   })
   for(let k=0;k<R.length-1;k++)for(const j of [1,2,3]){
     const s=R[k].mul(4-j).add(R[k+1].mul(j)).div(4)
     eq(calc(basis(T,s),c),calc(basis(R,s),d))
     checks++
   }
 }
 knotChecks+=checks
 return {knot:v,identities:checks}
}
function check(name,S){
 const B=P.cases[name],X=B.X,Y=B.Y,nx=X.length-3,ny=Y.length-3,nu=B.edit?2:1
 const c0=collisions,k0=combinations
 const {G,L,K,rho,d2,shift}=Object.fromEntries(Object.entries(S.geom).map(([k,v])=>[k,q(v)]))
 assert([G,L,K,rho,m,a,eps,eta].every(x=>zero.lt(x)))
 assert(a.lt(H)&&a.lt(m)&&zero.le(g))
 eq(m.mul(g),shift);eq(m.sq().mul(g.sq().add(1)),d2)
 if(B.edit)assert(q(B.edit[0]).lt(B.edit[1]))
 const W=[X,Y].map((T,i)=>{
   assert((i===0?shift:zero).lt(T[0])&&q(T.at(-1)).lt(P.plate[i]))
   const w=T.slice(1).map((v,i)=>sub(v,T[i])).reduce(min)
   assert(zero.lt(w));return w
 })
 assert(q(4).div(W[0].sq()).add(q(4).div(W[1].sq())).le(G.sq()))
 assert(a.mul(G).le(L)&&g.add(L).sq().add(1).le(K.sq()))
 assert(m.mul(L).le(rho)&&a.sq().add(m.mul(L).sq()).le(rho.sub(m.mul(L)).sq()))
 const evals=[u=>control(B,u),x=>basis(X,x),y=>basis(Y,y)]
 const counts=[nu,nx,ny],axes=[S.U,S.X,S.Y]
 const N=axes.map((e,i)=>table(e,evals[i],counts[i])).reduce((x,y)=>x.mul(y))
 for(const [i,set] of pools(B,S.n).entries())
    assert(axes[i].nodes.every(u=>set.some(v=>v.eq(u))))
 assert.deepEqual(S.history.map(r=>r.n),P.refine)
 for(const it of S.history){
   const score=pools(B,it.n).map((v,i)=>best(v,counts[i],evals[i],it.trials[i])).reduce((x,y)=>x.mul(y))
   eq(score,it.quality.N);assert(N.le(score))
 }
 const mu=one.div(N).sub(G.mul(rho))
 eq(S.quality.N,N);eq(S.quality.mu,mu)
 assert(zero.lt(mu)&&K.mul(eta).le(eps.mul(mu)))
 eq(S.quality.C,K.div(mu));eq(S.quality.answer,K.mul(eta).div(mu))
 assert(S.status==='certified'&&S.quality.pass)
 const lower=a.mul(2).div(N.mul(K))
 eq(S.worstLower,lower);assert(eps.mul(2).lt(lower))
 function station(t){
   assert(ordered(shift,t.x,P.plate[0])&&ordered(0,t.y,P.plate[1]))
   same(t.point,[sub(t.x,shift),t.y,H.add(g.mul(t.x)).add(m)])
   const [px,py,z]=t.point
   assert(H.add(g.mul(px)).add(a).lt(z)&&ordered(0,py,P.plate[1]))
   return feat(B,t)
 }
 const T=S.tests
 assert.equal(T.length,nx*ny*nu)
 let index=0
 for(const u of S.U.nodes)for(const x of S.X.nodes)for(const y of S.Y.nodes){
   const v=T[index++];same([v.u,v.x,v.y],[u,x,y]);station(v)
 }
 // Independent decoder bound. Avoid square-root rounding by using
 // sqrt(B+e) <= sqrt(B)+e/(2 sqrt(B)), B=25/4 in this test suite.
 const demo=examples[name]
 assert(demo&&g.sub(L).le(1)&&q('2/3').le(g.sub(L)))
 eq(d2,'25/4')
 const beta=m.mul(L).sq()
 assert(eta.mul(2).sq().le(d2.sub(m.mul(2).mul(a)).sub(beta)))
 const gridError=q('1/2000')
 const V=axes.reduce((M,col)=>M.flatMap(r=>col.V.map(t=>product(r,t))),[[one]])
 const v=demo.readings.map(q)
 assert(v.length===T.length&&demo.truth.length===T.length&&demo.truth.every(c=>q(c).abs().le(a)))
 const A=T.map(t=>feat(B,t).reduce(add).mul(a))
 const mid=T.map((t,i)=>{
   const value=calc(feat(B,t),demo.truth),w=v[i]
   assert(eta.le(w))
   assert(w.sub(eta).sq().le(d2.sub(m.mul(2).mul(value)).sub(beta)))
   assert(d2.add(value.sq()).sub(m.mul(2).mul(value)).le(w.add(eta).sq()))
   return d2.sub(w.sq()).sub(eta.sq()).add(A[i].sq().sub(beta).div(2)).div(m.mul(2))
 })
 const caps=A.map(t=>q('5/2').add(m.mul(2).mul(t).add(t.sq()).div(5)).add(eta))
 const radii=arr=>V.map(row=>row.map((v,i)=>v.abs().mul(beta.add(A[i].sq()).div(m.mul(4)).add(arr[i].mul(eta).div(m)))).reduce(add).add(gridError))
 const radiiActual=radii(v)
 const direct=radii(caps).reduce(max).mul('5/6')
 assert(direct.le(eps)&&q(demo.uniformBound).le(direct))
 eq(demo.readingBound,radiiActual.reduce(max).mul('5/6'))
 V.forEach((r,j)=>{
   const val=min(a,max(a.neg(),calc(r,mid))),out=q(demo.theta[j])
   assert(val.sub(out).abs().le(gridError)&&out.abs().le(a))
   assert(out.sub(demo.truth[j]).abs().le(radiiActual[j]))
 })
 log({decoder:name,upperIndependent:direct.show(),replayed:v.length})
 function band(b,v){
   const [lo,hi,mid]=[b.lo,b.hi,b.common].map(q)
   assert(ordered(0,lo,hi))
   assert(lo.sq().le(d2.sub(m.mul(v).mul(2)).sub(m.mul(L).sq())))
   assert(d2.add(v.sq()).add(m.mul(v).mul(2)).le(hi.sq()))
   assert(hi.sub(mid).le(eta)&&mid.sub(lo).le(eta)&&b.ok)
 }
 band(S.nullBand,zero);assert(S.minimal)

 function checkPair(w,sites,wholeLine=false){
    const v=q(w.v)
    assert(w.status==='collision'&&w.other==='negative of one'&&zero.le(v))
    assert(w.one.length===nx*ny*nu&&w.one.every(x=>q(x).abs().le(a)))
    const maxSeen=sites.map(s=>calc(station(s),w.one).abs()).reduce(max,zero)
    eq(maxSeen,v);band(w.box,v)
    if(wholeLine){
      for(const s of sites)for(let j=0;j<ny;j++){
        const mix=product(control(B,s.u),basis(X,s.x))
        eq(calc(mix,mix.map((_,k)=>w.one[ny*k+j])),0)
      }
      eq(v,0)
    }
    const t=w.future
    assert(ordered(0,t.x,P.plate[0])&&ordered(0,t.y,P.plate[1]))
    const h=calc(feat(B,t),w.one)
    eq(t.z,H.add(g.mul(t.x)).add(h))
    assert(zero.lt(h)&&eps.mul(2).lt(t.gap))
    eq(h.mul(2),K.mul(t.gap))
    fields+=sites.length;collisions++
    return q(t.gap)
 }
 const audit=S.audit
 assert.equal(audit.drop.length,T.length);assert.equal(audit.lines.length,nx*nu)
 const drop=audit.drop.map((w,i)=>checkPair(w,T.filter((_,j)=>j!==i)))
 for(const [i,t] of audit.lines.entries()){
    eq(t.u,S.U.nodes[Math.floor(i/nx)]);eq(t.x,S.X.nodes[i%nx])
    checkPair(t.alias,T.filter(v=>!q(v.u).eq(t.u)||!q(v.x).eq(t.x)),true)
 }
 function comparison(r){return checkPair(r.witness,r.sites)}
 for(const t of [audit.regular,audit.chebyshev]){
   assert(t.sites.length===T.length)
   t.sites.forEach((v,i)=>{
    const j=i%ny,k=Math.floor(i/ny)%nx
    eq(v.u,T[i].u)
    if(t===audit.regular){
      eq(v.x,q(P.plate[0]).sub(shift).mul(2*k+1).div(2*nx).add(shift))
      eq(v.y,q(P.plate[1]).mul(2*j+1).div(2*ny))
    }else{
      // Three and two Chebyshev nodes. Check the rounded physical
      // positions using the squares of the exact cosine values.
      assert.equal(nx,3);assert.equal(ny,2)
      for(const [pos,T,i,n] of [[v.x,X,k,nx],[v.y,Y,j,ny]]){
       const half=sub(T.at(-1),T[0]).div(2),mid=add(T[0],half)
       const absdiff=sub(pos,mid).abs()
       if(n===3&&i===1){eq(absdiff,0);continue}
       assert((i===0)===q(pos).lt(mid))
       const r2=half.sq().mul(n===3?'3/4':'1/2')
       assert(absdiff.sub('1/2000').sq().le(r2)&&r2.le(absdiff.add('1/2000').sq()))
      }
    }
   })
 }
 const regular=comparison(audit.regular),cheb=comparison(audit.chebyshev)
 if(B.reuse)assert.deepEqual(audit.reused.sites,plan[B.reuse].tests)
 if(B.edit)assert(audit.noEdit.sites.every(t=>q(t.u).eq(0)))
 const reused=B.reuse?comparison(audit.reused):null,noEdit=B.edit?comparison(audit.noEdit):null
 const show=t=>t?.show()
 log({case:name,points:T.length,lines:audit.lines.length,x:S.X.nodes,y:S.Y.nodes,u:S.U.nodes,N:N.show(),mu:mu.show(),K:K.show(),rho:rho.show(),errorUpper:K.mul(eta).div(mu).show(),taskLower:lower.show(),missingOneAtLeast:drop.reduce(min).show(),regular:show(regular),cheb:show(cheb),reused:show(reused),noEdit:show(noEdit),knotInsertion:knotInsertion(X),collisions:collisions-c0,axisChoices:combinations-k0})
}
assert.deepEqual(Object.keys(P.cases),Object.keys(plan))
for(const key of Object.keys(P.cases))check(key,plan[key])
// Constants in the out-of-prior, noiseless counterexample, separately.
const R=q('1/5'),r=q('1/8'),a0=q('1/25'),d0sq=m.sq().mul(g.sq().add(1))
assert(R.sq().lt(m.mul(2).mul(a0)))
assert(r.sq().mul(g.sq().add(1)).le(a.sub(a0).sq())&&eps.mul(2).lt(r))
log({hidden:{rimSqMax:d0sq.add(R.sq()),deepSqMin:d0sq.add(m.mul(2).mul(a0)),futureAtLeast:r}})
log({status:'PASS',combinations,collisions,pointConstraints:fields,knotChecks})
