// Full spatial bookkeeping at depth 6 for the worked example, independent of
// the irregular verification trees. Every cell is a closed box, never a sample.
import {q,num,seq,zero,one,max,assert,read,local,input,init,condition,test,limit,baseline} from './Domain-19.mjs'
import {fields} from './Bound-19.mjs'
import {writeFileSync} from 'node:fs'
const p=input(read(local('Public-19.json')),'overlap')
const H=read(local('Proofs-19.json')).histories.overlap
const box=64
const N=seq(9)
const table=new Map()
function bisect(C){
 const out=[[],[],[],[]]
 for(const i of N){
   let r=C.slice(i*9,i*9+9)
   for(let k=8;k>=0;k--){
    out[0][9*i+8-k]=r[0]<<BigInt(k);out[1][9*i+k]=r[k]<<BigInt(k)
    for(let j=0;j<k;j++)r[j]+=r[j+1]
   }
 }
 const P=[[],[],[],[]]
 for(let h=0;h<2;h++)for(const j of N){
   const v=N.map(i=>out[h][9*i+j])
   for(let k=8;k>=0;k--){
    P[2*h][9*(8-k)+j]=v[0]<<BigInt(k);P[2*h+1][9*k+j]=v[k]<<BigInt(k)
    for(let i=0;i<k;i++)v[i]+=v[i+1]
   }
 }
 return P
}
// Fractional relaxation via the extreme rows of the probability simplex
// intersected with the mask halfspace. One row, or a pair balancing g=0.
function bound([R,D,G]){
 const neg=[],pos=[]
 let a=0n,b=1n,set=false
 function up(n,d){if(!set||a*d<n*b){set=true;a=n;b=d}}
 for(let i=0;i<R.length;i++){
  if(G[i]<0n)neg.push(i)
  else{up(R[i],D[i]);if(G[i]>0n)pos.push(i)}
 }
 for(const i of neg)for(const j of pos)up(R[i]*G[j]-R[j]*G[i],D[i]*G[j]-D[j]*G[i])
 return set?q(a).div(b):null
}
function slice(C){
 const cells=[],outer=C.V.map(baseline).reduce(max)
 let U=outer,possible=0
 function visit(F,x,y,k){
  if((x+1)**2+(y+1)**2<k*k)return
  if(k<box){
   const S=F.map(r=>r.map(bisect))
   for(let j=0;j<4;j++)visit(S.map(c=>c.map(f=>f[j])),2*x+j%2,2*y+(j>>1),2*k)
  } else {
   const u=F.map(bound).reduce(max)
   U=max(U,u)
   const upper=Number((u.n*1000000000n+u.d-1n)/u.d)
   const open=limit.lt(u)
   if(open)possible++
   cells.push([x,y,upper,+open])
  }
 }
 visit(C.V.map(z=>fields(p,z)),0,0,1)
 console.log(C.step,cells.length,possible,U.show())
 return {step:C.step,global:outer,U,possible,cells}
}
let C=init(p)
const frames=[slice(C)]
for(const f of H.trace){
 C=condition(C,test(p,f.uv.map(q)),q(f.y))
 frames.push(slice(C))
}
assert(frames[2].possible===0)
writeFileSync(local('Atlas-19.json'),JSON.stringify({schema:'64 x 64. Cells [x-index, y-index, upper rounded up in 1e-9 mm, inconclusive]. Omitted boxes strictly removed.',frames})+'\n')
const s=['<svg width="1200" height="565" viewBox="0 0 1200 565" xmlns="http://www.w3.org/2000/svg" font-family="Segoe UI,Microsoft YaHei,sans-serif" fill="#192e40">','<rect width="1200" height="565" fill="#f7f9fa"/>']
const txt=(x,y,m,size=16,w=400,color='#192e40')=>s.push('<text x="'+x+'" y="'+y+'" font-size="'+size+'" font-weight="'+w+'" fill="'+color+'">'+m+'</text>')
const rect=(x,y,w,h,c)=>s.push('<rect x="'+x+'" y="'+y+'" width="'+w+'" height="'+h+'" fill="'+c+'"/>')
txt(40,42,'两次回执怎样排除剩余的超差可能',27,700)
txt(40,73,'同一控制网的局部支撑块   ·   内弧及边界均保留   ·   合格线 1.102720 mm   ·   坐标 x = −4u，y = −4v',17)
for(const a of frames){
 const i=a.step,X=40+391*i,Y=139,W=320
 txt(X,Y-19,['尚未补测','收到第 1 次回执','收到第 2 次回执'][i],19,650)
 rect(X,Y,W,W,'#e6ebee')
 s.push('<defs><clipPath id="arc'+i+'"><path d="M '+X+' '+Y+'h 320 v 320 A 320 320 0 0 0 '+X+' '+Y+'Z"/></clipPath></defs><g clip-path="url(#arc'+i+')" shape-rendering="crispEdges">')
 for(const [x,y,u,r] of a.cells)rect(X+x*5,Y+(63-y)*5,5,5,r?'#ea8c23':'#80cbb7')
 s.push('</g><path d="M '+X+' '+Y+' A 320 320 0 0 1 '+(X+W)+' '+(Y+W)+'" fill="none" stroke="#204a55" stroke-width="1.5"/>')
 txt(X+17,Y+291,'已裁去',17,400,'#637987')
 for(const [j,f] of H.trace.slice(0,i).entries()){
  const [x,y]=f.uv.map(v=>q(v).mul(-4).show()*W)
  s.push('<circle cx="'+(X+x)+'" cy="'+(Y+W-y)+'" r="6" fill="#142d4a" stroke="white" stroke-width="2"/>')
  txt(X+x-19,Y+W-y+20,''+(j+1),17,700)
 }
 txt(X,489,'全域上界 '+(Math.ceil(a.U.show()*1e6)/1e6).toFixed(6)+' mm',18,600)
 txt(X,515,'尚不能排除超差的块数  '+a.possible,16)
}
for(const [x,color,m] of [[40,'#80cbb7','已证安全'],[220,'#ea8c23','局部界未排除超差'],[490,'#142d4a','已测位置']]){rect(x,538,13,13,color);txt(x+22,551,m,15)}
txt(690,551,'每块使用全部相容控制向量。橙色不表示真实缺陷。',15)
s.push('</svg>')
writeFileSync(local('Atlas-19.svg'),s.join('\n'))
