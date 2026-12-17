// Blind, nonadaptive, worst-case experiment design. Lengths in micrometres.
// Node >=18 and Z3, no third-party JS dependencies. Exact rational replay.
// See Research-11.md. No part of the selector is passed a true specimen.
import assert from 'node:assert/strict'
import {spawnSync} from 'node:child_process'
import {readFileSync,writeFileSync} from 'node:fs'
const exe=process.env.Z3_PATH||process.env.Z3||'z3'
let calls=0
const seq=n=>Array.from({length:n},(_,i)=>i)
function run(input){
  calls++
  const r=spawnSync(exe,['-in','-smt2'],{input,encoding:'utf8',timeout:30000,maxBuffer:1<<22})
  if(r.error)throw r.error
  if(r.status!==0)throw Error(r.stdout.slice(0,700)+r.stderr)
  return r.stdout.trim()
}
const gcd=(a,b)=>b?gcd(b,a%b):a<0n?-a:a
// Values exchanged between oracles are canonical integer or n/d strings.
function ratio(n,d=1n){
  assert(d!==0n)
  if(d<0n){n=-n;d=-d}
  const g=gcd(n,d); n/=g;d/=g
  return d===1n?String(n):n+'/'+d
}
const pair=x=>{const [n,d='1']=String(x).split('/');return [BigInt(n),BigInt(d)]}
const sum=(x,y)=>{const [a,b]=pair(x),[c,d]=pair(y);return ratio(a*d+c*b,b*d)}
const neg=x=>{const [a,b]=pair(x);return ratio(-a,b)}
const sub=(x,y)=>sum(x,neg(y))
const mul=(x,y)=>{const [a,b]=pair(x),[c,d]=pair(y);return ratio(a*c,b*d)}
const div=(x,y)=>{const [a,b]=pair(x),[c,d]=pair(y);return ratio(a*d,b*c)}
const le=(x,y)=>pair(sub(x,y))[0]<=0n
const lt=(x,y)=>!le(y,x)
const min=(x,y)=>String(le(x,y)?x:y),max=(x,y)=>String(le(x,y)?y:x)
const abs=x=>max(x,neg(x))
const num=x=>{const [a,b]=pair(x);const n=a<0n?'(- '+(-a)+')':String(a)
  return b===1n?n:'(/ '+n+' '+b+')'}
function model(s){
  const toks=s.match(/[()]|[^\s()]+/g);let k=0
  function parse(){
    if(toks[k]!=='(')return toks[k++]
    const out=[];k++
    while(k<toks.length&&toks[k]!==')')out.push(parse())
    k++;return out
  }
  function rat(v){
    if(Array.isArray(v)){
      if(v[0]==='-')return neg(rat(v[1]))
      if(v[0]==='/')return div(rat(v[1]),rat(v[2]))
      throw Error('unexpected numeral '+v)
    }
    assert(/^-?\d+(\.\d+)?$/.test(v),v)
    const [i,j='']=v.split('.')
    return ratio(BigInt(i+j),10n**BigInt(j.length))
  }
  assert.equal(parse(),'sat')
  return Object.fromEntries(parse().map(([v,x])=>[v,rat(x)]))
}
const f=(op,...xs)=>'('+op+' '+xs.join(' ')+')'
const Plus=(...xs)=>f('+',...xs),Sub=(a,b)=>f('-',a,b),Scale=(x,s)=>f('*',num(x),s)
const If=(c,x,y)=>f('ite',c,x,y),Abs=x=>If(f('>=',x,0),x,f('-',x))
const Pos=x=>If(f('>=',x,0),x,0)
const real=x=>'(declare-const '+x+' Real)'
const check=p=>'(assert '+p+')'
const span=(v,[lo,hi])=>check(f('and',f('<=',num(lo),v),f('<=',v,num(hi))))
function solve(lines,objective,vars){
 const s=run([...lines,'(maximize '+objective+')','(check-sat)','(get-value ('+vars.join(' ')+'))'].join('\n'))
 return model(s)
}
const header=()=>['(set-logic QF_LRA)','(set-option :produce-models true)']
// A motion is a linear combination of 1,u,|u-c1|,... with known switches.
// The inputs are the complete prior, physical stroke and axial rail limits.
// Fixed design, unknown action: no command tuple and no candidate grid.
function centerAtDesign(d,x,u){
 const terms=[num(x[0]),Scale(x[1],u)]
 for(const [i,c] of d.knots.entries())terms.push(Scale(x[i+2],Abs(Sub(u,num(c)))))
 return Plus(...terms)
}
function row(d,u){return ['1',String(u),...d.knots.map(c=>abs(sub(u,c)))]}
const centerAtAction=(d,x,u)=>Plus(...row(d,u).map((a,i)=>Scale(a,x[i])))
const centerNum=(d,x,u)=>row(d,u).reduce((s,a,i)=>sum(s,mul(a,x[i])),'0')
const sensorNum=(d,x,[u,z])=>max(0,sub(d.h,abs(sub(z,centerNum(d,x,u)))))
const contrast=(d,p,s)=>abs(sub(sensorNum(d,p.x,s),sensorNum(d,p.y,s)))
const tent=(d,c,z)=>Pos(Sub(num(d.h),Abs(Sub(z,c))))
// Generate a subset of actions that preserve every centre difference.
// The whole prior lies on a common linear branch. Each piece is found by
// evaluating the known motion formula on parameter-box vertices.
function ramps(d,u,z){
 const corners=d.bounds.reduce((rows,axis)=>rows.flatMap(a=>axis.map(x=>[...a,x])),[[]])
 const centres=corners.map(x=>centerAtDesign(d,x,u))
 const sides=[1,-1].map(dir=>f('and',...centres.map(c=>{
   const t=dir===1?Sub(c,z):Sub(z,c)
   return f('and',f('>=',t,0),f('<=',t,num(d.h)))
 })))
 return f('or',...sides)
}
// Search over the entire continuous experiment space. Only the finite
// witness list, not an unknown object or the verifier's worst commands,
// enters this optimization. Reposition all probes at every update.
function master(d,W,k,ramp){
 const L=header(),t='contrast'
 L.push(real(t),span(t,[0,1]))
 const uv=seq(k).map(i=>['u'+i,'z'+i])
 for(const [i,[u,z]] of uv.entries()){
   L.push(real(u),real(z),span(u,d.commands),span(z,d.rail))
   if(ramp)L.push(check(ramps(d,u,z)))
   if(i)L.push(check(f('<=',uv[i-1][0],u))) // permutation symmetry only
 }
 for(const p of W)L.push(check(f('or',...uv.map(([u,z])=>f('>=',Abs(Sub(centerAtDesign(d,p.x,u),centerAtDesign(d,p.y,u))),Scale(p.norm,t))))))
 const r=solve(L,t,[t,...uv.flat()])
 const tests=uv.map(([u,z])=>[r[u],r[z]])
 const score=W.map(p=>div(tests.map(([u])=>abs(sub(centerNum(d,p.x,u),centerNum(d,p.y,u)))).reduce(max),p.norm)).reduce(min)
 assert.equal(score,r[t])
 return {tests,score}
}
// Verification oracle. It constructs the exact response-difference norm
// from the endpoints of each supplied affine piece. This is not a list
// of measurement commands for the master.
function program(d,S){
 const X=d.bounds.map((_,i)=>'x'+i),Y=d.bounds.map((_,i)=>'y'+i)
 const L=header()
 for(const v of [X,Y])v.forEach((z,i)=>L.push(real(z),span(z,d.bounds[i])))
 for(const [u,z] of S){
    const a=tent(d,centerAtAction(d,X,u),num(z)),b=tent(d,centerAtAction(d,Y,u),num(z))
    L.push(check(f('<=',Abs(Sub(a,b)),num(2*d.noise))))
 }
 const distances=[...d.commands,...d.knots].map(u=>
   Abs(Sub(centerAtAction(d,X,u),centerAtAction(d,Y,u))))
 L.push(real('gap'),check(f('>=','gap',0)),
   check(f('or',...distances.map(v=>f('<=','gap',v)))))
 return {L,X,Y}
}
function worst(d,S){
 const {L,X,Y}=program(d,S)
 const r=solve(L,'gap',['gap',...X,...Y])
 const x=X.map(i=>r[i]),y=Y.map(i=>r[i])
 const norm=[...d.commands,...d.knots].map(u=>abs(sub(centerNum(d,x,u),centerNum(d,y,u)))).reduce(max)
 assert.equal(r.gap,norm)
 for(const v of S)assert(le(contrast(d,{x,y},v),2*d.noise))
 return {x,y,norm,D:min(d.h,norm)}
}

// A general linear-algebra lower bound on the number of distinct commands.
// The responses on each segment interpolate, so vertices are constructed by
// the verifier from the domain and the formula's changes of slope.
function inverse(M){
 const n=M.length
 const C=M.map((r,i)=>r.map(String).concat(seq(n).map(j=>String(+(i===j)))))
 for(let i=0;i<n;i++){
   const k=C.findIndex((r,j)=>j>=i&&r[i]!=='0')
   assert(k>=0,'singular response matrix')
   ;[C[k],C[i]]=[C[i],C[k]]
   C[i]=C[i].map(x=>div(x,C[i][i]))
   for(let j=0;j<n;j++)if(i!==j)C[j]=C[j].map((x,l)=>sub(x,mul(C[i][l],C[j][i])))
 }
 return C.map(r=>r.slice(n))
}
function support(d,u){
 const coeff=row(d,u)
 const ranges=coeff.map((v,i)=>d.bounds[i].map(x=>mul(v,x)))
 return [ranges.map(a=>min(...a)).reduce(sum),ranges.map(a=>max(...a)).reduce(sum)]
}
function prior(d){
 assert.equal(d.bounds.length,d.knots.length+2)
 assert([d.h,d.noise,d.eps].every(x=>Number.isSafeInteger(x)&&Math.abs(x)<1e10))
 assert(d.eps>0&&d.noise>0&&d.h>=0&&d.h<=10000)
 assert.deepEqual(d.rail,[0,80000])
 assert(d.bounds.every(([l,h])=>lt(l,h)))
 const breaks=[d.commands[0],...d.knots,d.commands[1]]
 assert(breaks.every((v,i)=>!i||lt(breaks[i-1],v)))
 const ranges=breaks.map(u=>support(d,u))
 assert(ranges.every(([l,h])=>le(d.h,l)&&le(h,80000-d.h)))
 const B=breaks.map(u=>row(d,u)),Inv=inverse(B)
 const sizes=d.bounds.map(([l,h])=>sub(h,l))
 const radius=Inv.map((r,i)=>div(sizes[i],r.map(abs).reduce(sum))).reduce(min)
 // A private change of one knot can start anywhere in its physical range
 // if all contributions from that column of Inv have the same sign.
 const aligned=B.map((row,i)=>row.every((c,j)=>le(0,mul(c,Inv[j][i]))))
 return {rank:B.length,radius,aligned,ranges}
}
// Convert a desired scalar centre observation to physical distance probes.
// The covering loop uses only the interval of possible centre heights.
function lift(d,us){
 const step=sub(d.h,2*d.noise)
 assert(lt(0,step))
 return us.flatMap(u=>{
   const [l,r]=support(d,u),pts=[]
   for(let z=l;lt(sum(z,2*d.noise),r);z=sum(z,step))pts.push([u,z])
   return pts
 })
}
function rampExists(d){
 const out=run([...header(),real('u'),real('z'),span('u',d.commands),span('z',d.rail),
   check(ramps(d,'u','z')),'(check-sat)'].join('\n'))
 assert(['sat','unsat'].includes(out))
 return out==='sat'
}
// The master learns from rational pairs returned by the adversary.
// Each iteration re-optimizes a full continuous tuple, not a greedy prefix.
// If no full ramp is possible use the same master in centre coordinates,
// then realize the result by multiple front points per command.
function exchange(d,k,ramp,{gapTol='1/1000',maxSteps=30}={}){
 const W=[],trace=[]
 if(ramp&&!rampExists(d))return {reason:'no-common-ramp',trace}
 let p=worst(d,[])
 const seed=p
 let best=null
 for(let j=0;j<maxSteps;j++){
    W.push(p)
    const decision=master(d,W,k,ramp)
    const {score,tests:proposal}=decision
    const tests=ramp?proposal:lift(d,proposal.map(v=>v[0]))
    const next=worst(d,tests)
    trace.push({proposal:ramp?proposal:proposal.map(s=>[s[0]]),score,tests,worst:next})
    if(!best||lt(next.norm,best.worst.norm))best={tests,worst:next}
    const finish=reason=>({reason,seed,trace,best})
    if(le(next.D,2*d.noise))return finish('noise-floor')
    const scoreBound=div(2*d.noise,best.worst.norm)
    if(le(sub(score,scoreBound),gapTol))return finish('gain-bracket')
    p=next
 }
 return {reason:'iteration-limit',seed,trace,best}
}
function plan(d,limit,options={}){
 const cert=prior(d)
 const first=worst(d,[]),T=2*d.eps,r=2*d.noise
 const out={domain:d,limit,prior:cert,empty:first}
 if(le(first.D,T))return {...out,status:'enough',tests:[],D:first.D}
 if(T<r){
   const s=div(min(r,first.D),first.norm)
   const z=first.x.map((x,i)=>sum(x,mul(s,sub(first.y[i],x))))
   return {...out,status:'all-probes-impossible',common:{x:first.x,y:z,D:min(r,first.D)}}
 }
 const k=lt(T,cert.radius)?cert.rank:1
 if(k>limit)return {...out,status:'budget-excluded',lower:k}
 out.attempts=[]
 for(let j=k;j<=Math.min(cert.rank,limit);j++){
   const ex=exchange(d,j,true,options)
   out.attempts.push(ex)
   if(ex.best&&le(ex.best.worst.D,T))return {...out,status:'enough',tests:ex.best.tests,D:ex.best.worst.D}
 }
 if(cert.rank<=limit){
   const ex=exchange(d,cert.rank,false,options)
   out.attempts.push(ex)
   if(ex.best&&le(ex.best.worst.D,T)){
     // Drop redundant physical readings, never sacrificing the achieved
     // tolerance. This pass only removes tests, so a rejection stays valid.
     let {tests,worst:p}=ex.best
     out.trim=[]
     for(const probe of ex.best.tests){
       const trial=tests.filter(v=>v!==probe),w=worst(d,trial)
       const drop=le(w.D,p.D)
       out.trim.push({probe,tests:trial,worst:w,drop})
       if(drop){tests=trial;p=w}
     }
     if(tests.length<=limit)return {...out,status:'enough',tests,D:p.D}
   }
 }
 return {...out,status:'search-inconclusive'}
}

// Online interface: only public problem data, selected actions, and
// observations. Exact per-query interval for a front point. No prior
// on noise signs. For malformed/impossible records the solver fails closed.
function online(d,S,readings,u,z){
 assert.equal(S.length,readings.length)
 assert(le(d.commands[0],u)&&le(u,d.commands[1])&&le(0,z)&&le(z,80000))
 const vars=d.bounds.map((_,i)=>'p'+i),L=header()
 vars.forEach((v,i)=>L.push(real(v),span(v,d.bounds[i])))
 S.forEach(([a,b],i)=>{
    const f0=tent(d,centerAtAction(d,vars,a),num(b))
    L.push(check(f('<=',Abs(Sub(f0,num(readings[i]))),num(d.noise))))
 })
 L.push(real('value'),check(f('=','value',tent(d,centerAtAction(d,vars,u),num(z)))))
 if(run([...L,'(check-sat)'].join('\n'))!=='sat')throw Error('no verified compatible design')
 const hi=solve(L,'value',['value']).value,lo=solve(L,'(- value)',['value']).value
 assert(le(lo,hi))
 return {lo,hi,midpoint:div(sum(hi,lo),2),radius:div(sub(hi,lo),2)}
}
// Equal-spaced axial-bin midpoints for the SAME commands. This baseline
// runs after all designs are frozen. It supplies no hints to the search.
function uniform(d,tests){
 const ranges=prior(d).ranges
 const L=ranges.map(r=>r[0]).reduce(min),H=ranges.map(r=>r[1]).reduce(max)
 return tests.map(([u],i)=>[u,sum(L,mul(sub(H,L),div(2*i+1,2*tests.length)))])
}
function design(spec){
 const before=calls
 const q=plan(spec.domain,spec.limit,spec.options)
 q.offlineCalls=calls-before
 if(q.status==='enough'){
   q.actions={measurements:q.tests.length,nonzeroTrials:new Set(q.tests.map(p=>p[0]).filter(v=>v!=='0')).size}
   q.radius=div(q.D,2)
 }
 return q
}
function compare(q,reference){
 const d=q.domain
 if(!q.tests?.length)return
 const before=calls
 const checkTests=tests=>({tests,worst:worst(d,tests)})
 q.remove=q.tests.map((_,i)=>checkTests(q.tests.filter((_,j)=>j!==i)))
 q.uniform=checkTests(uniform(d,q.tests))
 if(reference)q.reuse=checkTests(reference.tests)
 q.auditCalls=calls-before
}
const readJSON=p=>JSON.parse(readFileSync(p,'utf8').replace(/^\uFEFF/,''))
const [mode,...args]=process.argv.slice(2)
if(mode==='--read'){
 const [file,key,sequence,u,z]=args
 const q=readJSON(file)[key]
 assert.equal(q.status,'enough')
 console.log(JSON.stringify(online(q.domain,q.tests,sequence.split(','),u,z)))
}else{
 const input=readJSON(mode??new URL('Experiments-11.json',import.meta.url))
 const results=Object.fromEntries(Object.entries(input).map(([k,v])=>[k,design(v)]))
 for(const [key,q] of Object.entries(results))compare(q,results[input[key].reuse])
 const out=JSON.stringify(results,null,2)+'\n'
 if(args[0])writeFileSync(args[0],out)
 else process.stdout.write(out)
}
