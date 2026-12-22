import {writeFileSync} from 'node:fs'
import {read,local,assert} from './Domain-19.mjs'
const run=read(local('Runs-19.json'))
const stages=['old','dev','transfer','held'],scenes=Object.keys(run.plans)
const budgets=[0,1,2,4,8,16,32],sum=(a,f=x=>x)=>a.reduce((s,x)=>s+f(x),0)
const avg=a=>a.length?+((sum(a)/a.length).toFixed(3)):null
const qt=(a,p)=>a.length?[...a].sort((x,y)=>x-y)[Math.ceil(a.length*p)-1]:null
const f=x=>x.toFixed(2)
function metrics(data,k,b,mode){
 let reads=0,bytes=0,fallback=0,miss=0,reject=0,cert=0,hit=[],ng=[],ok=[],both=0,numeric=0,disabled=0,work=0,confirmed=0,bad=0
 for(const r of data){
  const h=r[k],idx=Math.min(h.length-1,b)
  let v=h[idx][0],m=(mode==='early'||v==='fail')?idx:b
  if(mode==='lip'&&v==='pass')v='off'
  const decided=['pass','fail'].includes(v)
  if(v==='pass')cert++
  if(v==='fail')bad++
  if(v==='both')both++
  if(v==='numeric')numeric++
  if(v==='off')disabled++
  if(!decided){fallback++;bytes+=r.netBytes}
  if(r.label==='pass'){ok.push(m);if(v==='fail')reject++}
  if(r.label==='fail'){
    ng.push(m)
    if(v==='pass')miss++
    if(r.hit&&r.hit<=m)hit.push(r.hit)
    if(v==='fail')confirmed++
  }
  bytes+=sum(r.wire.slice(0,m));reads+=m
  work+=sum(h.slice(0,idx+1),x=>x[5])
 }
 assert(miss===0&&reject===0&&cert+bad+fallback===data.length&&both+numeric+disabled===fallback)
 return {N:data.length,good:ok.length,defective:ng.length,passCert:cert,failCert:confirmed,
    misses:miss,rejects:reject,both,numeric,disabled,fallback,goodReads:sum(ok),goodAvg:avg(ok),
    goodP50:qt(ok,.5),goodP90:qt(ok,.9),goodMax:qt(ok,1),badAvg:avg(ng),badMax:qt(ng,1),
    direct:hit.length,firstAvg:avg(hit),firstMax:qt(hit,1),
    reads,Hprice:2*reads,fullPrice:64*fallback,totalPrice:2*reads+64*fallback,
    wireBytes:bytes,sharedProofMs:Math.round(work/1000)}
}
const table=[]
for(const group of [...stages,...scenes])for(const rule of ['raw','guard']){
 const all=run.rows.filter(r=>(r.stage===group||r.n===group)&&r[rule])
 if(!all.length)continue
 for(const b of budgets)for(const method of ['early','end','lip']){
  const x=metrics(all,rule,b,method)
  table.push({group,rule,b,method,...x})
 }
}
const off=r=>r.method!=='early'
const fields=Object.keys(table[0])
writeFileSync(local('Results-19.csv'),fields.join(',')+'\n'+table.map(r=>fields.map(k=>r[k]??'').join(',')).join('\n')+'\n')
const md=['# 第十九轮分组对账','', '次数按实际读数计。问一次 H 收 2，回退收 64。主表按路径计，旧题一件一路，新题一件两路。表中“直接”只计停机前第一次实测下限严格大于工单线的超差路径。“末验”启用同一证书但把合格答复推迟到预算上限，判废仍可早停。“锥界”仅用 Lipschitz 界放行。完整指标见 [CSV](Results-19.csv)。','']
for(const group of stages)for(const rule of ['raw','guard']){
 const a=table.filter(x=>x.group===group&&x.rule===rule)
 if(!a.length)continue
 const i=a[0]
 md.push('## '+group+' · '+(rule==='raw'?'真实门槛':'有承诺')+' · 合格 '+i.good+' / 超差 '+i.defective,'',
 '|预算|已过|已废|异判|数值未决|合格均值 / P90 / 最大|直接|早停 / 末验测量|早停 / 末验 / 锥界总价|',
 '|--:|--:|--:|--:|--:|--:|--:|--:|--:|')
 for(const b of budgets){
  const [e,d,l]=a.filter(x=>x.b===b)
  md.push('|'+[b,e.passCert,e.failCert,e.both,e.numeric,[e.goodAvg,e.goodP90,e.goodMax].join(' / '),e.direct,[e.reads,d.reads].join(' / '),[e.totalPrice,d.totalPrice,l.totalPrice].join(' / ')].join('|')+'|')
 }
 md.push('')
}
md.push('## 每种几何在 32 问内的实际结果','',
 '|题面|口径|合格 / 超差|已过 / 已废|异判 / 数值未决|合格均值 / P90 / 最大|早停 / 末验次数|',
 '|---|---|---:|---:|---:|---:|---:|')
for(const x of table.filter(x=>x.b===32&&!off(x)&&scenes.includes(x.group))){
 const m=table.find(y=>y.group===x.group&&y.rule===x.rule&&y.b===32&&y.method==='end')
 md.push('|'+[x.group,x.rule,[x.good,x.defective].join(' / '),[x.passCert,x.failCert].join(' / '),[x.both,x.numeric].join(' / '),[x.goodAvg,x.goodP90,x.goodMax].map(v=>v??'—').join(' / '),[x.reads,m.reads].join(' / ')].join('|')+'|')
}
writeFileSync(local('Groups-19.md'),md.join('\n')+'\n')
const t=Object.values(run.times)
console.log('cases, paths, excluded, cache misses, pre/ms, step/ms, full/ms',scenes.length,run.rows.length,run.excluded.length,sum(t,x=>x.checks),f(sum(t,x=>x.pre)),f(sum(t,x=>x.calc)),f(run.ms))
for(const s of stages)for(const r of ['raw','guard']){
 const R=table.filter(x=>x.group===s&&x.rule===r&&x.b===32)
 console.log(s,r,R.map(x=>[x.reads,x.fallback,x.totalPrice,x.wireBytes]),R[0].direct,R[0].firstAvg)
}
