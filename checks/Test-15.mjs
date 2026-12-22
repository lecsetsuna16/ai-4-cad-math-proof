// Finite sanity checks. These use neither the interval DP nor the squared
// gate tests of Check-15. They are not substitutes for the continuum proof.
import {strict as a} from 'node:assert'
import {readFileSync} from 'node:fs'
import {next} from './Ask-15.mjs'
const data=JSON.parse(readFileSync(new URL('./Proof-15.json',import.meta.url),'utf8'))
function input(x){
 const [n,d=1]=String(x).split('/')
 return Number(n)/Number(d)
}
const {sqrt,hypot,abs,min,max}=Math
const R=10.04,r=9.96,eta=.01
const cases=[['east',1.25,1],['west',1.20,-1]]
let trials=0,three=0
for(const [shape,s,sign] of cases){
 const g=s*s-1
 const row=data.bores.find(o=>o.name===shape)
 for(const mode of ['price','count','rays',...row.solutions.map(x=>'D'+x.D)]){
   const tests=[]
   let y
   for(let j=0;j<=200;j++){
     y=next(shape,mode,'1'.repeat(j))
     if(y.decision!=='query')break
     const u=y.kind==='D'?input(y.point_mm[0]):input(y.direction[0])/s
     const T=input(y.threshold_mm)
     a.equal(next(shape,mode,'1'.repeat(j)+'0').decision,'reject')
     const nom=y.kind==='D'?sqrt(R*R-u*u/g):R*hypot(s*u,sqrt(1-u*u))
     a(nom-eta>=T-1e-12)
     tests.push([y.kind,u,T])
   }
   a.equal(y.decision,'accept')
   for(let j=0;j<=1200;j++){
     const x=sign*(.252+.596*j/1200)
     // Construct a genuine failing point on the wall for each test.
     const caught=tests.some(([k,u,T])=>{
       const v=k==='D'?x:u
       const b=min(R,r+40*abs(x-v))
       const dist=hypot(s*v*b-(k==='D'?u:0),sqrt(1-v*v)*b)
       return dist+eta<T
     })
     a(caught)
     trials++
   }
 }
 // At a fixed z an interior query has its nearest xy point on the wall.
 // Include the exact nominal foot, both shoulders, and the peak. Sample
 // other positions on the actual 3D wall, with both y signs and z offsets.
 for(const v of [-.93,-.25,.15,.63,.89])for(const lambda of [0,.35,.90]){
   const h=g*R*v/s, X=h+lambda*(s*R*v-h), Y=lambda*R*sqrt(1-v*v)
   a(hypot(X/s,Y)<r)
   const D=hypot(s*R*v-X,R*sqrt(1-v*v)-Y)
   for(const t0 of [.252,.36,.57,.72,.848]){
     const t=sign*t0
     const drop=max(0,hypot(s*R*v-h,R*sqrt(1-v*v))-hypot(s*r*t-h,r*sqrt(1-t*t)))
     for(const Z of [-2.7,0,.68]){
       let near=Infinity
       for(const w of [v,t,...Array.from({length:81},(_,i)=>t-.002+.004*i/80)]){
         for(let i=-20;i<=20;i++){
           const z=i/10,b=R-(1-z*z/4)*max(0,R-r-40*abs(t-w))
           for(const signY of [-1,1])
             near=min(near,hypot(X-s*b*w,Y-signY*b*sqrt(1-w*w),Z-z))
         }
       }
       a(hypot(D,max(0,abs(Z)-2))-near<=drop+1e-10)
       three++
     }
   }
 }
}
// Absolute decision on the nonpromised class fails even at exact equality.
a(1.25*(10-9.99)<2*eta)
a.throws(()=>next('east','price','01'))
console.log('PASS',trials,'plan / tip checks and',three,'3D finite wall comparisons')
