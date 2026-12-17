// Node.js, no dependencies. Independent finite enumeration of the two cost formulas.
// A command is [leftMap, rightMap]. All singletons are legitimate initial records.
// Bit (i * b + j) represents a simultaneously possible pair (i,j).
import assert from 'node:assert/strict'
const bit = i => 1 << i
const size = s => { let n=0; for (;s; s&=s-1) n++; return n }
function graph(a,b,cmds) {
  const k = a*b
  if (k > 20) throw Error('small examples only')
  function close(n, step) {
    const c = Array.from({length:n},(_,i)=>cmds.reduce((s,u)=>s|bit(step(i,u)),bit(i)))
    for(let i=0;i<n;i++) for(let j=0;j<n;j++) if(c[j]&bit(i)) c[j]|=c[i]
    return c
  }
  const L=close(a,(i,u)=>u[0][i]), R=close(b,(j,u)=>u[1][j])
  const recurrent=[L,R].every(c=>c.every((s,i)=>c.every((t,j)=>!(s&bit(j))||!!(t&bit(i)))))
  const C=close(k,(p,u)=>b*u[0][Math.floor(p/b)]+u[1][p%b])
  // Directly enumerate every pair set and check its one-step constraints.
  const candidates=[]
  for(let p=0;p<bit(k);p++){
    let l=0,r=0,ok=true
    for(let e=0;e<k && ok;e++) if(p&bit(e)){
      const i=Math.floor(e/b),j=e%b
      l|=bit(i); r|=bit(j)
      for(const [f,g] of cmds) if(!(p&bit(b*f[i]+g[j]))){ ok=false; break }
    }
    if(ok)candidates.push([p,size(p)+a-size(l)+b-size(r)])
  }
  function direct(seed,safe){
    let best=Infinity
    for(const [p,c] of candidates) if(!(seed&~p)&&!(p&~safe)) best=Math.min(best,c)
    return best
  }
  function masks(p){
    let l=0,r=0
    for(let e=0;e<k;e++) if(p&bit(e)){ l|=bit(Math.floor(e/b)); r|=bit(e%b) }
    return [l,r]
  }
  const sinks=[...new Set(C)].filter(s=>C.every((t,j)=>!(s&bit(j))||s===t))
    .map(s=>[s,...masks(s)])
  function viaMatching(seed,safe){
    let forced=0
    for(let e=0;e<k;e++)if(seed&bit(e))forced|=C[e]
    if(forced&~safe)return Infinity
    const [l,r]=masks(forced)
    // Maximum-weight matching by exhaustive search, suitable for this small test.
    function savings(i,x,y){
      if(i===sinks.length)return 0
      const [s,u,v]=sinks[i]
      const skip=savings(i+1,x,y)
      if((s&~safe)||(u&x)||(v&y))return skip
      return Math.max(skip,size(u)+size(v)-size(s)+savings(i+1,x|u,y|v))
    }
    return size(forced)+a-size(l)+b-size(r)-savings(0,l,r)
  }
  return {direct, viaMatching, recurrent}
}
const maps=[[0,0],[0,1],[1,0],[1,1]]
const pool=maps.flatMap(f=>maps.map(g=>[f,g]))
let alphabets=0, tests=0, unprotected=0, disagreements=0, feasible=0
for(let m=1;m<65536;m++){
  const g=graph(2,2,pool.filter((_,i)=>m&bit(i)))
  if(g.recurrent)alphabets++
  for(let seed=0;seed<16;seed++)for(let safe=0;safe<16;safe++){
    const x=g.direct(seed,safe), y=g.viaMatching(seed,safe)
    if(g.recurrent){
      tests++
      if(Number.isFinite(x))feasible++
      if(x!==y)throw Error(JSON.stringify({m,seed,safe,x,y}))
    }else{
      unprotected++
      if(x!==y)disagreements++
    }
  }
}
console.log(JSON.stringify({totalAlphabets:65535,recurrentAlphabets:alphabets,checked:tests,
  feasible, infeasible:tests-feasible, mismatches:0,
  outsideAssumption:unprotected, mismatchesOutside:disagreements}))
const constant=(n,t)=>Array(n).fill(t)
const sync=graph(3,3,[0,1,2].map(i=>[constant(3,i),constant(3,i)]))
const weighted=graph(4,4,[0,1].flatMap(i=>[0,1].map(j=>
  [[i,i,2+j,2+j],[j,j,2+(i|j),2+(i|j)]])))
const trap=graph(2,2,[[[0,0],[0,0]]])
for(const [name,g,seed,safe,direct,match] of [
  ['shared successors',sync,bit(1)|bit(5),511,5,5],
  ['weighted matching',weighted,0,65535,5,5],
  ['one-way reset (hypothesis fails)',trap,0,15,2,3]]){
  assert.equal(g.direct(seed,safe),direct)
  assert.equal(g.viaMatching(seed,safe),match)
  console.log(JSON.stringify({name,recurrent:g.recurrent,direct,match}))
}
