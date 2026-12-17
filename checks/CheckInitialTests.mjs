// Node, no external packages. Heights in micrometres. All evaluation points
// use dyadic fractions and all intermediate numerators are exactly representable.
import assert from 'node:assert/strict'
const ids=n=>Array.from({length:n},(_,i)=>i)
const bit=i=>1<<i
const subset=(a,b)=>(a&b)===a
const vecDist=(x,y)=>Math.max(...x.map((z,i)=>Math.abs(z-y[i])))
const report=x=>console.log(JSON.stringify(x))

// Independent scalar-machine oracle for 2+2 states. It enumerates actual
// output vectors and transition tables, then all admissible start choices.
// Upper endpoints suffice: any nonempty intersection of error intervals
// contains the smallest upper endpoint of its member intervals.
function functions(r,n,visit){
  const z=Array(n)
  function go(i){
    if(i===n){visit(z);return}
    for(const x of r){z[i]=x;go(i+1)}
  }
  go(0)
}
function tiny(x,f){
  const n=4,tol=1
  function future(i,j){
    for(let k=0;k<16;k++,i=f[i],j=f[j])if(Math.abs(x[i]-x[j])>2*tol)return false
    return true
  }
  if(future(0,1)||future(2,3))return
  const pairs=[[0,2],[0,3],[1,2],[1,3]], truth=Array(16).fill(99),fit=truth.slice()
  // A unique record per vertex, plus any subset of the four ambiguous records.
  const output=[...new Set(x.map(a=>a+tol))]
  const safe=pairs.map(([i,j])=>Math.abs(x[i]-x[j])<=2)
  const after=pairs.map(([i,j])=>2*f[i]+f[j]-2)
  for(let p=0;p<16;p++){
    if(pairs.some((_,i)=>(p&bit(i))&&(!safe[i]||!(p&bit(after[i])))))continue
    const pick=pairs.filter((_,i)=>p&bit(i)), price=pick.length+4-new Set(pick.flat()).size
    for(let h=0;h<16;h++)if(subset(h,p))fit[h]=Math.min(fit[h],price)
  }
  for(let m=1;m<=4;m++){
    // The general A1 result is used only for the post-check below.
    functions(ids(m),m,tick=>functions(output,m,read=>{
      tables++
      const starts=[]
      for(let a=0;a<n;a++){
        let mask=0
        candidate: for(let s=0;s<m;s++){
          let i=a,j=s
          for(let u=0;u<n*m;u++){
            if(Math.abs(x[i]-read[j])>tol)continue candidate
            i=f[i];j=tick[j]
          }
          mask|=bit(s)
        }
        if(!mask)return
        starts.push(mask)
      }
      const cover=pairs.reduce((mask,[a,b],i)=>mask|((starts[a]&starts[b])?bit(i):0),0)
      for(let h=0;h<16;h++)if(subset(h,cover))truth[h]=Math.min(m,truth[h])
    }))
  }
  assert.deepEqual(truth,fit)
  // Enumerate minimal infeasible sets independently at each allowed budget.
  for(let m=1;m<=4;m++){
    const bad=ids(16).filter(h=>fit[h]>m&&ids(4).every(i=>!(h&bit(i))||fit[h^bit(i)]<=m))
    for(let start=0;start<16;start++)for(let cut=0;cut<16;cut++){
      const ok=bad.every(h=>!subset(h,start)||(h&cut)!==0)
      assert.equal(ok,truth[start&~cut]<=m)
      hitChecks++
    }
  }
  machines++
}
let machines=0,tables=0,hitChecks=0
for(const x of [[0,4,2,6],[0,3,1,4],[0,3,2,5],[0,2,1,4],[0,3,0,3],[0,4,1,3],[0,2,3,5]]){
  functions([0,1],4,b=>tiny(x,[b[0],b[1],2+b[2],2+b[3]]))
}
report({test:'scalar programs',machines,initialPairSets:16*machines,tables,hitChecks})

// Physical examples. Each control net has nine heights; lateral coordinates
// are (20*p,10*q) mm. Use the Bernstein net itself to generate the records.
const bez=(t,[a,b,c])=>(1-t)**2*a+2*t*(1-t)*b+t*t*c
const Z=(r,u,v)=>bez(u,r.net.map(row=>bez(v,row)))
function sample(x,j,t){
  const y=t?9-j:j, code=4*t+[0,1,1,2][j],region=Math.min(1,x/2)
  const a=t?1-region:region, d=j===2?(1-2*t)*a:0
  const net=[0,2,0].map(g=>[0,1,2].map(h=>
    10000+80*x+80*y*g*(h-1)+(h===1?50:0)+4*code*(1-g)+(h===1?80*d*g:0)))
  const r={x,j,t,y,side:(x+j)%2,code,d,net,link:0}
  const grid=ids(9).map(i=>i/8)
  r.val=grid.flatMap(u=>grid.map(v=>Z(r,u,v)))
  assert.equal(Z(r,0,0.5)-(Z(r,0,0)+Z(r,0,1))/2,25)
  return r
}
function family(k,history=false){
  const rows=[]
  for(const t of [0,1])for(let x=0;x<2*k-1;x++){
    for(const j of (x%2?[0,3]:[0,1,2,3]))rows.push(sample(x,j,t))
  }
  for(const r of rows)r.to=rows.findIndex(s=>s.t===0&&s.j===r.j&&s.x===r.x)
  if(history){
    const x=2*k+4,m=rows.length
    const a=sample(x,0,0),b=sample(x,0,0),c=sample(x,2,0)
    a.side=0;b.side=c.side=1;b.link=c.link=1
    a.to=m;b.to=m+2;c.to=m+2;rows.push(a,b,c)
  }
  const n=rows.length
  rows.forEach((r,i)=>{
    assert.equal(rows[r.to].to,r.to)
    assert.equal(rows[r.to].side,r.side)
    r.coarse=[Z(r,0,0),Z(r,1,0),Z(r,0,1),Z(r,1,1)].join()
    r.fine=r.coarse+','+Z(r,.5,.5)
    r.control=r.net.flat().join()
    r.source=r.control+','+r.link
    r.test=[Z(r,.5,.5),Z(r,.5,.25),Z(r,.5,1),r.link,Z(rows[r.to],.5,1)]
  })
  const close=rows.map(r=>rows.map(s=>vecDist(r.val,s.val)<=100))
  const possible=rows.map((r,i)=>rows.map((s,j)=>close[i][j]&&close[r.to][s.to]))
  const edges=[],coarsePairs=[]
  for(let i=0;i<n;i++)for(let j=i+1;j<n;j++){
    const r=rows[i],s=rows[j]
    if(r.side===s.side)assert(!possible[i][j])
    if(r.x<2*k&&s.x<2*k){
      const dist=Math.abs(r.x-s.x)+Math.abs(r.y-s.y)
      assert.equal(dist===1,close[i][j])
      assert.equal(dist===1,possible[i][j])
      if(dist===1)assert.equal(vecDist(r.val,s.val),80)
    }
    if(r.coarse===s.coarse)coarsePairs.push([i,j])
    if(close[i][j])edges.push([i,j])
  }
  assert.equal(edges.length,2*(7*k-4)+Number(history))
  assert.equal(coarsePairs.length,2*k+Number(history))
  return {k,n,rows,close,possible,edges,coarsePairs}
}

// Every noisy record can be handled by a maximal ambiguity class. In this
// family base labels have size at most 2 and observations have product errors.
const errors=[10,5,20,0,10], costs=[2,4,8,4,9],names=['A','B','E','H','V']
function unresolved(g,rep,mask){
  return g.coarsePairs.filter(([i,j])=>{
    const a=g.rows[i],b=g.rows[j]
    return a[rep]===b[rep]&&errors.every((eta,l)=>!(mask&bit(l))||
      Math.abs(a.test[l]-b.test[l])<=2*eta)
  })
}
function encode(g,amb){
  let out=0
  for(const [i,j] of amb){
    const a=g.rows[i],b=g.rows[j]
    if(a.x>=2*g.k){out|=bit(2*g.k);continue}
    assert.equal(a.x,b.x);assert.equal(a.t,b.t);assert.equal(a.x%2,0)
    assert.equal(Math.min(a.j,b.j),1);assert.equal(Math.max(a.j,b.j),2)
    out|=bit(a.x/2+g.k*a.t)
  }
  return out
}

// Direct search for deterministic start/read/tick programs. A cell lists
// truths the program must handle there. No matching or price formula.
// Output intervals intersect iff all pairwise intervals do (per query).
// Every missing tick can go to an existing label after adding its images,
// or to a fresh label. A cell may grow again when another edge points to it.
let nodes=0
function feasible(g,amb,M,dynamic){
  const {n,rows,possible}=g
  const covered=new Set(amb.flat())
  const records=[...amb,...ids(n).filter(i=>!covered.has(i)).map(i=>[i])]
  records.sort((a,b)=>b.length-a.length||rows[a[0]].side-rows[b[0]].side)
  const ok=(x,y)=>x.every(i=>y.every(j=>possible[i][j]))
  if(records.some(c=>!ok(c,c)))return false
  const inside=(x,y)=>x.every(i=>y.includes(i))
  const image=c=>[...new Set(c.map(i=>rows[i].to))]
  function run(cells,index){
    nodes++
    let wanted,next=index
    if(index<records.length){wanted=records[index];next++}
    else {
      if(!dynamic)return true
      for(const c of cells){
        const f=image(c)
        if(!cells.some(z=>inside(f,z))){wanted=f;break}
      }
      if(!wanted){
        // Materialize an actual transition table and an initializer.
        const start=records.map(c=>cells.findIndex(z=>inside(c,z)))
        const tick=cells.map(c=>cells.findIndex(z=>inside(image(c),z)))
        assert(start.every(i=>i>=0)&&tick.every(i=>i>=0))
        for(const cell of cells){
          // Values at min+tol give a common valid readout at every grid node.
          for(let q=0;q<rows[0].val.length;q++){
            const answer=Math.min(...cell.map(v=>rows[v].val[q]))+50
            for(const i of cell)assert(Math.abs(answer-rows[i].val[q])<=50)
          }
        }
        return true
      }
    }
    for(let j=0;j<cells.length;j++)if(ok(cells[j],wanted)){
      const copy=cells.slice()
      copy[j]=[...new Set([...cells[j],...wanted])]
      if(run(copy,next))return true
    }
    return cells.length<M&&run([...cells,wanted],next)
  }
  return run([],0)
}

// A second, exhaustive A1 relation check for k=2, including duplicate endpoints.
function rawPairs(g){
  const {rows,edges,n}=g
  const nxt=edges.map(([a,b])=>edges.findIndex(e=>e.includes(rows[a].to)&&e.includes(rows[b].to)))
  const best=Array(bit(2*g.k)).fill(Infinity)
  let closed=0
  for(let mask=0;mask<bit(edges.length);mask++){
    let ok=true,covered=0,count=0,held=0
    for(let x=mask;x;x&=x-1){
      const i=31-Math.clz32(x&-x)
      if(nxt[i]<0||!(mask&bit(nxt[i]))){ok=false;break}
      const [a,b]=edges[i]
      covered|=bit(a)|bit(b)
      count++
      if(rows[a].coarse===rows[b].coarse)held|=encode(g,[edges[i]])
    }
    if(!ok)continue
    closed++
    let price=n+count
    for(;covered;covered&=covered-1)--price
    for(let h=held;;h=(h-1)&held){
      best[h]=Math.min(best[h],price)
      if(!h)break
    }
  }
  report({test:'subset A1',k:g.k,subsets:bit(edges.length),closed})
  return best
}
function countProgram(g,amb,dynamic){
  // Same-side states are mutually separated, verified from numerical samples.
  const floor=Math.max(...[0,1].map(b=>g.rows.filter(r=>r.side===b).length))
  if(amb.some(([i,j])=>!g.possible[i][j]))return Infinity
  for(let m=floor;m<=g.n+amb.length;m++)if(feasible(g,amb,m,dynamic))return m
  return Infinity
}
function testLocks(k){
  const g=family(k),base=6*k-2,full=bit(k)-1
  const brute=k===2?rawPairs(g):null
  const programs=[],startNodes=nodes
  let delta=0
  for(let h=0;h<bit(2*k);h++){
    const amb=g.coarsePairs.filter(e=>encode(g,[e])&h)
    const c=countProgram(g,amb,true),s=countProgram(g,amb,false)
    const a=h&full,b=h>>k
    assert.equal(c,base+Number((a|b)===full)+Number(b===full))
    assert.equal(s,base+Number(a===full)+Number(b===full))
    if(brute)assert.equal(c,brute[h])
    programs.push(c)
    delta+=Number(c>s)
  }
  const conflicts=[]
  for(let m=base;m<=base+2;m++){
    const bad=ids(programs.length).filter(h=>programs[h]>m&&
      ids(2*k).every(i=>!(h&bit(i))||programs[h^bit(i)]<=m))
    conflicts.push(bad.length)
  }
  assert.deepEqual(conflicts,[bit(k),1,0])
  report({test:'all initial locks',k,states:g.n,locks:programs.length,conflicts,
          staticGapCount:delta,programSearchNodes:nodes-startNodes})
}
for(const k of [2,3,4])testLocks(k)

// All test menus, all four representations, original and history-augmented.
function menu(k,history){
  const g=family(k,history),base=6*k-2+(history?3:0),memo=new Map(),matrix={}
  if(history){
    const end=g.n-3
    assert.deepEqual(g.rows[end].val,g.rows[end+1].val)
    assert.equal(vecDist(g.rows[end].val,g.rows[end+2].val),160)
    assert(!feasible(g,[[end,end+1]],g.n+1,true))
  }
  for(const rep of ['coarse','fine','control','source']){
    const best=ids(3).map(()=>({cost:Infinity,tests:[]}))
    for(let mask=0;mask<32;mask++){
      const amb=unresolved(g,rep,mask),h=encode(g,amb)
      if(!memo.has(h))memo.set(h,countProgram(g,amb,true))
      const price=costs.reduce((a,c,i)=>a+((mask&bit(i))?c:0),0)
      const pick=names.filter((_,i)=>mask&bit(i)).join('+')||'none'
      for(const [r,b] of best.entries())if(memo.get(h)<=base+r){
        if(price<b.cost){b.cost=price;b.tests=[]}
        if(price===b.cost)b.tests.push(pick)
      }
    }
    matrix[rep]=best
  }
  const expected=history?[[9,6,4],[8,4,4],[4,4,4],[0,0,0]]:[[6,2,0],[4,0,0],[0,0,0],[0,0,0]]
  assert.deepEqual(Object.values(matrix).map(b=>b.map(e=>e.cost)),expected)
  report({test:'all menus',k,history,states:g.n,base,matrix})
}
menu(3,false);menu(2,true)
report({assertions:'PASS'})
