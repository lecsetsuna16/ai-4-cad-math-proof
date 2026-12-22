// Offline proof of a family of response-dependent second directions.
import {strict as assert} from 'node:assert'
import {q,one,zero,min,max,num,sq} from './Shell-17.mjs'
import {sqrtUp} from './SectionMath.mjs'
const a=num('0.150'),b=num('0.171'),W=num('0.020001'),target=num('0.020011')
const down=x=>max(0,sqrtUp(x,1000000000n).sub('1/1000000000'))
const y=(t,x)=>max(0,t.sq().sub(x.sq()))
function direction(l,h){
 const m=l.add(h).div(2).show()
 const A=(Math.acos(m/b.show())+Math.acos(Math.min(1,(m+W.show())/b.show())))/2
 const t=q(Math.round(Math.tan(A/2)*100000)).div(100000)
 return [one.sub(t.sq()).div(one.add(t.sq())),t.mul(2).div(one.add(t.sq()))]
}
export function certify(l,h,n){
 const [c,d]=n
 assert(sq(n).eq(1)&&zero.le(c)&&zero.le(d))
 const cap=l.le(a.mul(c))?a:c.mul(l).add(d.mul(sqrtUp(y(a,l),1000000000n)))
 const f=x=>c.mul(x).add(d.mul(down(y(b,x))))
 const end=min(h.add(W),b)
 return min(f(l),f(end)).sub(cap)
}
let memo
export function table(){
 if(memo)return memo
 const items=[]
 function split(l,h,depth){
   const n=direction(l,h),margin=certify(l,h,n)
   if(target.lt(margin)){items.push({l,h,n,margin});return}
   assert(depth<18,'cannot certify an angular cell')
   const mid=l.add(h).div(2)
   split(l,mid,depth+1);split(mid,h,depth+1)
 }
 split(zero,a,0)
 memo=items
 return memo
}
