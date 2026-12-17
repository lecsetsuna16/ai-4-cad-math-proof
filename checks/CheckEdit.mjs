// Node.js with a Z3 command-line executable. All geometric units are micrometres.
// Use node CheckEdit.mjs path/to/z3. No external packages or network calls.
import assert from 'node:assert/strict'
import {spawnSync} from 'node:child_process'
const z3=process.argv[2]||process.env.Z3||'z3'
const report=x=>console.log(JSON.stringify(x))
const range=n=>Array.from({length:n},(_,i)=>i)
const run=(args,input)=>{
 const r=spawnSync(z3,args,{input,encoding:'utf8',timeout:120000,maxBuffer:4000000})
 if(r.error)throw r.error
 if(r.status!==0)throw Error(r.stdout+' '+r.stderr)
 return r.stdout.trim()
}
report({version:run(['-version'])})
const problems=[]
const add=(name,formula,answer)=>problems.push({name,formula,answer})
// A direct disjunctive interval-covering model. It does not prescribe a uniform
// quantizer or use the proof's first-gap recurrence. x[i] are the freely chosen
// endpoints of blocks of measurement-window starts. y[j] are sorted output starts.
// The z[i,j] are independent partitions of each sliding-interval demand.
// For output LOWER tests, even the feasibility-verdict constraints are dropped.
// Exact upper constructions use strict width, sufficient for closed margins.
function cover(n,W,D,A,bound,{strict=false,margin=0,nonuniform=false}={}){
 const a=['(set-logic QF_LRA)']
 const variable=name=>{a.push('(declare-const '+name+' Real)');return name}
 const check=f=>a.push('(assert '+f+')')
 const E=variable('E')
 check('(>= E 0)')
 check('('+(strict?'<':'<=')+' E '+bound+')')
 const x=range(n+1).map(i=>variable('x'+i)), y=range(n).map(j=>variable('y'+j))
 check('(= x0 0)');check('(= x'+n+' '+(W-D)+')')
 for(let j=1;j<n;j++)check('(<= '+y[j-1]+' '+y[j]+')')
 for(let i=0;i<n;i++){
   check('(<= '+x[i]+' '+x[i+1]+')')
   const d='(+ (- '+x[i+1]+' '+x[i]+') '+D+')'
   const z=range(n+1).map(j=>variable('z'+i+'_'+j))
   check('(= '+z[0]+' 0)')
   check('(= '+z[n]+' (+ '+A+' '+x[i]+'))')
   if(margin>0)check('(< '+d+' '+2*margin+')')
   const through=(lo,hi,j)=>'(and (<= '+y[j]+' '+lo+') (<= (+ '+hi+' '+d+') (+ '+y[j]+' E)))'
   check('(or '+y.map((_,j)=>through('0','0',j)).join(' ')+')')
   for(let j=0;j<n;j++){
     check('(<= '+z[j]+' '+z[j+1]+')')
     check('(or (= '+z[j]+' '+z[j+1]+') '+through(z[j],z[j+1],j)+')')
   }
 }
 if(nonuniform){
   const alt=[]
   if(n*A>=W-D){
     for(let i=1;i<n;i++)alt.push('(not (= (* '+n+' '+x[i]+') '+(i*(W-D))+'))')
     for(let j=0;j<n;j++)alt.push('(not (= (* '+(n*n)+' '+y[j]+') '+(j*(n*A+(n-1)*(W-D)))+'))')
   }else{
     for(let i=1;i<n;i++)alt.push('(not (= (* '+(n+1)+' '+x[i]+') '+((i+1)*(W-D+A)-(n+1)*A)+'))')
     for(let j=0;j<n;j++)alt.push('(not (= (* '+(n+1)+' '+y[j]+') '+(j*(W-D+A))+'))')
   }
   check('(or '+alt.join(' ')+')')
 }
 return a.join('\n')
}
const profiles=[]
for(let n=2;n<=6;n++){
 for(const [W,D,A] of [[120,0,60],[120,20,50],[120,40,40],[83,11,72],[100,57,110]]){
  assert(A*n>=W-D)
  profiles.push([n,W,D,A])
 }
}
for(let n=3;n<=6;n++)for(const D of [0,1,20,40])profiles.push([n,120,D,40])
for(let n=2;n<=6;n++)for(const [W,D,A] of [[120,0,0],[120,0,7],[97,3,2],[93,17,12],[100,25,0]])profiles.push([n,W,D,A])
const exact=(n,W,D,A)=>n*A>=W-D?'(/ '+(n*(W+(n-1)*D)+n*A+(n-1)*(W-D))+' '+n*n+')':
 '(/ '+((n+1)*D+2*(W-D+A))+' '+(n+1)+')'
for(const [n,W,D,A] of profiles){
 const prefix=[n,W,D,A].join('/'), target=exact(n,W,D,A)
 add('at bound '+prefix,cover(n,W,D,A,target),'sat')
 add('strictly below '+prefix,cover(n,W,D,A,target,{strict:true}),'unsat')
 add('nonuniform at bound '+prefix,cover(n,W,D,A,target,{nonuniform:true}),'unsat')
}
// Geometry outside the equal-input-bin regime: A=0. A broad first cell wins.
add('outside range',cover(2,120,0,0,80,{margin:50}),'sat')
add('outside range lower',cover(2,120,0,0,80,{strict:true}),'unsat')
// Independent N+1 record test. Every record has an associated interval of
// theta values. A conflicting grid pair is forbidden the same initial label.
function grid(n,W,D,gamma){
 let smt='(set-logic QF_LIA)\n'
 for(let i=0;i<=n;i++){
   const name='t'+i
   smt+='(declare-const '+name+' Int)\n(assert (and (>= '+name+' 0) (< '+name+' '+n+')))\n'
   for(let j=0;j<i;j++)if((i-j)*(W-D)+n*D>=2*n*gamma)
      smt+='(assert (distinct '+name+' t'+j+'))\n'
 }
 return smt
}
for(let n=1;n<=6;n++)for(const D of [0,1,20,30,40,44,45,50,60,120]){
 const dN=120+(n-1)*D
 const yes=dN<60*n
 add('classification N='+n+' D='+D,grid(n,120,D,30),yes?'sat':'unsat')
 if(yes&&n>=3){
  const pass=n*dN+n*40+(n-1)*(120-D)<=80*n*n
  add('joint N='+n+' D='+D,cover(n,120,D,40,80,{margin:30}),pass?'sat':'unsat')
 }
}
const answers=run(['-in','-smt2'],problems.map(p=>p.formula+'\n(check-sat)\n(reset)').join('\n')).split(/\s+/)
assert.equal(answers.length,problems.length)
problems.forEach((p,i)=>assert.equal(answers[i],p.answer,p.name))
report({solver:'rational linear feasibility',profiles:profiles.length,checks:answers.length,
  sat:answers.filter(x=>x==='sat').length,unsat:answers.filter(x=>x==='unsat').length,
  criticalTablesChecked:profiles.length,unpredicted:0})
// Direct geometry, same 40 x 20 mm plate
const bez=(x,l,m,r)=>(1-x)**2*l+2*x*(1-x)*m+x*x*r
const g=x=>4*x*(1-x)
const surface=(c,p,z,r,s,t)=>10000+g(s)*(c-p+z*g(t))+r*(2*s-1)*g(t)
function bern(c,p,z,r,s,t){
 const row=(a,b)=>bez(t,10000+a*(c-p),10000+a*(c-p)+2*(a*z+b*r),10000+a*(c-p))
 return bez(s,row(0,-1),row(2,0),row(0,1))
}
let samples=0
for(const c of [400,470,520])for(const p of [0,330,400,435,480,600])
 for(const z of [-10,0,10])for(const r of [-20,0,20]){
   for(let i=0;i<=8;i++)for(let j=0;j<=8;j++){
    const s=i/8,t=j/8
    assert.equal(surface(c,p,z,r,s,t),bern(c,p,z,r,s,t));samples++
   }
   assert.equal(bern(c,p,z,r,.5,0)>=10000,p<=c)
   assert.equal(bern(c,p,z,r,.5,.5),10000+c-p+z)
 }
report({geometry:'Bezier control nets',checks:samples})
// Prices for the actual menu. H=rule, A/B=physical measurement,
// T=three-bin certificate produced at the source. Fixed arithmetic.
const fees=[2,1,3,6], names=['H','A','B','T']
for (const M of [3,4,5,6,7]){
 const N=M-1, row={}
 for(const rep of ['mesh','control','history']){
   let cost=Infinity,choice=null
   for(let m=0;m<16;m++){
     if(rep!=='history'&&!(m&1))continue
     const price=fees.reduce((s,x,i)=>s+((m>>i&1)?x:0),0)
     const D=rep==='mesh'?(m&4?20:m&2?40:120):0
     const dN=120+(N-1)*D
     const exactBlock=(m&8)&&N>=3
     if(!exactBlock&&!(dN<60*N && N*dN+N*40+(N-1)*(120-D)<=80*N*N))continue
     if(price<cost){cost=price;choice=names.filter((_,i)=>m>>i&1).join('+')||'none'}
   }
   row[rep]=[cost===Infinity?'inf':cost,choice]
 }
 assert.deepEqual(Object.values(row).map(x=>x[0]),M===3?['inf','inf','inf']:[M===4?8:M===5?5:3,2,0])
 report({M,...row})
}
// Independent 17-state feasibility check for the earlier model. Insert every
// ambiguous pair as mandatory. Current compatibility follows from the two
// endpoint tests and the full-patch bounds for the 8th-round family.
function oldBudget(states,forced){
 const n=states.length
 const f=states.map(a=>states.findIndex(b=>b.t===0&&a.x===b.x&&a.j===b.j))
 const e=(i,j)=>'e'+Math.min(i,j)+'_'+Math.max(i,j)
 const edges=[]
 for(let i=0;i<n;i++)for(let j=0;j<i;j++){
   const a=states[i],b=states[j]
   if(a.side!==b.side&&Math.abs(a.x-b.x)+Math.abs(a.y-b.y)===1)edges.push([i,j])
 }
 const keys=edges.map(([i,j])=>e(i,j))
 assert.equal(keys.length,34)
 if(forced.some(([i,j])=>!keys.includes(e(i,j))))return false
 const smt=['(set-logic QF_FD)',...keys.map(k=>'(declare-const '+k+' Bool)')]
 for(const [i,j] of forced)smt.push('(assert '+e(i,j)+')')
 for(const [i,j] of edges)smt.push('(assert (=> '+e(i,j)+' '+e(f[i],f[j])+'))')
 const cost=[...keys]
 for(let i=0;i<n;i++){
   const inc=edges.filter(t=>t.includes(i)).map(([a,b])=>e(a,b))
   cost.push('(not (or '+inc.join(' ')+'))')
 }
 smt.push('(assert ((_ at-most 17) '+cost.join(' ')+'))','(check-sat)')
 const ans=run(['-in','-smt2'],smt.join('\n'))
 assert(['sat','unsat'].includes(ans))
 return ans==='sat'
}
function regression(noise){
 const states=[]
 for(const t of [0,1])for(let x=0;x<=4;x++)for(const j of [0,1,2,3]){
   if(x%2 && j>0 && j<3)continue
   const y=t?9-j:j,c=4*t+[0,1,1,2][j]
   const d=(1-2*t)*(j===2?1:0)*(t?Math.max(0,1-x/2):Math.min(1,x/2))
   const g=z=>4*z*(1-z)
   const Z=(u,v)=>10000+80*(x+y*g(u)*(2*v-1))+100*v*(1-v)+4*c*(1-g(u))+40*d*g(u)*g(v)
   const z=[Z(0,0),Z(1,0),Z(0,1),Z(1,1),Z(.5,.5),Z(.5,.5),Z(.5,.25),Z(.5,1)]
   if(z[4]!==10025+80*x+40*d)throw Error('center')
   states.push({x,j,t,y,z,side:(x+j)%2})
 }
 const results=[]
 for(let m=0;m<8;m++){
   const widths=[noise,noise,noise,noise,noise,...[10,5,20].map((q,i)=>m&(1<<i)?q:Infinity)]
   const pairs=[],bad=[],other=[],down=[],up=[]
   for(const [i,v] of states.entries())for(const w of states.slice(0,i)){
     if(v.z.some((c,i)=>Math.abs(c-w.z[i])>2*widths[i]))continue
     const e=[v.x,v.t,w.j,v.j];pairs.push([i,states.indexOf(w)])
     if(v.side===w.side)bad.push(e)
     else if(w.j!==1||v.j!==2)other.push(e)
     else (v.t?up:down).push(v.x/2)
   }
   results.push({m,pairs:pairs.length,bad:bad.length,other:other.length,down,up,
                 ok:oldBudget(states,pairs)})
 }
 return results
}
for(const radius of [0,1.999,2]){
 const tab=regression(radius)
 assert.equal(tab[0].pairs,radius<2?3:21)
 assert.equal(tab[0].bad,radius<2?0:9)
 assert.equal(tab[2].pairs,0)
 // At M=17, the noiseless three central pairs admit a closed family.
 // At 2 micrometres, cheaper choices leave incompatible pairs.
 const cost=tab.filter(t=>t.ok)
    .reduce((a,t)=>Math.min(a,[2,4,8].reduce((v,c,i)=>v+((t.m>>i&1)?c:0),0)),Infinity)
 assert.equal(cost,radius<2?0:4)
 report({round8radius:radius,unresolved:tab.map(t=>t.pairs),sameBranch:tab.map(t=>t.bad),
         budget17:tab.map(t=>t.ok),cost})
}
report({status:'PASS'})
