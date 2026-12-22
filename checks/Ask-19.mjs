// Prefix-only public interface. Response arguments are absolute H reports in mm.
import {read,local,input,init,condition,num,assert,limit,fail,ten,inside} from './Domain-19.mjs'
import {design} from './Plan-19.mjs'
import {check,lipschitz} from './Judge-19.mjs'
import {cover} from './Bound-19.mjs'
const argv=process.argv.slice(2)
function option(name){return argv.find(x=>x.startsWith('--'+name+'='))?.split('=').slice(1).join('=')}
const [name,...replies]=argv.filter(x=>!x.startsWith('--'))
const d=read(option('public')??local('Public-19.json')),p=input(d,name??'overlap')
const guard=argv.includes('--guard'),budget=Number(option('budget')??32)
assert(Number.isInteger(budget)&&budget>=0&&budget<=32&&replies.length<=budget)
let C=init(p),order=null,trace=[],r
for(let j=0;j<=replies.length;j++){
 r=check(C,guard)
 trace.push({at:j,status:r.status,n:r.n,upper:r.upper,strict:r.strict,proofCells:r.cells})
 if(j===replies.length)break
 assert(r.status==='both'||r.status==='numeric','already terminal')
 if(!order)order=design(p)
 const f=order[j],y=num(replies[j])
 assert(y.mul(1000000).d===1n)
 C=condition(C,f,y)
}
const out={name,guard,budget,trace,used:C.step,paid:2*C.step,status:r.status,
 domain:'closed retained UV, mm in world Z',detail:r}
if(r.good)assert(inside(C,r.good))
if(r.bad)assert(inside(C,r.bad.z))
if(r.status==='both'&&C.step<budget){
 const f=(order??design(p))[C.step]
 out.next={instrument:'H',uv:f.uv,XYmm:[f.uv[0].mul(40),f.uv[1].mul(30)],eta:f.e,price:2}
}else if(r.status==='numeric')out.action='tighten bounds or use full source'
else if(r.status==='both')out.action='budget exhausted, request full source'
else if(r.status==='conflict'||r.status==='outside-promise')out.action='check premises, do not release'
else if(r.status==='pass'&&argv.includes('--proof')){
 const t=cover(p,C.V,guard?fail:limit,{strict:guard,record:true})
 out.additionalTensor=t
}
console.log(JSON.stringify(out,null,2))
