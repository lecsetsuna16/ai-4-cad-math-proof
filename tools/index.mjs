// Derive a location index from the checked declarations, without parsing Lean terms.
import { readFileSync,writeFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import assert from 'node:assert/strict'
import { createHash } from 'node:crypto'
process.chdir(fileURLToPath(new URL('../',import.meta.url)))
const rounds = [[],[],['Recovery'],['EditMemory'],['ReviewB','Constrained'],
  ['OneEdit','GeometryBoundary'],['TwoReadings'],['Fibers','TwoPieces','Reserve'],
  ['InitialTests','SamplePatch','TwoLayers','MenuOrder'],
  ['EditVerdict','WindowTable','StopPatch','CriticalTable'],
  ["CutShell","VisibleCode","StaticShell","ExportField"],
  ["ProbeDesign","ShellPlan","DecisiveProbes","ProbeSimulation","Sweep","MinimaxPair"],
  ["GraphProbe","TiltProbe","SectionBound","HiddenPocket","HeightBox","AdaptiveRows"],
  ["BlendKnot","SeamCell","CellCost","OffsetBound"],
  ["FiveTerrain","FiveGlobal","TerrainRange"],
  ["Bent15", "Bore15", "Budget15", "Decision15"],
  ["Axis16", "Frontier16", "History16", "Lattice16"],
  ["Active17", "Trim17"],
  ["Pack18", "Rim18"],
  ["Safe19"],
  ["Solid20"],
  ["Ray21"],
  ["Cut22","Bridge22"],
  ["Width23"],
  ["Brackets24"],
  ["Addresses25"],
  ["Signs26"],
  ["Coupled27"],
  ["Bands28"],
  ["Equiv29"],
  ["Glued30"],
  ["Bridge31", "Even31", "Path31", "Prices31", "Robust31"],
  ["Joint32", "Opposed32", "Threshold32"],
  ["Cracks33", "Group33", "Image33", "Select33"],
  ["Blocks34", "Cost34", "Gap34", "Prior34"],
  ["Cut35", "Ring35"],
  ["Common36", "Critical36"],
  ["Bridge37", "Budget37", "First37", "Seven37"],
  ["Common38", "Ledger38", "Width38"],
  ["Loop39"],
  ["Cover40"],
  ["Shell41"],
  ["Surface42"],
  ["Projection43"],
  ["Summary44"],
  ["Coupled45"],
  ["Safe46"],
  ["Exchange47"],
  ["Basis48"],
  ["Atlas49"],
  ["Trim50"],
  ["Jets51"],
  ["Clearance52"],
  ["Atlas53"],
  ["Repair54"],
  ["Round55"],
  ["Round56"],
  ["Round57"],
  ["Round58"],
  ["Round59"],
  ["Round60"],
  ["Round61"],
  ["Round62"],
  ["Round63"],
  ["Round64"],
  ["Round65"]]
const records = new Map(readFileSync('evidence/axioms.jsonl','utf8').trim().split(/\r?\n/).map(l=>{const x=JSON.parse(l);return [x.module,x]}))
const count=[...records.values()].reduce((n,r)=>n+Object.keys(r.axioms).length,0)
const doc=['# Lean declarations by round','',count+' names across '+records.size+' modules. Links point to the theorem statements. The last column gives the direct local imports at module level. See the [axiom ledger](evidence/axioms.jsonl) for the full per-name dependencies on axioms. R1 has no dedicated Lean module.','','| Round | Module | Named theorems | Local imports |','|---|---|---:|---|']
const details=[],seen=new Set()
for (const [r,mods] of rounds.entries()) for (const m of mods){
  const rec=records.get(m),file='proofs/'+m+'.lean',src=readFileSync(file,'utf8')
  assert.equal(rec.sha256,createHash('sha256').update(src).digest('hex'),file)
  const imports=rec.imports.map(i=>'['+i+'](proofs/'+i+'.lean)').join(', ')||'—'
  const names=Object.keys(rec.axioms)
  doc.push('| ['+r+'](papers/Research-'+String(r).padStart(2,'0')+'.md) | ['+m+'](#'+m.toLowerCase()+') | '+names.length+' | '+imports+' |')
  details.push('','## '+m,'','[Source]('+file+') · [R'+r+' manuscript](papers/Research-'+String(r).padStart(2,'0')+'.md)','')
  for(const [i,line] of src.split('\n').entries()){
    const decl=line.match(/^theorem\s+(\S+)/)
    if(!decl)continue
    const hits=names.filter(s=>s.split('.').at(-1)===decl[1])
    assert.equal(hits.length,1,m+' '+line)
    const name=hits[0]
    assert(!seen.has(name),name);seen.add(name)
    details.push('- [`'+name+'`]('+file+'#L'+(i+1)+')')
  }
}
assert.equal(seen.size,count)
const md=[...doc,...details].join('\n')+'\n'
if(process.argv.includes('--record'))writeFileSync('DECLARATIONS.md',md)
else assert.equal(readFileSync('DECLARATIONS.md','utf8'),md)
console.log('PASS',count,'indexed statements')
