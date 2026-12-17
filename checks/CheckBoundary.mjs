// Run: node CheckBoundary.mjs. Independent checks of the formulas, no external packages.
import assert from 'node:assert/strict'
const bit = i => 1 << i
const pc = mask => { let n=0; for(; mask; mask &= mask-1) ++n; return n }

// Direct enumeration of A1 pair subsets. No edges are required at initialization.
function pairOpt(L,R,F,G,edges) {
  assert(edges.length <= 22)
  const after = edges.map(([x,y])=>edges.findIndex(([i,j])=>i===F[x] && j===G[y]))
  let best=L+R, closed=0, bestWithoutPrivate=Infinity
  for(let P=0;P<bit(edges.length);++P){
    let usedL=0,usedR=0,ok=true
    for(let t=P;t;t&=t-1){
      const i=31-Math.clz32(t&-t)
      if(after[i]<0 || !(P&bit(after[i]))){ok=false; break}
      usedL|=bit(edges[i][0]); usedR|=bit(edges[i][1])
    }
    if(!ok)continue
    ++closed
    const cost=pc(P)+L+R-pc(usedL)-pc(usedR)
    best=Math.min(best,cost)
    if(!(P&1))bestWithoutPrivate=Math.min(bestWithoutPrivate,cost)
  }
  return {best,closed,bestWithoutPrivate}
}

// Test the reduction including empty sets, duplicate columns, isolated elements and k=0.
const audit={coverable:0,uncoverable:0,edgeSubsets:0,closed:0,uncoverableChecked:0}
for(let n=0;n<=3;++n)for(let m=0;m<=3;++m)for(let code=0;code<bit(n*m);++code){
  const inc=[]
  for(let i=0;i<n;++i)for(let j=0;j<m;++j)if(code&bit(i*m+j))inc.push([i,j])
  let tau=Infinity,penalty=Infinity
  for(let S=0;S<bit(m);++S){
    let hit=0
    for(const [i,j] of inc)if(S&bit(j))hit|=bit(i)
    if(pc(hit)===n)tau=Math.min(tau,pc(S))
    penalty=Math.min(penalty,pc(S)+n-pc(hit))
  }
  // left: p,q_j,a_i. right: z,b_j,y_ij.
  const L=m+1+n, R=m+1+inc.length
  const F=Array.from({length:L},(_,x)=>x<=m?x:0)
  const G=Array.from({length:R},(_,y)=>y<=m?y:1+inc[y-m-1][1])
  assert(F.every(x=>F[x]===x)&&G.every(x=>G[x]===x))
  const declared=new Set(['0,0'])
  for(let j=1;j<=m;++j) {declared.add(j+','+j);declared.add('0,'+j)}
  inc.forEach(([i],r)=>declared.add((m+1+i)+','+(m+1+r)))
  const adjacent=(x,y)=>x<L && y>=L ? declared.has(x+','+(y-L)) :
    x>=L && y<L && declared.has(y+','+(x-L))
  const table=Array.from({length:L+R},(_,x)=>Array.from({length:L+R},
    (_,q)=>x===q?0:adjacent(x,q)?2:4))
  const diff=(x,y)=>Math.max(...table[x].map((t,i)=>Math.abs(t-table[y][i])))
  const next=x=>x<L?F[x]:L+G[x-L]
  const edges=[]
  for(let x=0;x<L+R;++x)for(let y=x+1;y<L+R;++y){
    const now=diff(x,y), later=diff(next(x),next(y))
    assert.equal(now<=2,!!adjacent(x,y))
    // Continuous ruled height field: extrema of differences bounded by corner extrema.
    assert.equal(Math.max(now,later)<=2,!!adjacent(x,y))
    if(now<=2)edges.push([x,y-L])
  }
  assert.equal(edges.length,declared.size)
  const out=pairOpt(L,R,F,G,edges)
  assert.equal(out.best,m+1+inc.length+penalty)
  if(tau===Infinity){++audit.uncoverable; ++audit.uncoverableChecked}
  else {
    assert.equal(out.best,m+1+inc.length+tau)
    ++audit.coverable
    audit.edgeSubsets+=bit(edges.length); audit.closed+=out.closed
  }
  if(n===3 && m===3 && code===0b101110011){
    console.log(JSON.stringify({example:'three sets',tau,incidences:inc.length,
      best:out.best,closed:out.closed,checked:bit(edges.length)}))
  }
}
console.log(JSON.stringify(audit))

// Single scalar reading, tolerance 1/2. Fixed points sorted by reading.
// Segment recurrence uses maximum bipartite matching on strictly upstream vertices.
function intervalOpt(A,B,F,G) {
  const roots=[]
  F.forEach((x,i)=>{if(x===i)roots.push({side:0,id:i,t:A[i]})})
  G.forEach((y,j)=>{if(y===j)roots.push({side:1,id:j,t:B[j]})})
  roots.sort((x,y)=>x.t-y.t)
  const pos=(s,i)=>roots.findIndex(v=>v.side===s&&v.id===i)
  const links=roots.map((u,i)=>i>0&&u.side!==roots[i-1].side&&u.t-roots[i-1].t<=1)
  function matching(l,r){
    const mate=Array(B.length).fill(-1)
    function add(x,seen){
      for(let y=0;y<B.length;++y){
        if(seen[y]||G[y]===y||Math.abs(A[x]-B[y])>1)continue
        const a=pos(0,F[x]),b=pos(1,G[y])
        if(Math.min(a,b)<l||Math.max(a,b)>r||Math.abs(a-b)!==1)continue
        seen[y]=true
        if(mate[y]===-1||add(mate[y],seen)){mate[y]=x;return true}
      }
      return false
    }
    let count=0
    for(let x=0;x<A.length;++x)if(x!==F[x] && add(x,[]))++count
    return count
  }
  const dp=[0]
  for(let r=0;r<roots.length;++r){
    dp[r+1]=dp[r]
    for(let l=r-1;l>=0&&links[l+1];--l)
      dp[r+1]=Math.max(dp[r+1],dp[l]+1+matching(l,r))
  }
  return A.length+B.length-dp.at(-1)
}
function data(n,radix){
  return Array.from({length:radix**n},(_,k)=>Array.from({length:n},
    (_,i)=>Math.floor(k/radix**i)%radix))
}
const options=[]
for(const f of data(3,3))if(f.every(x=>f[x]===x))for(const a of data(3,5)){
  if(a.every((x,i)=>a.every((y,j)=>i>=j||
    Math.max(Math.abs(x-y),Math.abs(a[f[i]]-a[f[j]]))>1))) options.push([a,f])
}
let comparisons=0, deltas=0
for(const [A,F] of options)for(const [B,G] of options){
  const edges=[]
  A.forEach((x,i)=>B.forEach((y,j)=>{if(Math.abs(x-y)<=1)edges.push([i,j])}))
  const slow=pairOpt(A.length,B.length,F,G,edges).best
  const fast=intervalOpt(A,B,F,G)
  if(slow!==fast)++deltas
  assert.equal(slow,fast,JSON.stringify({A,B,F,G}))
  ++comparisons
}
console.log(JSON.stringify({example:'one scalar, 3+3 states, all idempotents, readings 0..4',
  optionsPerBranch:options.length,comparisons,deltas}))
