// Diagnostic figure only. No numerical decision uses the raster.
import {read,local,q,spec} from './Domain-18.mjs'
const plan=read(local('Proof-18.json')),d=read(local('Public-18.json')),N=read(local('Net-17.json'))
const A=read(local('Sealed-18.json')).examples
const bin=[1,8,28,56,70,56,28,8,1]
const f=(i,x)=>bin[i]*x**i*(1-x)**(8-i)
let t=['<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1080 575" width="1080" height="575">',
 '<title>局部位移造成的高度差与内修剪弧</title><rect width="1080" height="575" fill="#fff"/>',
 '<style>text{font-family:Microsoft YaHei,Noto Sans CJK SC,sans-serif;fill:#183b4b;font-size:16px} .head{font-size:22px;font-weight:600}.tick{font:14px Arial}.small{font-size:14px}</style>']
function rgb(delta){
 const v=Math.min(1,Math.abs(delta)/25),dark=delta<0?[29,94,166]:[199,59,25]
 return 'rgb('+dark.map((a,i)=>Math.round(a*v+[246,245,237][i]*(1-v))).join(',')+')'
}
for(const [order,key] of ['single','double'].entries()){
 const sites=spec(d,key).sites,z=A[key][1].slice(2).map(Number)
 const w=sites.map(([i,j])=>q(N.net[i][j][5]).show())
 const center=plan[key].exchange.plan[0].uv.map(a=>-4*q(a).show())
 t.push('<g transform="translate('+(94+order*520)+',80)">')
 t.push('<text class="head" x="-25" y="-41">'+(order?'两点反向移动　对角线处抵消':'单点上移　部分响应被裁掉')+'</text>')
 t.push('<g shape-rendering="crispEdges">')
 for(let i=0;i<96;i++)for(let j=0;j<96;j++){
   const x=(i+.5)/96,y=1-(j+.5)/96
   const val=sites.reduce((v,[a,b],h)=>v+1000*z[h]*w[h]*f(16-a,x)*f(16-b,y),0)/(1+(x*x+y*y)/4)**2
   t.push('<rect x="'+4*i+'" y="'+4*j+'" width="4" height="4" fill="'+rgb(val)+'"/>')
 }
 t.push('</g><path d="M0 0 A384 384 0 0 1 384 384H0Z" fill="#fcfdff" opacity=".86"/>',
 '<path d="M0 0 A384 384 0 0 1 384 384" fill="none" stroke="#203e51" stroke-width="2"/>',
 '<rect width="384" height="384" fill="none" stroke="#84939b"/>',
 '<text x="34" y="206">内环裁掉区</text><text x="34" y="231" class="small">浅色为母面的原始响应</text>')
 for(const k of [0,1,2,3,4,5]){
   const v=(k/20).toFixed(2)
   t.push('<text class="tick" text-anchor="middle" x="'+(384*k/5)+'" y="405">'+v+'</text><text class="tick" text-anchor="end" x="-8" y="'+(389-384*k/5)+'">'+v+'</text>')
 }
 t.push('<text x="405" y="405">−u</text><text x="-32" y="-14">−v</text>')
 if(order){
   t.push('<path d="M0 384L384 0" stroke="#495959" stroke-dasharray="5 6" fill="none"/>',
   '<rect x="301" y="71" width="12" height="12" fill="#fff" stroke="#263641" stroke-width="2"/>',
   '<path d="M307 77L421 30 M322.56 175.1L421 198" stroke="#304957" fill="none"/>',
   '<circle cx="322.56" cy="175.1" r="4" fill="#fff" stroke="#263641" stroke-width="2"/>',
   '<text x="391" y="24">旧 4</text><text x="391" y="218">旧 5</text>')
 }
 const cx=384*center[0],cy=384*(1-center[1])
 t.push('<path d="M'+cx+' '+cy+'l-74 33" stroke="#07534b" stroke-width="2"/>',
 '<circle cx="'+cx+'" cy="'+cy+'" r="6" stroke="#fff" stroke-width="2" fill="#00665a"/>',
 '<text x="'+(cx-126)+'" y="'+(cy+40)+'">新 H</text></g>')
}
for(let i=0;i<250;i++)t.push('<rect x="'+(317+2*i)+'" y="534" width="2" height="12" fill="'+rgb((i-125)/5)+'"/>')
t.push('<text x="101" y="546">高度差 B − A（微米）</text><text x="300" y="566">−25</text><text x="561" y="566">0</text><text x="804" y="566">25</text></svg>')
console.log(t.join(''))
