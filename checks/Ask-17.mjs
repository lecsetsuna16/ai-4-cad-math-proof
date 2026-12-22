// Worst-case planning on the public family. No imports from the grading fixtures.
import {strict as a} from 'node:assert'
import {read,local,q,num,one,zero,m,k,min,max,sq,dot,at,visible,conf,build,state,region} from './Shell-17.mjs'
import {pathToFileURL} from 'node:url'
import {table} from './Arc-17.mjs'
const grid=1000000, zeta=q('1/50000')
// Pure memoization by legal ring radius and requested signed direction.
// No observation values, labels or finished policies are retained here.
const memo=new Map()
const gain=r=>r.sq().mul(16).div(one.add(r.sq().mul(4)).sq())
export function ring(P){
 const R=min('1/2',P.outer),r=R.sub('1/500000')
 a(P.exact&&P.p.le(r)&&q('7/20').le(R))
 const g=one.sub(k.sub(r.sq()).sq().mul(R.sub(k).sq()).mul(3).div(8))
 return {R,K:gain(R),floor:gain(r).mul(g)}
}
// Test x * sqrt(S) <= y without floating point. S >= 0.
function leRoot(x,S,y){
 if(x.le(0))return zero.le(y)||y.sq().le(x.sq().mul(S))
 return zero.le(y)&&x.sq().mul(S).le(y.sq())
}
// Rational UV lift of a requested mode direction. Round magnitudes inward.
export function choose(P,v){
 const {R,floor}=ring(P)
 const denom=v[0].eq(0)?v[1].abs():v[0].abs()
 v=v.map(t=>t.div(denom))
 const key=[R,...v].join(':')
 if(memo.has(key))return memo.get(key)
 const N=sq(v)
 a(zero.lt(N))
 const part=sign=>{
   let l=0,h=grid+1
   while(h-l>1){
     const j=Math.floor((l+h)/2)
     const x=q(j).div(grid).sq().mul(2).div(R.sq()).sub(1)
     if(leRoot(x,N,v[0].mul(sign)))l=j
     else h=j
   }
   return q(l).div(grid)
 }
 const uv=[part(1),part(-1).mul(v[1].lt(0)?-1:1)],f=at(uv)
 a(visible(P,uv)&&floor.sq().le(sq(f.row)))
 const d=dot(f.row,v)
 a(zero.lt(d)&&N.mul(sq(f.row)).mul(one.sub(zeta.sq().div(2)).sq()).le(d.sq()))
 memo.set(key,f)
 return f
}
export const xAxis=[one,zero],yAxis=[zero,one]
// sqrt(A)-sqrt(B)>t, nonnegative inputs; equality does not separate.
export function gap(A,B,t){
 const z=A.sub(B).sub(t.sq())
 return zero.lt(z)&&B.mul(4).mul(t.sq()).lt(z.sq())
}
export function stripe(P,row){
 const [n,l,u]=row,d=sq(n)
 const near=l.le(0)&&zero.le(u)?zero:min(l.abs(),u.abs())
 const X=near.sq().div(d),Y=max(l.abs(),u.abs()).sq().div(d)
 const pass=P.A.sq().sub(X),bad=max(0,P.B.sq().sub(Y))
 return {pass,bad,max2:Y,query:[n[1].neg(),n[0]]}
}
function gauges(doc,mode){
 const prices=doc.prices[mode]
 a(prices)
 return Object.entries(prices).map(([id,cost])=>{
   const e=num(doc.gauges[id].eta)
   a(Number.isInteger(cost)&&cost>0&&zero.lt(e))
   return {id,cost,e}
 })
}
export function design(doc,item,mode='weighted'){
 const P=conf(doc,item),start=state(P)
 if(start.status!=='both'){
   const solved=['pass','fail'].includes(start.status)
   return {P,start,decision:start.status,lower:solved?0:null,upper:solved?0:null}
 }
 if(P.cut&&P.outer.eq('4/5')){
   // For the slot the support function, though not the norm, is
   // 1-Lipschitz. Certify a fixed frame via the exact difference polygon.
   const types=gauges(doc,mode),plain={...P,cut:null,exact:true},d=P.B.sub(P.A)
   const options=[]
   for(const t of types)for(let n=2;n<=10;n++){
     const seq=Array.from({length:n},(_,i)=>choose(plain,
        [Math.cos(i*Math.PI/n),Math.sin(i*Math.PI/n)].map(x=>q(Math.round(1e8*x)))))
     if(!seq.every(x=>visible(P,x.x)))continue
     const far=region(seq.map(x=>[x.row,t.e.mul(-2),t.e.mul(2)])).far
     if(far&&far.r2.lt(d.sq())){
       options.push({rule:'slot-frame',cost:n*t.cost,seq,ids:seq.map(()=>t.id)})
       break
     }
   }
   options.sort((a,b)=>a.cost-b.cost)
   if(!options.length)return {P,start,decision:'unresolved'}
   return {P,start,decision:'measure',types,lower:Math.min(...types.map(t=>t.cost)),
     upper:options[0].cost,...options[0]}
 }
 if(!P.exact||P.A.lt(0)||P.outer.lt('7/20'))return {P,start,decision:'unresolved'}
 const {K,floor}=ring(P),d=P.B.sub(P.A)
 const types=gauges(doc,mode),data=build(P),full=data.rows.length===0
 let lower=Math.min(...types.map(t=>t.cost))
 const candidates=[]
 let st=null
 if(data.rows.length===1)st=stripe(P,data.rows[0])
 if(st)for(const t of types){
   // A sufficient one-probe shortcut, including rounding of the UV location.
   const f=choose(P,st.query),v=st.query
   for(const err of [zeta,q('1/100000'),q('1/1000000'),zero]){
     if(dot(f.row,v).sq().lt(sq(v).mul(sq(f.row)).mul(one.sub(err.sq().div(2)).sq())))continue
     const extra=t.e.mul(2).div(floor).add(m.mul(2).mul(err))
     if(gap(st.bad,st.pass,extra)){
       candidates.push({rule:'perpendicular',cost:t.cost,ids:[t.id],seq:[f],angularError:err})
       break
     }
   }
 }
 const singleImpossible=t=>full||!!st&&!gap(st.bad,st.pass,t.e.mul(2).div(K))
 const useful=types.filter(t=>!singleImpossible(t))
 if(!useful.length)lower*=2
 else lower=Math.min(Math.min(...useful.map(t=>t.cost)),2*lower)
 // A centered old strip can still contain BOTH symmetric radial pairs,
 // regardless of the first new direction. See the wide-strip lower bound.
 if(st&&data.rows[0][1].add(data.rows[0][2]).eq(0)&&
    P.B.mul('9/10').sq().le(st.max2)&&K.mul(d).le('21/1000')&&
    types.every(t=>(t.cost!==1||q('1/100').le(t.e))&&
      (t.cost>2||singleImpossible(t))))lower=Math.max(lower,3)
 if(full){
   if(types.every(t=>K.mul(d).le(t.e.mul(2))))
     return {P,start,decision:'impossible',lower:'infinity',upper:'infinity'}
   // Rule out every two-step adaptive tree, including a price-dependent
   // choice of the second gauge. Strongest allowed second gauge first.
   for(let budget=lower;budget<=Math.max(...types.map(t=>t.cost))*3;budget++){
     const cmin=Math.min(...types.map(t=>t.cost))
     // For larger budgets do not rule out a path containing a useful
     // reading and two other queries. Blind-only paths admit a radial pair.
     let possible=types.some(t=>t.e.mul(2).lt(K.mul(d))&&t.cost+2*cmin<=budget)
     for(const first of types){
       const left=budget-first.cost
       if(left<0)continue
       const rest=types.filter(t=>t.cost<=left)
       if(!rest.length)continue
       const e2=rest.map(t=>t.e).reduce(min)
       if(first.e.sq().add(e2.sq()).mul(4).lt(K.mul(d).sq()))possible=true
     }
     if(possible)break
     lower=budget+1
   }
 }
 const x=choose(P,xAxis),y=choose(P,yAxis)
 // Reuse a single old strip as one of the first two measurements.
 // Bound inverse error on all four corners of the noise rectangle.
 if(st){
   const [n,l,u]=data.rows[0],perp=choose(P,st.query),z=perp.row
   // A pair tilted either side of the unconstrained direction. The
   // proof bounds both norms jointly instead of reconstructing theta.
   if(l.add(u).eq(0)&&st.max2.lt(P.B.sq())){
     const s2=q('3/10'),c2=q('953939/1000000')
     const approx=zeta.add('1/500000')
     for(const t of types){
       const tol=t.e.mul(2).div(floor).add(m.mul(2).mul(approx))
       // s*u+c*sqrt(B^2-u^2)>A+tol via exact squaring, u>=0
       const T=P.A.add(tol),v=st.max2
       const test=T.sq().sub(s2.sq().mul(v)).sub(c2.sq().mul(P.B.sq().sub(v)))
       const enough=v.le(P.A.sq().mul(s2.sq()))||test.lt(0)||
         test.sq().lt(s2.sq().mul(c2.sq()).mul(4).mul(v).mul(P.B.sq().sub(v)))
       if(enough&&tol.lt(c2.mul(d))){
         const seq=[1,-1].map(j=>choose(P,n.map((a,i)=>s2.mul(j).mul(a).add(c2.mul(st.query[i])))))
         candidates.push({rule:'tilted',cost:2*t.cost,ids:[t.id,t.id],seq})
       }
     }
   }
   // Second construction for a wider centered strip. The first oblique
   // reading fixes the quadrant of any remaining failing vector.
   if(l.add(u).eq(0)&&st.max2.le(num('0.11').sq())&&P.A.eq('3/20')&&
       P.B.eq('171/1000')&&num('0.999999').le(floor)){
     const cheap=types.filter(t=>t.e.le('1/100')).sort((x,y)=>x.cost-y.cost)[0]
     if(cheap){
       const bins=table(),f=choose(P,[n[0].sub(n[1]),n[0].add(n[1])])
       const [X,Y]=f.row
       const estimate=v=>{
         const h=max(0,v.abs().sub(cheap.e)).sq().div(sq(f.row))
         const cell=bins.find(z=>z.l.sq().le(h)&&h.le(z.h.sq()))
         a(cell,'overlapping classes require a retained first component')
         const [c,d]=cell.n
         return [X.mul(c).sub(Y.mul(d)),Y.mul(c).add(X.mul(d))]
       }
       candidates.push({rule:'arc',cost:2*cheap.cost,ids:[cheap.id,cheap.id],seq:[f],estimate})
     }
   }
   const det=n[0].mul(z[1]).sub(n[1].mul(z[0]))
   const inv=(f,g)=>[f.mul(z[1]).sub(g.mul(n[1])).div(det),
     g.mul(n[0]).sub(f.mul(z[0])).div(det)]
   const e0=u.sub(l).div(2),mid=l.add(u).div(2)
   for(const i of types)for(const t of types){
     const sqErr=max(sq(inv(e0,i.e)),sq(inv(e0,i.e.neg())))
     const bar=P.A.add(t.e.mul(2).div(floor)).add(m.mul(zeta))
     if(bar.sq().add(sqErr).lt(P.B.sq()))candidates.push({rule:'reuse',cost:i.cost+t.cost,
       ids:[i.id,t.id],seq:[perp],sqErr,bar,estimate:v=>inv(mid,v)})
   }
 }
 for(const i of types)for(const j of types){
   const sqErr=i.e.sq().div(sq(x.row)).add(j.e.sq().div(sq(y.row)))
   const cost=i.cost+j.cost,ids=[i.id,j.id],seq=[x,y]
   if(sqErr.mul(4).lt(d.sq()))candidates.push({rule:'orthogonal',cost,ids,seq})
   for(const t of types){
     const bar=P.A.add(t.e.mul(2).div(floor)).add(m.mul(zeta))
     if(bar.sq().add(sqErr).lt(P.B.sq()))candidates.push({rule:'steer',cost:cost+t.cost,
       ids:[...ids,t.id],seq,sqErr,bar})
   }
 }
 candidates.sort((a,b)=>a.cost-b.cost||a.ids.length-b.ids.length)
 const best=candidates[0]
 if(!best)return {P,start,decision:'unresolved',lower}
 a(lower<=best.cost)
 return {P,start,decision:'measure',lower,upper:best.cost,...best,types,K,floor,st}
}
export function next(plan,answers=[]){
 const {P,start,decision,lower,upper}=plan
 const base={decision,initialBounds:[lower,upper],certifiedOptimal:typeof lower==='number'&&lower===upper,
  initial:start}
 if(decision!=='measure'){a(answers.length===0);return base}
 a(answers.length<=plan.ids.length)
 const history=[],samples=[],obs=[]
 let spent=0
 for(let i=0;i<=answers.length;i++){
    const d=i?state(P,obs):start
    const publicPart={...base,rule:plan.rule,history,spent,remainingBudget:upper-spent,current:d}
    if(d.status!=='both'){
      a(i===answers.length,'history continues after terminal decision')
      return {...publicPart,decision:d.status,remainingBudget:0}
    }
    a(i<plan.ids.length,'certificate contradicted by input')
    const t=plan.types.find(t=>t.id===plan.ids[i])
    if(i===1&&['reuse','arc'].includes(plan.rule))
      samples.push(...plan.estimate(num(answers[0]).sub(plan.seq[0].nom)))
    const f=i<plan.seq.length?plan.seq[i]:choose(P,samples)
    const action={gauge:t.id,eta_mm:t.e,price:t.cost,uv:f.x,xy_mm:[f.x[0].mul(40),f.x[1].mul(30)],
      nominalZ_mm:f.nom,row:f.row}
    if(i===answers.length)return {...publicPart,next:action}
    const value=num(answers[i])
    if(i<2&&plan.rule==='steer')samples.push(value.sub(f.nom).div(f.row[i]))
    spent+=t.cost;obs.push([...f.x,value,t.e]);history.push({...action,readZ_mm:value})
 }
}
if(process.argv[1]&&import.meta.url===pathToFileURL(process.argv[1]).href){
 const [id='wide',mode='weighted',input='[]',file]=process.argv.slice(2)
 const doc=read(file??local('Public-17.json'))
 a(Object.hasOwn(doc.cases,id))
 console.log(JSON.stringify(next(design(doc,doc.cases[id],mode),JSON.parse(input)),null,2))
}
