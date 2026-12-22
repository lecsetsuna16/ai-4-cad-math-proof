// Optional headless arithmetic and state test of the locally authored diagram.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict')
const doc=fs.readFileSync(__dirname+'/Shell30.html','utf8')
const ui=Object.fromEntries([...doc.matchAll(/id="([^"]+)"/g)].map(m=>[m[1],{style:{},setAttribute(k,v){this[k]=v}}]))
Object.assign(ui.shape,{value:'5'});ui.hole.value='1';ui.joint.value='0';ui.w.value=950
vm.runInNewContext(doc.split('<script>')[1].split('</script>')[0],{document:{getElementById:id=>ui[id]}})
let count=0
for(let h of [0,1])for(let shape of [2,3,5])for(let z of [0,1])for(let w=800;w<=1600;w++){
 ui.hole.value=String(h);ui.joint.value=String(z);ui.shape.value=String(shape);ui.w.value=w;ui.w.oninput()
 assert.equal(ui.result.innerHTML.includes('通过'),!z && w*(h?57:1)<=(h?49000:1000))
 assert.equal(ui.diam.d.length>0,shape!==2)
 count++
}
ui.threshold.onclick();assert.ok(ui.result.innerHTML.includes('通过'))
console.log('PASS '+count+' analytic labels + threshold click; not a browser layout test')
