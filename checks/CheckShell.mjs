// Round 10. Node, no packages and no network. Geometry in mm.
// This oracle minimizes over an annulus and its planar truncation.
// It does not use the derived clipped L1 response law.
import assert from 'node:assert/strict'
const report=t=>console.log(JSON.stringify(t))
const range=n=>Array.from({length:n},(_,i)=>i)
const clamp=(x,a,b)=>Math.max(a,Math.min(b,x))
const close=(a,b)=>assert(Math.abs(a-b)<1e-9,JSON.stringify({a,b}))
const R=40,r=36,k=30,H=80
const Y=t=>Math.sqrt(t*t-k*k)
function materialDistance(q,c,h){
  const [x,y,z]=q, rho=Math.hypot(x,y)
  const annulus=Math.max(r-rho,0,rho-R)
  const toArc=t=>x*t<=k*rho?Math.abs(rho-t):Math.hypot(x-k,Math.abs(y)-Y(t))
  const segment=Math.hypot(x-k,Math.abs(y)-clamp(Math.abs(y),Y(r),Y(R)))
  const truncated=x<=k&&annulus===0?0:Math.min(toArc(R),toArc(r),segment)
  const axial=(l,u)=>Math.abs(z-clamp(z,l,u))
  return Math.min(Math.hypot(annulus,axial(0,c-h)),Math.hypot(annulus,axial(c+h,H)),
                  Math.hypot(truncated,axial(0,H)))
}
const value=([a,b],u,h,q)=>materialDistance(q,a+b*u,h)
let seed=932548
function rnd(){
  seed=(Math.imul(seed,1664525)+1013904223)>>>0
  return seed/2**32
}
const design=()=>[38.8+2.4*rnd(),1.6*rnd()-.8]
let checked=0,peakError=0,pairs=0
for(const h of [0,.01,.05,.0999,.1,.1001,.5,1,6,10])for(let i=0;i<180;i++){
  const X=i===0?[38.8,-.8]:design(),Z=i===0?[41.2,.8]:design()
  const target=Math.min(h,Math.abs(X[0]-Z[0])+Math.abs(X[1]-Z[1]))
  let max=0
  for(const u of [-1,1,0,2*rnd()-1]){
    const ca=X[0]+u*X[1],cb=Z[0]+u*Z[1]
    const positions=[[40,0,ca],[40,0,cb],[36,0,ca+h],[40,0,37],[0,0,0],
      [30,Y(R),ca],[30,Y(r),cb],[40,0,ca-h],[40,0,cb+h],[42,0,cb],[-39,0,ca]]
    for(let v=0;v<14;v++)positions.push([110*rnd()-55,110*rnd()-55,110*rnd()-15])
    for(const p of positions){
      const first=value(X,u,h,p),second=value(Z,u,h,p)
      max=Math.max(max,Math.abs(first-second));checked++
      if(h===0)close(first,second)
    }
    if(h===6)close(value(X,u,h,[40,0,37]),43-ca)
  }
  close(max,target);pairs++;peakError=Math.max(peakError,Math.abs(max-target))
}
report({test:'independent 3D point-to-solid oracle',pairs,checked,peakError})
// Rigid change of angular coordinate (seam) v -> v + alpha.  The cut is
// x > 30 in world coordinates, not an interval of uncorrected UV.
let reparam=0
for(let i=0;i<720;i++){
  const theta=i/720*2*Math.PI, z=40+10*Math.cos(theta*5),alpha=1.173
  const x=40*Math.cos(theta),y=40*Math.sin(theta)
  const a=theta-alpha
  const x1=40*(Math.cos(a)*Math.cos(alpha)-Math.sin(a)*Math.sin(alpha))
  const y1=40*(Math.sin(a)*Math.cos(alpha)+Math.cos(a)*Math.sin(alpha))
  close(x,x1);close(y,y1)
  assert.equal(x>30&&Math.abs(z-40)<6,x1>30&&Math.abs(z-40)<6)
  reparam++
}
report({test:'changed angular origin',reparam})
// Solve a finite set cover exactly by branching on an uncovered record.
// Direct solver searches unrestricted pairs of real numbers for the two
// endpoint responses. Round only after checking the physical lattice.
function coverCost(n,masks){
  const all=(1n<<BigInt(n))-1n
  const uniq=[...new Set(masks)].filter(v=>v!==0n)
  const maximal=uniq.filter(v=>!uniq.some(w=>v!==w&&(v|w)===w))
  const memo=new Map([[0n,0]])
  function go(rest){
    if(memo.has(rest))return memo.get(rest)
    const pivot=rest&-rest
    let best=Infinity
    for(const m of maximal)if(m&pivot)best=Math.min(best,1+go(rest&~m))
    memo.set(rest,best)
    return best
  }
  return go(all)
}
const bit=i=>1n<<BigInt(i)
const cross=(m,n)=>range(m+1).flatMap(a=>range(n+1).map(b=>[a,b]))
const testGrid=(p,q,da,db,T)=>{
  const truth=cross(p,q)
  const grid=truth.map(([x,y])=>[-1,1].map(u=>{
    const z=10*value([39+.1*x,-.3+.1*y],u,6,[40,0,37])
    close(z,Math.round(z));return Math.round(z)
  }))
  // All nonempty observation fibers, including edge clipping. Half-grid
  // centres suffice because all error radii are integer half widths;
  // quarter-grid centres additionally check the open intervals.
  const map=new Map()
  for(const [c,d] of cross(4*p,4*q)){
    const s=truth.flatMap(([x,y],i)=>Math.abs(4*x-c)<=2*da&&Math.abs(4*y-d)<=2*db?[i]:[])
    if(s.length)map.set(s.join(','),s)
  }
  const fibers=[...map.values()]
  const masks=[]
  for(const [l] of grid)for(const [,r] of grid){
    let mask=0n
    for(const [i,F] of fibers.entries())if(F.every(j=>{
      const [a,b]=grid[j];return l<=a&&a<=l+T&&r<=b&&b<=r+T
    }))mask|=bit(i)
    masks.push(mask)
  }
  const brute=coverCost(fibers.length,masks)
  const starts=cross(p-da,q-db),U=T-da-db,group=[]
  if(U>=0)for(let s=1;s<2**starts.length;s++){
    let good=true
    for(let i=0;i<starts.length&&good;i++)if(s>>i&1)
      for(let j=0;j<i;j++)if(s>>j&1){
        const [x,y]=starts[i],[a,b]=starts[j]
        if(Math.abs(x-a)+Math.abs(y-b)>U){good=false;break}
      }
    if(good)group.push(BigInt(s))
  }
  const viaOrigins=coverCost(starts.length,group)
  assert.equal(brute,viaOrigins)
  return [brute,fibers.length]
}
let cases=0, impossible=0, recordSets=0,largest=0
for(let da=0;da<=3;da++)for(let db=0;db<=2;db++)for(let T=0;T<=5;T++){
  const [m,n]=testGrid(3,2,da,db,T)
  cases++;recordSets+=n
  if(m===Infinity)impossible++;else largest=Math.max(largest,m)
}
report({test:'finite joint record code vs translated-box formula',cases,recordSets,impossible,largest})

// Integer micrometres. Cover the transformed box by grid squares.
// Only squares whose interiors meet the interior of a nondegenerate
// parallelogram are needed. The closures cover the boundary as well.
const intervals=(a,b,c,d)=>Math.max(a,c)<Math.min(b,d)
function countSquares(A,B,t){
  let n=0
  for(let i=Math.floor(-B/t);i*t<A;i++)for(let j=0;j*t<A+B;j++){
    const x=i*t,y=j*t
    if(intervals(x,x+t,-B,A)&&intervals(y,y+t,0,A+B)&&
        intervals(x+y,x+y+2*t,0,2*A)&&intervals(y-x-t,y-x+t,0,2*B))n++
  }
  return n
}
function bounds(A,B,t){
  const area=2*A*B, upper=area+4*t*(A+B)+4*t*t
  const lower=Math.ceil(area/(t*t)),max=Math.floor(upper/(t*t))
  const tiled=countSquares(A,B,t)
  assert(lower<=tiled&&tiled<=max)
  const bitL=Math.ceil(Math.log2(lower)),bitU=Math.ceil(Math.log2(max))
  return {lower,max,tiled,bitL,bitU}
}
for(const [label,eta] of [['exact',0],['noise in each parameter',10]]){
  const b=bounds(2400-2*eta,1600-2*eta,100-4*eta)
  assert.equal(b.bitL,b.bitU);assert.equal(b.bitL,eta===0?10:12)
  report({test:label,eta,...b})
}
for(const eps of [50,800,810,850,900,1000,2000,3000]){
  const slack=2*eps-1600
  const labels=2*eps>=6000?1:slack>0?Math.ceil(2400/slack):slack===0?'infinite':'no decoder'
  report({test:'exact B-Rep without dependency',eps,labels})
}
const aux=17,widthA=2400,widthB=1600,T=100
const tags=Math.floor(widthB/T)+1
assert.equal(tags,aux)
const per=Math.ceil(widthA*tags/(tags*T-widthB))
assert.equal(per,408)
assert.equal(per*aux,6936)
report({test:'slope-only field',tags,per,labels:per*aux,bits:Math.ceil(Math.log2(per*aux))})
// At the critical floor for a 16-valued tag, any two collided slope pairs
// on distinct centres fail the common-label test. Enumerate all pairs.
let opposites=0
const pair=range(17).flatMap(i=>range(i).map(j=>[j*100,i*100]))
for(const a of pair)for(const b of pair){
  const worst=Math.max(...a.flatMap(x=>b.map(y=>Math.abs(x-y))))
  assert(1+worst>T);opposites++
}
report({test:'two different centres 1 micrometre apart',opposites})
// Fixed axial probes on the front meridian. Their spacing is at most h/2.
// Check the lower Lipschitz factor on small slots and the answer-free gap
// left by a single reference point at z=37. Coordinates in mm.
for(const h of [6,1,.2,.11,.1,.05]){
  const n=Math.ceil(2*4/h)
  const axial=range(n+1).map(i=>38+i*4/n)
  let lo=1
  for(let i=0;i<300;i++){
    const a=38+4*rnd(), b=38+4*rnd()
    const contrast=z=>Math.abs(materialDistance([40,0,z],a,h)-materialDistance([40,0,z],b,h))
    const gap=Math.max(...axial.map(contrast)),truth=Math.min(h,Math.abs(a-b))
    assert(gap+1e-9>=truth/2&&gap<=truth+1e-9)
    lo=Math.min(lo,gap/truth)
    if(h<=1)close(contrast(37),0)
  }
  report({test:'grid of front probes',h,positionsPerCommand:axial.length,leastObservedRatio:+lo.toFixed(5)})
}
// Fixed half-height h=6. The shrinkage eta=eps-eps^2 (mm) leaves
// a tolerance for the window origins of exactly 2 eps^2 in mm.
for(const j of [3,4,5,6,7,8]){
  const eps=2**(-j),eta=eps-eps*eps,t=2*(eps-eta)
  const x=2.4-2*eta, y=1.6
  const minLabels=Math.ceil(2*x*y/(t*t)),maxLabels=Math.floor(2*x*y/(t*t)+4*(x+y)/t+4)
  report({test:'near threshold',eps,eta,lowerBits:Math.ceil(Math.log2(minLabels)),
    upperBits:Math.ceil(Math.log2(maxLabels))})
}
// Round 9 arithmetic only: retain the command. A/B have observation
// widths of 40/20 micrometres, the tag T supplies three exact bins.
for(const M of [4,5,6]){
  const fits=D=>120+(M-2)*D<60*(M-1)&&120+(M-2)*D<=80*(M-1)
  const best=2+(fits(40)?1:fits(20)?3:6)
  assert.equal(best,[5,5,3][M-4])
  report({test:'visible command previous menu',M,best})
}
report({status:'PASS'})
