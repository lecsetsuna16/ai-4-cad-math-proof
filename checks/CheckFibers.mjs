// Round 7. Node, no dependencies. Integer units of 0.01 mm. epsilon=5 units.
// All algorithms below are small-instance oracles. In particular the matching
// oracle uses exponential DP here so that no external solver is needed.
import assert from 'node:assert/strict'
const key = (a,b) => a+','+b
const ids = n => Array.from({length:n},(_,i)=>i)
const bit = i => 1<<i
const bits = x => {let n=0; for(;x;x&=x-1)n++; return n}
const ends = pairs => new Set(pairs.flatMap(([a,b])=>[a,b]))
const dist = (p,q) => Math.max(Math.abs(p[0]-q[0]),Math.abs(p[1]-q[1]))
const sort = ([a,b]) => [Math.min(a,b),Math.max(a,b)]
const clip = ([a,b]) => [Math.min(a,b),b]
const H = (p,k=8) => p.map(x=>1000+x*k)

function fromPoints(A,B,f) {
  const p=A.concat(B), n=p.length
  assert(n<30)
  const left=ids(A.length), right=ids(B.length).map(i=>i+A.length)
  const next=[]
  for(const side of [left,right]) {
    for(const i of side){
      for(const j of side)if(i!==j)assert(dist(p[i],p[j])>10)
      const q=f(p[i])
      next[i]=side.find(j=>dist(p[j],q)===0)
      assert.notEqual(next[i],undefined)
      assert.deepEqual(f(q),q)
    }
  }
  for(const i of ids(n))for(const j of ids(n))
    assert(dist(p[next[i]],p[next[j]])<=dist(p[i],p[j]))
  const safe=[]
  for(const i of left)for(const j of right)
    if(dist(p[i],p[j])<=10 && dist(p[next[i]],p[next[j]])<=10)
      safe.push([i,j])
  return {n,next,safe,p}
}

// Original A1, including mixed-level pairs. No matching, no trimming of extras.
function direct({n,next,safe}){
  const pos=new Map(safe.map(([i,j],k)=>[key(i,j),k]))
  const successor=safe.map(([i,j])=>pos.get(key(next[i],next[j])))
  assert(successor.every(Number.isInteger))
  assert(safe.length<=23)
  let best=n, closed=0
  for(let s=0;s<bit(safe.length);s++){
    let covered=0,valid=true
    for(let t=s;t;t&=t-1){
      const k=31-Math.clz32(t&-t)
      if(!(s&bit(successor[k]))){valid=false;break}
      const [i,j]=safe[k]
      covered|=bit(i)|bit(j)
    }
    if(valid){
      ++closed
      best=Math.min(best,n+bits(s)-bits(covered))
    }
  }
  return {best,closed}
}

// Weighted bipartite matching with labels local to each part.
function wm(edges){
  const L=new Map(),R=new Map()
  for(const [a,b,w=1] of edges){
    if(!L.has(a))L.set(a,[])
    if(!R.has(b))R.set(b,R.size)
    L.get(a).push([R.get(b),w])
  }
  assert(R.size<30)
  const rows=[...L.values()],memo=rows.map(()=>new Map())
  function go(i,taken){
    if(i===rows.length)return 0
    if(memo[i].has(taken))return memo[i].get(taken)
    let ans=go(i+1,taken)
    for(const [b,w] of rows[i])if(!(taken&bit(b)))
      ans=Math.max(ans,w+go(i+1,taken|bit(b)))
    memo[i].set(taken,ans)
    return ans
  }
  return go(0,0)
}
function layers({n,next,safe}){
  const fixed=i=>next[i]===i
  const vs=ids(n).filter(fixed)
  const D=safe.filter(([i,j])=>fixed(i)&&fixed(j))
  const pos=new Map(D.map(([i,j],k)=>[key(i,j),k]))
  const U=D.map(()=>[])
  const T=[]
  for(const [a,b] of safe)if(!fixed(a)&&!fixed(b)){
    const k=pos.get(key(next[a],next[b]))
    U[k].push([a,b])
    T.push([a,b,k])
  }
  const pre=vs.map(v=>ids(n).filter(i=>!fixed(i)&&next[i]===v).length)
  const W=D.map(([i,j],k)=>[i,j,U[k].length?2:1])
  return {n,next,vs,D,T,U,sparse:pre.every(x=>x<=1),candidate:n-wm(W)}
}
function residual({n,D,T}){
  let saving=0
  function go(i,used,locks){
    if(i===T.length){
      const forced=D.filter((_,k)=>locks&bit(k)), V=ends(forced)
      const rest=D.filter(([a,b])=>!V.has(a)&&!V.has(b))
      saving=Math.max(saving,bits(used)/2+V.size-forced.length+wm(rest))
      return
    }
    go(i+1,used,locks)
    const [a,b,k]=T[i], mask=bit(a)|bit(b)
    if(!(used&mask))go(i+1,used|mask,locks|bit(k))
  }
  go(0,0,0)
  return n-saving
}

// Only edges with a nonempty lift graph matter in the path forest.
// A segment consists of one or more edges. Ordinary residual edges can
// touch any two unoccupied vertices, including boundary/interior pairs.
function segments({n,vs,D,U}){
  const nbr=new Map(vs.map(v=>[v,[]]))
  D.forEach(([a,b],i)=>{if(U[i].length){nbr.get(a).push([b,i]);nbr.get(b).push([a,i])}})
  if(vs.some(v=>nbr.get(v).length>2))return null
  const choices=[],seen=new Set()
  for(const v of vs)if(nbr.get(v).length===1&&!seen.has(v)){
    const path=[v],ed=[]
    seen.add(v)
    let cur=v
    for(;;){
      const t=nbr.get(cur).find(([u])=>!seen.has(u))
      if(!t)break
      cur=t[0];seen.add(cur);path.push(cur);ed.push(t[1])
    }
    for(let i=0;i<ed.length;i++){
      let mask=bit(path[i]), lifted=[]
      for(let j=i;j<ed.length;j++){
        mask|=bit(path[j+1]);lifted.push(...U[ed[j]])
        choices.push([mask,1+wm(lifted)])
      }
    }
  }
  if(vs.some(v=>nbr.get(v).length&&!seen.has(v)))return null
  function select(start,taken){
    let best=wm(D.filter(([a,b])=>!(taken&(bit(a)|bit(b)))))
    for(let k=start;k<choices.length;k++){
      const [mask,gain]=choices[k]
      if(!(taken&mask))best=Math.max(best,gain+select(k+1,taken|mask))
    }
    return best
  }
  return n-select(0,0)
}

// Enumerate rich edges and the incident star edges, then two ordinary
// weighted matchings. For zero rich edges this is the capacity 1/2 theorem.
// Condition: maximum degree of nonempty projected edges <= 2 (cycles OK).
function parameterized({n,vs,D,U}){
  const active=ids(D.length).filter(k=>U[k].length), rank=U.map(wm)
  const rich=active.filter(k=>rank[k]>=2), core=ends(rich.map(k=>D[k]))
  const local=active.filter(k=>D[k].some(v=>core.has(v)))
  const cap=new Map()
  const options=(k,v)=>new Set(U[k].map(e=>e[D[k].indexOf(v)]))
  for(const v of vs){
    const inc=active.filter(k=>D[k].includes(v))
    if(inc.length>2)return null
    if(core.has(v))continue
    const choices=new Set(inc.flatMap(k=>[...options(k,v)]))
    cap.set(v,inc.length===2&&choices.size>=2?2:1)
  }
  assert(local.length<=3*rich.length)
  let best=0
  const M=n+1
  for(let t=0;t<bit(local.length);t++){
    const chosen=local.filter((_,k)=>t&bit(k)), covered=ends(chosen.map(k=>D[k]))
    const inner=[], reserved=new Map()
    let dummies=0,stars=0
    for(const k of chosen){
      if(rank[k]>1){inner.push(...U[k]);continue}
      stars++
      for(const v of D[k]){
        if(core.has(v)){
          const dummy='d'+(dummies++)
          for(const w of options(k,v))inner.push(D[k][0]===v?[w,dummy,M]:[dummy,w,M])
        } else reserved.set(v,(reserved.get(v)||0)+1)
      }
    }
    const extra=wm(inner)-M*dummies
    if(extra<0)continue
    const slots=new Map()
    for(const v of vs){
      const c=core.has(v)?Number(!covered.has(v)):cap.get(v)-(reserved.get(v)||0)
      if(c<0)break
      slots.set(v,ids(c).map(i=>[key(v,i),Number(!i&&!covered.has(v))]))
    }
    if(slots.size!==vs.length)continue
    const outer=[]
    D.forEach(([a,b],k)=>{
      const cost=Number(!U[k].length||core.has(a)||core.has(b))
      for(const [x,p] of slots.get(a))for(const [y,q] of slots.get(b))
        if(p+q>cost)outer.push([x,y,p+q-cost])
    })
    best=Math.max(best,covered.size-chosen.length+stars+extra+wm(outer))
  }
  return {best:n-best,r:rich.length,local:local.length}
}


// Independent reduction for a matching of rank >= 2 edges. No branching.
// Compute the available rank after reserving a possible star witness at
// each end. The two one-unit losses are either additive or shared.
function separate({n,vs,D,U}){
  const active=ids(D.length).filter(k=>U[k].length),rank=U.map(wm)
  const rich=active.filter(k=>rank[k]>=2), core=ends(rich.map(k=>D[k]))
  if(core.size!==rich.length*2)return null
  const inc=v=>active.filter(k=>D[k].includes(v))
  if(vs.some(v=>inc(v).length>2))return null
  const choices=(k,v)=>new Set(U[k].map(e=>e[D[k].indexOf(v)]))
  let base=0,shared=0
  const slots=new Map(),edges=[]
  for(const v of vs)if(!core.has(v)){
    const local=inc(v), all=new Set(local.flatMap(k=>[...choices(k,v)]))
    const cap=local.length===2&&all.size>=2?2:1
    slots.set(v,ids(cap).map(i=>[key(v,i),Number(!i)]))
  }
  for(const k of rich){
    const [a,b]=D[k], R=rank[k]
    const stub=v=>{
      const j=inc(v).find(h=>h!==k)
      return j===undefined?[null]:[...choices(j,v)]
    }
    const penalty=(l,r)=>{
      let m=0
      for(const x of (l?stub(a):[null]))for(const y of (r?stub(b):[null]))
        m=Math.max(m,wm(U[k].filter(([u,v])=>x!==u&&y!==v)))
      return R-1-Math.max(0,m-1)
    }
    const p=penalty(true,false),q=penalty(false,true),z=penalty(true,true)
    base+=1+R
    if(z===p+q){
      slots.set(a,[[key(a,0),-p]])
      slots.set(b,[[key(b,0),-q]])
    }else{
      assert.deepEqual([p,q,z],[1,1,1])
      slots.set(a,[[key(a,0),0]])
      slots.set(b,[[key(b,0),0]])
      edges.push([key(a,0),key(b,0),1])
      base--;shared++
    }
  }
  D.forEach(([a,b],k)=>{
    if(rank[k]>=2||(!rank[k]&&(core.has(a)||core.has(b))))return
    for(const [x,p] of slots.get(a))for(const [y,q] of slots.get(b))
      if(p+q>Number(!rank[k]))edges.push([x,y,p+q-Number(!rank[k])])
  })
  return {best:n-(base+wm(edges)),shared}
}


// Combined bound. Branch only on rich edges with rich neighbours and
// their incident stars. Solve each other rich edge as a two-port component.
function hybrid({n,vs,D,U}){
  const active=ids(D.length).filter(k=>U[k].length),rank=U.map(wm)
  const rich=active.filter(k=>rank[k]>=2)
  const inc=v=>active.filter(k=>D[k].includes(v))
  if(vs.some(v=>inc(v).length>2))return null
  const joint=new Set(vs.filter(v=>inc(v).filter(k=>rank[k]>=2).length===2))
  const center=rich.filter(k=>D[k].some(v=>joint.has(v)))
  const isolated=rich.filter(k=>!center.includes(k))
  const C=ends(center.map(k=>D[k])),I=ends(isolated.map(k=>D[k]))
  const local=active.filter(k=>D[k].some(v=>C.has(v)))
  assert(local.length<=4*joint.size)
  const options=(k,v)=>new Set(U[k].map(e=>e[D[k].indexOf(v)]))
  const M=n+1
  let best=0
  for(let t=0;t<bit(local.length);t++){
    const chosen=local.filter((_,k)=>t&bit(k)), covered=ends(chosen.map(k=>D[k]))
    const inner=[], reserved=new Map()
    let dummies=0
    for(const k of chosen){
      if(rank[k]>1){inner.push(...U[k]);continue}
      for(const v of D[k]){
        if(C.has(v)){
          const dummy='d'+dummies++
          for(const w of options(k,v))inner.push(D[k][0]===v?[w,dummy,M]:[dummy,w,M])
        } else reserved.set(v,(reserved.get(v)||0)+1)
      }
    }
    const m=wm(inner)-M*dummies
    if(m<0)continue
    let base=m+[...covered].filter(v=>!I.has(v)).length-chosen.filter(k=>rank[k]>1).length
    const slots=new Map(),edges=[]
    for(const v of vs)if(!I.has(v)){
      const adj=inc(v),all=new Set(adj.flatMap(k=>[...options(k,v)]))
      const cap=adj.length===2&&all.size>=2?2:1
      const c=C.has(v)?Number(!covered.has(v)):cap-(reserved.get(v)||0)
      if(c<0)break
      slots.set(v,ids(c).map(i=>[key(v,i),Number(!i&&!covered.has(v))]))
    }
    if(slots.size+I.size!==vs.length)continue
    for(const k of isolated){
      const [a,b]=D[k],R=rank[k]
      const stub=v=>{
        const j=inc(v).find(h=>h!==k)
        return j===undefined?[null]:[...options(j,v)]
      }
      const penalty=(l,r)=>{
        let m=0
        for(const x of (l?stub(a):[null]))for(const y of (r?stub(b):[null]))
          m=Math.max(m,wm(U[k].filter(([u,v])=>x!==u&&y!==v)))
        return R-1-Math.max(0,m-1)
      }
      let p=penalty(true,false),q=penalty(false,true)
      const z=penalty(true,true)
      base+=R+1
      if(z!==p+q){
        assert.deepEqual([p,q,z],[1,1,1])
        p=q=0;base--
        if(!reserved.has(a)&&!reserved.has(b))edges.push([key(a,0),key(b,0),1])
      }
      for(const [v,d] of [[a,p],[b,q]]){
        if(reserved.has(v))base-=d
        slots.set(v,reserved.has(v)?[]:[[key(v,0),-d]])
      }
    }
    D.forEach(([a,b],k)=>{
      const plain=Number(rank[k]!==1||C.has(a)||C.has(b))
      if(plain&&(I.has(a)||I.has(b)))return
      for(const [x,p] of slots.get(a))for(const [y,q] of slots.get(b))
        if(p+q>plain)edges.push([x,y,p+q-plain])
    })
    best=Math.max(best,base+wm(edges))
  }
  return {best:n-best,joint:joint.size,local:local.length,mixedBlocks:Boolean(joint.size&&I.size)}
}

const totals=()=>({cases:0,closed:0,sparse:0,underestimateSaving:0,withMixed:0,separate:0,shared:0,
                   hybrid:0,mixedBlocks:0,
                   coincident:0,exactThreshold:0,segments:0,slots:0,rich:0,maxRich:0})
function check(g,s){
  const a=direct(g), z=layers(g), r=residual(z), q=segments(z), w=parameterized(z)
  const h=separate(z)
  const j=hybrid(z)
  if(j){s.hybrid++;s.mixedBlocks+=Number(j.mixedBlocks);assert.equal(j.best,a.best)}
  if(h){s.separate++;s.shared+=Number(h.shared>0);assert.equal(h.best,a.best)}
  assert.equal(a.best,r)
  if(z.sparse)assert.equal(a.best,z.candidate)
  assert(z.candidate>=a.best)
  if(q!==null){assert.equal(q,a.best);s.segments++}
  if(w){
    assert.equal(w.best,a.best)
    if(w.r)s.rich++;else s.slots++
    s.maxRich=Math.max(s.maxRich,w.r)
  }
  ++s.cases;s.closed+=a.closed;s.sparse+=Number(z.sparse)
  s.underestimateSaving+=Number(z.candidate!==a.best)
  s.withMixed+=Number(g.safe.length!==z.D.length+z.T.length)
  if(g.p){
    const distances=g.safe.map(([a,b])=>dist(g.p[a],g.p[b]))
    s.coincident+=Number(distances.includes(0))
    s.exactThreshold+=Number(distances.includes(10))
  }
  return {...a,candidate:z.candidate,sparse:z.sparse,down:z.D.length,up:z.T.length,
          mixed:g.safe.length-z.D.length-z.T.length,segments:q,parameterized:w,separate:h}
}

const examples=totals()
function example(name,A,B,f,expected,candidate,k=8){
  const g=fromPoints(A.map(p=>H(p,k)),B.map(p=>H(p,k)),f)
  const result=check(g,examples)
  assert.equal(result.best,expected);assert.equal(result.candidate,candidate)
  console.log(JSON.stringify({name,k,n:g.n,...result}))
}
const A=[[0,0],[1,2],[0,4],[0,7],[4,0],[7,0]],
      B=[[1,1],[-1,1],[1,4],[1,7],[4,1],[7,1]]
for(const k of [8,10]){
  example('swap',A,B,sort,6,6,k)
  example('lower',A,B,clip,7,8,k)
  example('collision',[[0,0],[4,0],[7,0]],[[1,1],[4,1],[7,1]],clip,3,4,k)
  example('two-stars',[[0,0],[2,2],[5,0],[8,2]],[[1,1],[5,1],[8,1]],clip,4,5,k)
  example('shared-loss',[[0,0],[2,2],[6,0],[6,2],[9,2],[12,2]],
          [[1,1],[3,3],[6,1],[9,1],[12,1],[6,3]],clip,7,8,k)
  const a=[[0,0],[2,2],[6,0],[6,2],[9,2]],b=[[1,1],[3,3],[6,1],[9,1],[6,3]]
  example('boundary-only',a,b,clip,6,6,k)
  example('boundary-and-interior',[...a,[2,4]],[...b,[-1,1]],clip,7,8,k)
  const a3=[[0,0],[2,2],[6,0],[6,2],[9,0],[9,2]],b3=[[1,1],[6,1],[9,1]]
  example('adjacent',a3,b3,clip,6,7,k)
  example('adjacent-with-interior',a3,[...b3,[-1,1]],clip,6,7,k)
  example('mixed',[[0,0],[2,0]],[[1,1]],clip,2,2,k)
  example('same-readout',[[0,0],[2,0]],[[0,0],[2,0]],clip,2,2,k)
}
console.log(JSON.stringify({examples}))

// Exhaustive two-colour test on the grid 0..4 with 1..4 states per side.
// A side has no repeated point and is closed under the specified operation.
function configurations(f){
  const pts=ids(5).flatMap(i=>ids(5).map(j=>H([i,j],10))),out=[]
  function search(start,P){
    if(P.length&&P.every(p=>P.some(q=>dist(q,f(p))===0)))out.push(P)
    if(P.length===4)return
    for(let i=start;i<pts.length;i++)
      if(P.every(p=>dist(p,pts[i])>10))search(i+1,[...P,pts[i]])
  }
  search(0,[])
  return out
}
for(const f of [sort,clip]){
  const side=configurations(f),t=totals()
  for(const a of side)for(const b of side)check(fromPoints(a,b,f),t)
  console.log(JSON.stringify({test:'grid',map:f.name,side:side.length,...t}))
}

// Abstract path with four fixed vertices and two upstream copies of each.
// Additional interior vertices can compete for boundary matches. Sweep ALL
// 2^12 lift patterns for each attachment graph.
// No claim that these additional abstract instances are all geometric.
function chain(m,mask,attachment){
  const left=i=>i%2===0
  const ord=(a,b)=>left(a)?[a,b]:[b,a]
  const next=ids(m),safe=[]
  for(let i=0;i<m;i++)next.push(i,i)
  for(let i=0;i<m-1;i++){
    safe.push(ord(i,i+1))
    for(let a=0;a<2;a++)for(let b=0;b<2;b++)
      if(mask&bit(i*4+a*2+b)){
        const l=m+2*i+a,r=m+2*i+2+b
        safe.push(left(i)?[l,r]:[r,l])
      }
  }
  if(attachment>0){
    const l=next.length,r=l+1
    next.push(l,r)
    for(let i=0;i<m;i++)if(attachment===1||i===0||i===m-1)
      safe.push(left(i)?[i,r]:[l,i])
    if(attachment===2)safe.push([l,r])
  }
  return {n:next.length,next,safe}
}
for(let attachment=0;attachment<=2;attachment++){
  const t=totals()
  for(let mask=0;mask<4096;mask++)check(chain(4,mask,attachment),t)
  console.log(JSON.stringify({test:'abstract',m:4,attachment,...t}))
}
// Additional six-vertex paths with two adjacent high-rank edges and a
// separate high-rank edge. Junction stars connect the two blocks.
// Masks 9 and 6 encode opposite perfect matchings on a 2 x 2 pair.
{
  const t=totals()
  for(const a of [9,6,15])for(const b of [9,6,15])
    for(const c of [1,3,4,8,10])for(const d of [9,6,15])
      for(const e of [0,1,3,5]) {
        const mask=a+(b<<4)+(c<<8)+(d<<12)+(e<<16)
        check(chain(6,mask,0),t)
      }
  console.log(JSON.stringify({test:'hybrid',m:6,...t}))
}
console.log(JSON.stringify({assertions:'PASS'}))
