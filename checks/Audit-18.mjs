// Verify all branch and batch certificates from their public evidence.
import assert from 'node:assert/strict'
import {read,local,q,num,one,zero,arc,row,id,spec,setup,valid,value,admits,fail,pass,norm,max,min,error} from './Domain-18.mjs'
import {invisible,passWitness,upper,rim} from './Field-18.mjs'
import {prepare,menu} from './Select-18.mjs'
import {points,impose} from './Poly-18.mjs'
import {checkWorld,H} from './Cox-18.mjs'
import {classify} from './Judge-18.mjs'
const d=read(local('Public-18.json')),plans=read(local('Proof-18.json'))
const log={}
function capAt(ctx,f){
 const active=f.a.map((x,i)=>[x,i]).filter(([x])=>!x.eq(0))
 return ctx.PV.map(z=>active.reduce((v,[x,i])=>v.add(x.mul(z[i])),f.c)).reduce(max)
}
for(const [id0,item] of Object.entries(plans)){
 const input=spec(d,id0)
 if(input.branches)continue
 const p=setup(input),e=item.exchange,r=classify(p)
 assert.equal(r.status,item.state.status)
 if(item.alternatives){
    const lower=item.alternatives
    const a=lower.a.map(q),z=lower.z.map(q)
    checkWorld(input,a);checkWorld(input,z)
    assert(passWitness(p,a)&&fail.add(10).le(H(input,lower.uv.map(q),z)))
    assert(invisible(p,a,z,q(lower.bound)).certified)
 }
 if(!e?.plan)continue
 const ctx=prepare(p),M=menu(p),delta=error('H').mul(2)
 const cuts=M.map(f=>min(pass,capAt(ctx,f)))
 const masks=M.map(()=>0n)
 // Independently check each exchange row is a realizable failure,
 // including all recorded observations AND every local support budget.
 const Z=e.witnesses.map(w=>w.z.map(q))
 for(const [j,w] of e.witnesses.entries()){
   const z=Z[j],uv=arc(q(w.t))
   checkWorld(input,z)
   assert(visibleAndHigh(input,uv,z))
   M.forEach((f,i)=>{
     if(cuts[i].add(delta).lt(value(f,z)))masks[i]|=1n<<BigInt(j)
   })
 }
 const full=(1n<<BigInt(Z.length))-1n
 let C=ctx.poly,hit=0n
 for(const t of e.plan){
    const f=M[t.index],c=cuts[t.index]
    assert(id(f.uv)===id(t.uv))
    assert(c.eq(t.cap)&&c.add(10).add(error('H')).eq(t.gate))
    C=C.map(x=>impose(x,f,c.add(delta)))
    hit|=masks[t.index]
 }
 assert.equal(hit,full)
 assert.equal(upper(p,points(C)).result,'bounded')
 if(e.plan.length>1)assert(!masks.some(x=>x===full))
 if(e.plan.length>2)for(const x of masks)for(const y of masks)assert((x|y)!==full)
 log[id0]=[Z.length,e.plan.length]
}
function visibleAndHigh(input,uv,z){
 return valid(uv)&&fail.add(10).le(H(input,uv,z))
}
console.log('PASS [failure witnesses, minimum number of H gates with these caps]',JSON.stringify(log))
