// Node.js, no packages. All heights are integer hundredths of a millimetre.
// Solvers receive only the height pairs and their successor map, not the source graph.
import assert from 'node:assert/strict'
const bit=i=>1<<i
const count=x=>{let n=0;for(;x;x&=x-1)++n;return n}
const key=(x,y)=>x+','+y
const close=(a,b)=>Math.max(Math.abs(a[0]-b[0]),Math.abs(a[1]-b[1]))<=10

function make(m,E) {
  assert(m>=2)
  const base=[],ordinary=[],selectors=[],parts=[],rows=[]
  const p=j=>[2*j,0], b=j=>[2*j,1], q=j=>[2*j,2]
  for(let x=0;x<2*m-1;x++)base.push([x,0])
  for(let x=0;x<2*m-2;x++)ordinary.push([[x,0],[x+1,0]])
  for(let j=0;j<m;j++){
    base.push(b(j),q(j));ordinary.push([b(j),q(j)]);selectors.push([p(j),b(j)])
  }
  parts.push(base,...ordinary)
  for(const [u,v] of E){
    assert(0<=u&&u<v&&v<m)
    const row=[b(u)]
    for(let x=2*u;x<=2*v;x++)row.push([x,0])
    row.push(b(v));parts.push(row);rows.push(row)
  }
  const H=100+8*(6*(parts.length-1)+2)
  const states=[],points=[],intended=new Set(),ids=new Map()
  const label=(a,b)=>key(Math.min(a,b),Math.max(a,b))
  parts.forEach((part,k)=>{
    for(const [x,t] of part){
      const y=6*k+t
      assert(!ids.has(key(x,y)))
      ids.set(key(x,y),states.length)
      points.push([x,y])
      states.push({side:(x+y)%2,h:[H+8*(x+y),H+8*(x-y)]})
    }
    function add(u,v){
      const i=ids.get(key(u[0],6*k+u[1])),j=ids.get(key(v[0],6*k+v[1]))
      intended.add(label(i,j))
    }
    if(k===0)for(const [u,v] of ordinary.concat(selectors))add(u,v)
    else for(let j=1;j<part.length;j++)add(part[j-1],part[j])
  })
  // Implement one and the same physical operation from the two readings alone.
  const reverse=new Map(states.map(({h},s)=>[key(...h),s]))
  assert.equal(reverse.size,states.length)
  for(const [s,z] of states.entries()){
    const mean=(z.h[0]+z.h[1])/2, tilt=(z.h[0]-z.h[1])/2
    const folded=Math.abs(tilt-48*Math.round(tilt/48))
    z.next=reverse.get(key(mean+folded,mean-folded))
    assert.notEqual(z.next,undefined)
    const [x,y]=points[s]
    assert.equal(z.next,ids.get(key(x,y%6)))
    assert.equal(z.side,states[z.next].side)
    assert(Math.min(...z.h)>0)
  }
  const actual=new Set(),degrees=states.map(()=>0)
  for(const [i,x] of states.entries()){
    assert.equal(states[x.next].next,x.next)
    for(let j=0;j<i;j++){
      const y=states[j]
      const d=(a,b)=>Math.max(Math.abs(a[0]-b[0]),Math.abs(a[1]-b[1]))
      const now=d(x.h,y.h),later=d(states[x.next].h,states[y.next].h)
      assert(later<=now)
      if(now<=10){
        assert.equal(now,8); assert.notEqual(x.side,y.side)
        actual.add(label(i,j));++degrees[i];++degrees[j]
      }else assert(now>=16)
    }
  }
  assert.deepEqual(actual,intended)
  assert(Math.max(...degrees)<=3)
  return {states,H,maxDegree:Math.max(...degrees)}
}

function graph(states){
  const fixed=[],top=[],bottomIndex=new Map()
  for(const [i,x] of states.entries())if(!x.side){
    for(const [j,y] of states.entries())if(y.side&&close(x.h,y.h)){
      if(x.next===i&&y.next===j){
        bottomIndex.set(key(i,j),fixed.length);fixed.push([i,j])
      }else{
        assert(x.next!==i&&y.next!==j);top.push([i,j])
      }
    }
  }
  const parent=top.map(([i,j])=>bottomIndex.get(key(states[i].next,states[j].next)))
  assert(parent.every(i=>Number.isInteger(i)))
  return {fixed,top,parent,n:states.length}
}

// Direct A1 enumeration. Select every possible downstream subset, then visit
// every subset of enabled edges. Shared endpoints allowed, no matching assumption.
function direct({fixed,top,parent,n}){
  let best=n,closed=0
  const touched=new Uint8Array(n)
  function add(i,j){return 1-Number(!touched[i]++)-Number(!touched[j]++)}
  function drop(i,j){--touched[i];--touched[j]}
  function dfs(allowed,k,cost){
    if(k===allowed.length){++closed;if(cost<best)best=cost;return}
    dfs(allowed,k+1,cost)
    const [i,j]=allowed[k]
    dfs(allowed,k+1,cost+add(i,j));drop(i,j)
  }
  for(let D=0;D<bit(fixed.length);D++){
    touched.fill(0)
    let cost=n
    for(let i=0;i<fixed.length;i++)if(D&bit(i))cost+=add(...fixed[i])
    dfs(top.filter((_,i)=>D&bit(parent[i])),0,cost)
  }
  return {best,closed}
}

// Independent A1 layer-budget enumeration for larger tests. A general
// bipartite matching algorithm sees no path labels or predicted row capacities.
function layer({fixed,top,parent,n}){
  const left=new Map(),N=bit(fixed.length)
  for(let i=0;i<top.length;i++){
    const [a,b]=top[i]
    if(!left.has(a))left.set(a,[])
    left.get(a).push([b,bit(parent[i])])
  }
  const starts=[...left.keys()],mate=new Int32Array(n),seen=new Int32Array(n)
  const ends=fixed.map(([i,j])=>bit(i)|bit(j))
  assert(fixed.every(([i,j])=>Math.max(i,j)<31))
  let best=n,stamp=0,D=0
  function augment(a){
    for(const [b,mask] of left.get(a)){
      if(!(D&mask)||seen[b]===stamp)continue
      seen[b]=stamp
      if(mate[b]===-1||augment(mate[b])){mate[b]=a;return true}
    }
    return false
  }
  for(;D<N;D++){
    let vertices=0
    for(let t=D;t;t&=t-1)vertices|=ends[31-Math.clz32(t&-t)]
    let cost=n+count(D)-count(vertices)
    mate.fill(-1)
    for(const a of starts){++stamp;if(augment(a))--cost}
    if(cost<best)best=cost
  }
  return {best,masks:N}
}

function cover(m,E){
  let tau=m
  for(let s=0;s<bit(m);s++)
    if(E.every(([u,v])=>s&(bit(u)|bit(v))))tau=Math.min(tau,count(s))
  return tau
}

for(let m=2;m<=4;m++){
  const possible=[]
  for(let i=0;i<m;i++)for(let j=i+1;j<m;j++)possible.push([i,j])
  const cases=bit(possible.length)
  let masks=0,closed=0
  for(let s=0;s<cases;s++){
    const E=possible.filter((_,i)=>s&bit(i))
    const {states,H,maxDegree}=make(m,E)
    const g=graph(states), tau=cover(m,E)
    const base=2*(3*m-2)+E.reduce((s,[u,v])=>s+v-u+2,0)
    const a=layer(g)
    masks+=a.masks
    assert.equal(a.best,base+tau)
    const small=m<=3?direct(g):undefined
    if(small){assert.equal(small.best,a.best);closed+=small.closed}
    if(s===cases-1)console.log(JSON.stringify({completeGraph:m,states:states.length,
      maxDegree,offsetInHundredths:H,bottomEdges:g.fixed.length,
      upstreamEdges:g.top.length,base,tau,viaLayer:a.best,viaDirect:small}))
  }
  console.log(JSON.stringify({m,cases,downstreamMasks:masks,closedSubsets:m<=3?closed:null,errors:0}))
}
