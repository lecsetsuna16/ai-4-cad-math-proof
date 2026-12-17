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
  ['CheckEdit','Checks-09'],
  ['CheckShell','Checks-10'],
  ['VerifyProbes','Checks-11'],
  ['VerifySections','Checks-12'],
  ['DecodeSections','Decoder-12']
]
const lines=s=>s.trim().split(/\r?\n/).map(s=>JSON.parse(s))
for (const [file,fixture] of files) {
  const r=spawnSync(process.execPath,['checks/'+file+'.mjs'],{encoding:'utf8',maxBuffer:8*1024*1024})
  if(r.error)throw r.error
  assert.equal(r.status,0,file+'\n'+r.stderr)
  const expected=lines(readFileSync('evidence/'+fixture+'.jsonl','utf8'))
  const actual=lines(r.stdout)
  if(file==='VerifyProbes'){
    assert.match(actual[0].solver,/^Z3 version /)
    assert.match(actual[0].node,/^v[0-9]/)
    console.log('Probe verifier:',actual[0].solver,actual[0].node)
    for(const data of [actual,expected]){
      delete data[0].node
      delete data[0].solver
    }
  }
  // Last-bit variation in trigonometry can depend on the JS engine.
  if(file==='CheckShell'){
    assert(actual[0].peakError>=0 && actual[0].peakError<6e-15)
    console.log('3D oracle peak error (mm):',actual[0].peakError)
    delete actual[0].peakError
    delete expected[0].peakError
  }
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
// Rebuild the deterministic spline plan independently of the saved file.
const plan=spawnSync(process.execPath,['checks/ChooseSections.mjs'],{encoding:'utf8'})
if(plan.error)throw plan.error
assert.equal(plan.status,0,plan.stderr)
assert.deepEqual(JSON.parse(plan.stdout),JSON.parse(readFileSync('checks/SectionProof-12.json','utf8')))
console.log('PASS ChooseSections, full R12 plan')
