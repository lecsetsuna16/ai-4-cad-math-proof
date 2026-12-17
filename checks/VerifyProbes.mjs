// Verifies a saved file WITHOUT loading the selector or using Z3 Optimize.
// Node >=18. All lengths are rational micrometres. Z3 for satisfiability only.
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {spawnSync} from 'node:child_process'
const read=f=>JSON.parse(readFileSync(f,'utf8').replace(/^\uFEFF/,''))
const input=read(process.argv[3]??new URL('Experiments-11.json',import.meta.url))
const data=read(process.argv[2]??new URL('Probes-11.json',import.meta.url))
const exe=process.env.Z3_PATH||process.env.Z3||'z3'
const ver=spawnSync(exe,['-version'],{encoding:'utf8'})
if(ver.error)throw ver.error
const log=o=>console.log(JSON.stringify(o))
log({node:process.version,solver:ver.stdout.trim(),mode:'independent QF_LRA satisfiability + exact rational witnesses'})
const gcd=(n,d)=>d?gcd(d,n%d):n<0n?-n:n
class Q {
 constructor(n,d=1n){
   if(n instanceof Q)return n
   if(typeof n!=='bigint'){
     assert(/^-?\d+(\/\d+)?$/.test(String(n)))
     const t=String(n).split('/')
     d=BigInt(t[1]??1);n=BigInt(t[0])
   }
   assert(d!==0n)
   const k=gcd(n,d)*(d<0n?-1n:1n)
   this.n=n/k;this.d=d/k
 }
 add(b){b=q(b);return new Q(this.n*b.d+this.d*b.n,this.d*b.d)}
 neg(){return new Q(-this.n,this.d)}
 sub(b){return this.add(q(b).neg())}
 times(b){b=q(b);return new Q(this.n*b.n,this.d*b.d)}
 div(b){b=q(b);return new Q(this.n*b.d,this.d*b.n)}
 abs(){return this.n<0n?this.neg():this}
 lt(b){return this.sub(b).n<0n}
 le(b){return this.sub(b).n<=0n}
 eq(b){return this.sub(b).n===0n}
 toString(){return ''+this.n+(this.d===1n?'':'/'+this.d)}
 smt(){const v=this.n<0n?'(- '+(-this.n)+')':''+this.n;return this.d===1n?v:'(/ '+v+' '+this.d+')'}
}
const q=x=>new Q(x),N=x=>q(x).smt(),plus=(a,b)=>q(a).add(b)
const min=(a,b)=>q(a).le(b)?q(a):q(b),max=(a,b)=>q(a).le(b)?q(b):q(a)
const dot=(a,b)=>a.map((v,i)=>q(v).times(b[i])).reduce(plus)
const inside=(x,[l,h])=>q(l).le(x)&&q(x).le(h)
const basis=(d,u)=>[q(1),q(u),...d.knots.map(t=>q(u).sub(t).abs())]
const nodes=d=>[d.commands[0],...d.knots,d.commands[1]]
const c=(d,u,x)=>dot(basis(d,u),x)
const sense=(d,[u,z],x)=>max(0,q(d.h).sub(c(d,u,x).sub(z).abs()))
const delta=(d,x,y)=>nodes(d).map(u=>c(d,u,x).sub(c(d,u,y)).abs()).reduce(max)
const corners=d=>d.bounds.reduce((vs,axis)=>vs.flatMap(x=>axis.map(t=>[...x,t])),[[]])
function box(d,u){
 const values=corners(d).map(x=>c(d,u,x))
 return [values.reduce(min),values.reduce(max)]
}
function prior(d,s){
 const U=nodes(d)
 assert(d.bounds.length===U.length&&s.rank===U.length)
 assert.deepEqual(d.rail,[0,80000])
 assert(d.eps>0&&d.noise>0&&d.h>=0&&d.h<=10000)
 assert(U.every((t,i)=>!i||q(U[i-1]).lt(t)))
 const V=U.map(u=>basis(d,u))
 const ranges=U.map(u=>box(d,u))
 assert(ranges.every(([l,h])=>q(d.h).le(l)&&h.le(80000-d.h)))
 assert.deepEqual(ranges.map(r=>r.map(String)),s.ranges)
 // Inverse by cofactors, independently of the selector's elimination.
 const skip=(A,i,j)=>A.filter((_,k)=>k!==i).map(r=>r.filter((_,k)=>k!==j))
 const det=A=>A.length?A[0].map((a,j)=>a.times(j%2?-1:1).times(det(skip(A,0,j)))).reduce(plus):q(1)
 const t=det(V)
 assert(!t.eq(0))
 const inv=V.map((r,i)=>r.map((_,j)=>det(skip(V,j,i)).times((i+j)%2?-1:1).div(t)))
 const r=inv.map((a,i)=>q(d.bounds[i][1]).sub(d.bounds[i][0]).div(a.map(x=>x.abs()).reduce(plus))).reduce(min)
 assert(r.eq(s.radius)&&q(0).lt(r))
 assert.deepEqual(V.map((a,i)=>a.every((v,j)=>!v.times(inv[j][i]).lt(0))),s.aligned)
}
const lin=(coefs,x)=>'(+ '+coefs.map((a,i)=>'(* '+N(a)+' '+x[i]+')').join(' ')+')'
const abs=x=>'(ite (< '+x+' 0) (- '+x+') '+x+')'
const OR=vs=>'(or '+vs.join(' ')+')'
const variable=(v,[l,r])=>'(declare-const '+v+' Real)\n(assert (<= '+N(l)+' '+v+' '+N(r)+'))'
const queries=new Set()
let pairs=0,masters=0,proved=0
function unsat(lines){
 const smt=['(set-logic QF_LRA)',...lines,'(check-sat)'].join('\n')
 if(queries.has(smt))return
 const r=spawnSync(exe,['-smt2','-in'],{input:smt,encoding:'utf8',timeout:30000})
 if(r.error)throw r.error
 assert.equal(r.status,0,r.stdout+r.stderr)
 assert.equal(r.stdout.trim(),'unsat','failed exclusion:\n'+smt)
 queries.add(smt)
}
function verifyPair(d,p,S){
 assert([p.x,p.y].every(x=>x.length===d.bounds.length&&x.every((v,i)=>inside(v,d.bounds[i]))))
 const g=delta(d,p.x,p.y)
 if('norm' in p)assert(g.eq(p.norm))
 assert(min(d.h,g).eq(p.D))
 for(const action of S){
    assert(inside(action[0],d.commands)&&inside(action[1],d.rail))
    const a=sense(d,action,p.x),b=sense(d,action,p.y)
    const y=a.add(b).div(2)
    assert(a.sub(y).abs().le(d.noise)&&b.sub(y).abs().le(d.noise))
 }
 pairs++
}
// Alternate indistinguishability identity. The search uses literal tents.
// Here a pair overlaps iff the centres are close, they nearly reflect
// across the probe, or both lie in the low-response part of the tent.
function verifyMax(d,S,p){
 verifyPair(d,p,S)
 const X=d.bounds.map((_,i)=>'a'+i),Y=d.bounds.map((_,i)=>'b'+i)
 const lines=[X,Y].flatMap(t=>t.map((v,i)=>variable(v,d.bounds[i])))
 const r=N(2*d.noise),w=N(d.h-2*d.noise)
 for(const [u,z] of S){
   const a=lin(basis(d,u),X),b=lin(basis(d,u),Y)
   const outside=v=>'(>= '+abs('(- '+v+' '+N(z)+')')+' '+w+')'
   lines.push('(assert '+OR(['(<= '+abs('(- '+a+' '+b+')')+' '+r+')',
    '(<= '+abs('(- (+ '+a+' '+b+') '+N(q(z).times(2))+')')+' '+r+')',
    '(and '+outside(a)+' '+outside(b)+')'])+')')
 }
 lines.push('(assert '+OR(nodes(d).map(u=>'(> '+abs('(- '+lin(basis(d,u),X)+' '+lin(basis(d,u),Y)+')')+' '+N(p.norm)+')'))+')')
 unsat(lines);proved++
}

// Check each finite master optimum via strict satisfiability and the
// analytic width of the moving prior. No vertex expansion in this check.
const rowS=(d,u)=>['1',u,...d.knots.map(t=>abs('(- '+u+' '+N(t)+')'))]
function actionVars(d,n,ramp){
 const U=Array.from({length:n},(_,i)=>'u'+i)
 const L=U.map(u=>variable(u,d.commands))
 const sizes=d.bounds.map(([a,b])=>q(b).sub(a))
 if(ramp)for(const u of U)L.push('(assert (<= '+lin(sizes,rowS(d,u).map(abs))+' '+N(d.h)+'))')
 return {U,L}
}
function master(d,t,W){
 const ramp=t.proposal[0].length===2
 const {U,L}=actionVars(d,t.proposal.length,ramp)
 const us=t.proposal.map(probe=>probe[0])
 assert(us.every(u=>inside(u,d.commands)))
 if(ramp){
   assert.deepEqual(t.proposal,t.tests)
   for(const [u,z] of t.tests){
     const [l,h]=box(d,u)
     assert((h.le(z)&&q(z).sub(l).le(d.h))||(q(z).le(l)&&h.sub(z).le(d.h)))
   }
 }else{
   const lift=[]
   for(const u of us){
     const [l,h]=box(d,u)
     const step=q(d.h).sub(2*d.noise)
     assert(q(0).lt(step))
     for(let z=l;z.add(2*d.noise).lt(h);z=z.add(step))lift.push([u,String(z)])
   }
   assert.deepEqual(t.tests,lift)
 }
 const actual=W.map(p=>us.map(u=>c(d,u,p.x).sub(c(d,u,p.y)).abs().div(p.norm)).reduce(max)).reduce(min)
 assert(actual.eq(t.score))
 for(const p of W){
   const diff=p.x.map((a,j)=>q(a).sub(p.y[j]))
   const s=N(q(p.norm).times(t.score))
   L.push('(assert '+OR(U.map(u=>'(> '+abs(lin(diff,rowS(d,u)))+' '+s+')'))+')')
 }
 unsat(L);masters++
}
function runTest(name,s){
 const spec=input[name],d=s.domain
 assert.deepEqual(d,spec.domain);assert.equal(s.limit,spec.limit)
 const counts=[pairs,masters,proved,queries.size]
 prior(d,s.prior);verifyMax(d,[],s.empty)
 const T=2*d.eps,r=2*d.noise
 for(const run of s.attempts??[]){
    if(run.reason==='no-common-ramp'){
      unsat(actionVars(d,1,true).L);continue
    }
    verifyMax(d,[],run.seed)
    const W=[run.seed]
    for(const t of run.trace){
      master(d,t,W);verifyMax(d,t.tests,t.worst);W.push(t.worst)
    }
    assert(run.trace.some(t=>JSON.stringify(t.tests)===JSON.stringify(run.best.tests)&&
     JSON.stringify(t.worst)===JSON.stringify(run.best.worst)))
    assert(run.trace.every(t=>q(run.best.worst.norm).le(t.worst.norm)))
    if(run.reason==='noise-floor')assert(q(run.best.worst.D).le(r))
    else if(run.reason==='gain-bracket')assert(q(run.trace.at(-1).score).sub(q(r).div(run.best.worst.norm)).le(spec.options?.gapTol??'1/1000'))
    else assert.equal(run.reason,'iteration-limit')
 }
 let chosen=s.attempts?.at(-1).best??{tests:[],worst:s.empty}
 for(const t of s.trim??[]){
   const k=chosen.tests.findIndex(v=>JSON.stringify(v)===JSON.stringify(t.probe))
   assert(k>=0);assert.deepEqual(t.tests,chosen.tests.filter((_,i)=>i!==k))
   verifyMax(d,t.tests,t.worst)
   assert.equal(q(t.worst.D).le(chosen.worst.D),t.drop)
   if(t.drop)chosen=t
 }
 switch(s.status){
 case 'enough': {
   assert.deepEqual(chosen.tests,s.tests)
   assert.equal(chosen.worst.D,s.D)
   assert(q(s.D).le(T)&&s.tests.length<=s.limit&&q(s.radius).times(2).eq(s.D))
   assert.equal(s.actions.measurements,s.tests.length)
   assert.equal(s.actions.nonzeroTrials,new Set(s.tests.map(v=>v[0]).filter(x=>!q(x).eq(0))).size)
   if(s.tests.length){
     assert.equal(s.remove.length,s.tests.length)
     s.remove.forEach((t,i)=>{
       assert.deepEqual(s.tests.filter((_,j)=>i!==j),t.tests)
       verifyMax(d,t.tests,t.worst)
     })
     const ranges=s.prior.ranges,L=ranges.map(x=>x[0]).reduce(min),H=ranges.map(x=>x[1]).reduce(max)
     const uniform=s.tests.map(([u],i)=>[u,String(q(L).add(q(H).sub(L).times(2*i+1).div(2*s.tests.length)))])
     assert.deepEqual(uniform,s.uniform.tests);verifyMax(d,s.uniform.tests,s.uniform.worst)
     if(spec.reuse){
       assert.deepEqual(s.reuse.tests,data[spec.reuse].tests)
       verifyMax(d,s.reuse.tests,s.reuse.worst)
     }
   }
   break
 }
 case 'budget-excluded':
   assert(q(T).lt(s.prior.radius)&&T<d.h&&s.limit<s.prior.rank&&s.lower===s.prior.rank)
   break
 case 'all-probes-impossible':
   verifyPair(d,s.common,[])
   assert(q(T).lt(s.common.D)&&q(s.common.D).le(r))
   break
 case 'search-inconclusive':
   assert(!s.tests);break // no infeasibility claim
 default:assert.fail('unrecognized status')
 }
 const n=[pairs,masters,proved,queries.size].map((v,i)=>v-counts[i])
 log({name,status:s.status,actions:s.actions,D:s.D,deletedD:s.remove?.map(x=>x.worst.D),uniformD:s.uniform?.worst.D,reuseD:s.reuse?.worst.D,pairs:n[0],masterChecks:n[1],maxChecks:n[2],newUnsatChecks:n[3]})
}
assert.deepEqual(Object.keys(data).sort(),Object.keys(input).sort())
for(const [name,s] of Object.entries(data))runTest(name,s)
// Arithmetic for the separate coding proof. Areas in square micrometres.
const core=2*2380*1580,w=80
const outer=2*2400*1600+2*w*(4000+4000)+4*w*w
const lower=Math.ceil(core/w**2),upper=Math.floor(outer/w**2)
assert(2**10<lower&&lower<=upper&&upper<=2**11)
log({coding:'two exact command positions, +/-10 um each, 50 um answer',core,outer,lower,upper,bits:11})
log({status:'PASS',pairs,masterChecks:masters,maxChecks:proved,uniqueUnsatChecks:queries.size})
