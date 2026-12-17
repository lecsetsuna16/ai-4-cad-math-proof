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
  ['DecodeSections','Decoder-12'],
  ['Audit-13','Audit-13'],
  ['CheckTransfer-13','Transfer-13'],
  ['Verify-14','Checks-14']
]
const lines=s=>s.trim().split(/\r?\n/).map(s=>JSON.parse(s))
function run(file,...args) {
  const r=spawnSync(process.execPath,['checks/'+file+'.mjs',...args],{encoding:'utf8',maxBuffer:8*1024*1024})
  if(r.error)throw r.error
  assert.equal(r.status,0,file+'\n'+r.stderr)
  return r.stdout
}
for (const [file,fixture] of files) {
  const expected=lines(readFileSync('evidence/'+fixture+'.jsonl','utf8'))
  const actual=lines(run(file))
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
// Rebuild the deterministic plans and compare their entire JSON structure.
for (const [file,fixture] of [['ChooseSections','SectionProof-12'],['Solve-14','Proof-14'],['Scale-14','Scale-14']]) {
  assert.deepEqual(JSON.parse(run(file)), JSON.parse(readFileSync('checks/'+fixture+'.json','utf8')),file)
  console.log('PASS',file,fixture)
}
// Verify signed margins at the published rational endpoints, without a floating-point search.
const phase=JSON.parse(run('Phase-13','--check','checks/Phase-13.json'))
assert.equal(phase.verified,true)
assert.deepEqual(phase.threshold.map(x=>[x.u,x.status]),[
  ['5625541/50000000','sufficient'],['11251083/100000000','insufficient']
])
console.log('PASS Phase-13, rational endpoint certificate')
