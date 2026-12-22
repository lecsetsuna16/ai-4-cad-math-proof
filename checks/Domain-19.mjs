// Conditioning and geometry for the R19 restricted family.
// All safety decisions use integers or rational numbers.
import {q,num,zero,one,N,assert,seq,norm,min,max,value,height,id,row,setup,spec,read,local,error,ten,pass,fail,limit,valid} from './Domain-18.mjs'
import {cut,polytopes,points,integers} from './Poly-18.mjs'
export {q,num,zero,one,N,assert,seq,norm,min,max,value,height,id,row,setup,spec,read,local,error,ten,pass,fail,limit,cut,points,integers}
export const baseDoc=read(local('Public-18.json'))
export const K=q('16/25'),unit=q('1/1000000')
export const critical=L=>L.sub(1).div(K).sq()
export const dot=(a,b)=>a.reduce((v,t,i)=>v.add(t.mul(b[i])),zero)
export const square=(u,v)=>u.sq().add(v.sq())
export function input(d,id){
 assert(d.family==='R19-Z'&&d.unit==='mm')
 const i=d.cases[id]
 assert(i)
 const o=i.base?spec(baseDoc,i.base):{...i,history:i.history??[]}
 assert(!o.branches,'one negative support block only')
 const p=setup(o)
 p.k=num(i.trim??0)
 p.anchor=i.anchor?.map(num)
 p.name=id
 assert(zero.le(p.k)&&p.k.lt(1)&&p.range.le('3/10')&&p.modes.length<=4)
 assert(p.history.every(t=>legal(p,t.uv)))
 if(p.anchor)assert(p.anchor.length===p.n)
 return p
}
// In coordinates x=-4u, y=-4v, one quadrant of the circular hole
// is stretched horizontally by x -> x/(1-k+k*x).
export function mask(k,x,y){
 return one.sub(k).sq().mul(x.sq()).add(y.sq().sub(1).mul(one.sub(k.mul(x)).sq()))
}
export function legal(p,uv){
 if(!valid(uv))return false
 const [x,y]=uv.map(v=>v.mul(-4))
 return ![x,y].every(t=>zero.le(t)&&t.le(1))||zero.le(mask(p.k,x,y))
}
export function lipPoint(k,t){
 const a=t.sq(),b=one.sub(a)
 return [b.neg().div(one.add(one.sub(k.mul(2)).mul(a))).div(4),t.neg().div(one.add(a)).div(2)]
}
export function test(p,uv,instrument='H'){
 assert(legal(p,uv),'probe in removed area')
 return {...row(p.modes,uv),instrument,e:error(instrument)}
}
export function init(p){
 const B=polytopes(p),V=points(B)
 return {p,B,V,log:p.history,step:0}
}
export function condition(C,f,y){
 const upper=y.add(f.e).sub(ten).sub(f.c),neg=f.a.map(t=>t.neg())
 const lower=f.c.add(ten).sub(y).add(f.e)
 const B=C.B.map(R=>cut(cut(R,f.a,upper),neg,lower)).filter(r=>r.V.length)
 return {...C,B,V:points(B),step:C.step+1,log:[...C.log,{...f,y}]}
}
export function inside(C,z){
 const p=C.p
 return z.length===p.n&&norm(z).le('36/625')&&p.bounds.every(([l,u],i)=>l.le(z[i])&&z[i].le(u))&&
  z.slice(2).filter(x=>!x.eq(0)).length<=p.sparse&&(!p.sourceSame||z[2].eq(z[3]))&&
  C.log.every(f=>height(f,z).sub(f.y).abs().le(f.e))
}
export function brackets(s,digits=9){
 // Outward sqrt bounds with a floating starting guess only.
 const m=10n**BigInt(digits)
 const b=s.n*m*m/s.d
 let h=b===0n?0n:1n<<BigInt(Math.ceil(b.toString(2).length/2))
 while(h>0n){const n=(h+b/h)/2n;if(n>=h)break;h=n}
 while(h*h*s.d<s.n*m*m)h++
 while(h>0n&&(h-1n)**2n*s.d>=s.n*m*m)h--
 return [q(h*h*s.d===s.n*m*m?h:h-1n).div(m),q(h).div(m)]
}
export const baseline=z=>one.add(K.mul(brackets(norm(z))[1]))
export function boxHeight(f,V){
 return V.map(z=>value(f,z)).reduce(max)
}
export function strictRootBound(z,level,strict){
 const c=critical(level)
 return strict?norm(z).lt(c):norm(z).le(c)
}
export function putReport(x,way=0){
 assert(zero.lt(x))
 const u=x.n*1000000n,d=x.d
 return q(way<0?u/d:way>0?(u+d-1n)/d:(2n*u+d)/(2n*d)).div(1000000)
}
