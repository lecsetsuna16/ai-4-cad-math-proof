// Run with lake env node tools/check-lean.mjs after fetching Mathlib.
import { readFileSync, readdirSync, mkdirSync, mkdtempSync, writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { resolve, delimiter } from 'node:path'
import { createHash } from 'node:crypto'
import { promisify } from 'node:util'
import { execFile } from 'node:child_process'
import assert from 'node:assert/strict'
const run = promisify(execFile)
process.chdir(fileURLToPath(new URL('../', import.meta.url)))
const sha = bytes => createHash('sha256').update(bytes).digest('hex')
const modules = readdirSync('proofs').filter(f=>f.endsWith('.lean')).sort().map(f=>f.slice(0,-5))
const raw = name => readFileSync('proofs/'+name+'.lean')
const src = Object.fromEntries(modules.map(m=>[m,raw(m).toString()]))
// Std ships with Lean. Only project imports belong in the local dependency graph.
const imports = m => [...src[m].matchAll(/^import (\S+)/gm)].map(x=>x[1]).filter(i=>i!=='Std'&&!i.startsWith('Mathlib.'))
const jobs = Number(process.env.LEAN_AUDIT_JOBS || 3)
assert(Number.isSafeInteger(jobs) && jobs>0,'LEAN_AUDIT_JOBS must be a positive integer')
const version = (await run('lean',['--version'])).stdout.trim()
assert.match(version,/version 4\.24\.0[,\s]/)
console.log(version)
mkdirSync('.lake',{recursive:true})
const out=mkdtempSync(resolve('.lake','audit-'))
// Compile dependencies into an empty private folder. Exclude all other
// project outputs. Only the pinned dependencies should supply other modules.
const paths = (process.env.LEAN_PATH||'').split(delimiter).filter(p=>p&&!['proofs','.lake/build/lib/lean'].map(q=>resolve(q)).includes(resolve(p)))
const env = {...process.env, LEAN_PATH:[out,...paths.map(p=>resolve(p))].join(delimiter)}
const reports = new Map()
const declarations = new Set()
async function verify(m){
  const names = [...src[m].matchAll(/^#print axioms (\S+)/gm)].map(x=>x[1])
  const theoremCount = [...src[m].matchAll(/^theorem /gm)].length
  assert.equal(names.length,theoremCount,m)
  assert(!/^\s*(?:axiom|sorry|admit|native_decide)\b/m.test(src[m]),m)
  const file = m+'.lean'
  const {stdout,stderr} = await run('lean',['-j','2','-DwarningAsError=true','-o',resolve(out,m+'.olean'),file],
    {cwd:'proofs',env,encoding:'utf8',maxBuffer:8*1024*1024})
  const log = stdout+'\n'+stderr
  const seen=new Map()
  for(const match of log.matchAll(/'([^'\n]+)' (?:depends on axioms: \[([^\]]*)\]|does not depend on any axioms)/g)){
    const name=match[1], deps=(match[2]||'').split(',').map(s=>s.trim()).filter(Boolean)
    assert(!declarations.has(name),'Repeated axiom report: '+name)
    declarations.add(name)
    for (const ax of deps) assert(['propext','Classical.choice','Quot.sound'].includes(ax),name+' depends on '+ax)
    seen.set(name,deps.sort())
  }
  assert.deepEqual([...seen.keys()].sort(),names.sort(),m+' axiom coverage')
  assert.equal(sha(raw(m)),sha(src[m]),m+' changed')
  reports.set(m,{module:m,sha256:sha(src[m]),imports:imports(m),axioms:Object.fromEntries(names.map(n=>[n,seen.get(n)]))})
  console.log('PASS',m,theoremCount)
}
try {
  while(reports.size<modules.length){
    const next=modules.filter(m=>!reports.has(m)&&imports(m).every(i=>reports.has(i)))
    assert(next.length,'Unresolved import or cycle')
    await Promise.all(next.slice(0,jobs).map(verify))
  }
  const result=modules.map(m=>JSON.stringify(reports.get(m))).join('\n')+'\n'
  writeFileSync(resolve(out,'axioms.jsonl'),result)
  if(process.argv.includes('--record')) writeFileSync('evidence/axioms.jsonl',result)
  else assert.equal(sha(result),sha(readFileSync('evidence/axioms.jsonl','utf8').replaceAll('\r\n','\n')),'axiom ledger differs')
  console.log('PASS',reports.size,'modules,',declarations.size,'audited declarations')
} catch(err) {
  console.error(err.stdout||'',err.stderr||'',err)
  process.exitCode=1
}
