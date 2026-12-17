// Run from any directory with Node.js 22+ and Z3 available on PATH or via Z3.
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { spawnSync } from 'node:child_process'
import { strict as assert } from 'node:assert'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const files=[
  ['CheckPairs','PairChecks'],
  ['CheckBoundary','Checks-05'],
  ['CheckTwoReadings','Checks-06'],
  ['CheckFibers','Checks-07'],
  ['CheckInitialTests','Checks-08'],
  ['CheckEdit','Checks-09']
]
const lines=s=>s.trim().split(/\r?\n/).map(s=>JSON.parse(s))
for (const [file,fixture] of files) {
  const r=spawnSync(process.execPath,['checks/'+file+'.mjs'],{encoding:'utf8',maxBuffer:8*1024*1024})
  if(r.error)throw r.error
  assert.equal(r.status,0,file+'\n'+r.stderr)
  const expected=lines(readFileSync('evidence/'+fixture+'.jsonl','utf8'))
  const actual=lines(r.stdout)
  if(file==='CheckEdit'){
    console.log('Z3 runtime:',actual[0].version)
    assert.match(actual[0].version,/^Z3 version /)
    // Platform/version strings vary. All numeric results must agree.
    assert.deepEqual(Object.keys(actual[0]),['version'])
    actual.shift();expected.shift()
  }
  assert.deepEqual(actual,expected,file+' disagrees with saved results')
  console.log('PASS',file,actual.length,'records')
}
