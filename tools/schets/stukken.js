// Zoekt per stukje route de SAC-tag op in de eigen vectortegels (o/, z13). Uitvoer: /tmp/w/schets/stukken.json
// Draaien vanuit de hoofdmap: node tools/schets/stukken.js
const fs=require('fs'),W='/tmp/w/schets/',Z=13,N=2**Z*4096;
const dec=new Function(fs.readFileSync('router.js','utf8').replace(/^[\s\S]*?\(function\(\)\{/,'').split('// --- tiles ---')[0]+';return decode')();
const T={},X=lo=>(lo+180)/360*N,Y=la=>{const r=la*Math.PI/180;return (1-Math.log(Math.tan(r)+1/Math.cos(r))/Math.PI)/2*N};
const CELL=128;
function tile(x,y){const k=x+'/'+y;if(k in T)return T[k];const f=`o/13/${x}/${y}.pbf`,G=new Map();T[k]=G;if(!fs.existsSync(f))return G;
 const b=fs.readFileSync(f),L=dec(b.buffer.slice(b.byteOffset,b.byteOffset+b.length),['path']).path;if(!L)return G;
 for(const {props,lines} of L.features)for(const l of lines)for(let i=0;i+1<l.length;i++){const s=[...l[i],...l[i+1],props.s||0,props.c];
  for(let a=Math.floor((Math.min(s[0],s[2])-30)/CELL);a<=(Math.max(s[0],s[2])+30)/CELL;a++)for(let c=Math.floor((Math.min(s[1],s[3])-30)/CELL);c<=(Math.max(s[1],s[3])+30)/CELL;c++){const q=a+','+c;G.has(q)?G.get(q).push(s):G.set(q,[s])}}
 return G}
function at(la,lo){const x=X(lo),y=Y(la),tx=Math.floor(x/4096),ty=Math.floor(y/4096),px=x-tx*4096,py=y-ty*4096;let d=30,b=null;
 for(const s of tile(tx,ty).get(Math.floor(px/CELL)+','+Math.floor(py/CELL))||[]){const dx=s[2]-s[0],dy=s[3]-s[1],t=Math.max(0,Math.min(1,((px-s[0])*dx+(py-s[1])*dy)/(dx*dx+dy*dy||1))),e=Math.hypot(s[0]+t*dx-px,s[1]+t*dy-py)-(s[4]?3:0);if(e<d){d=e;b=s}}
 return b?(b[4]||(b[5]==='track'?1:0)):0}
function runs(g,km,max){const d=[0];for(let i=1;i<g.length;i++)d.push(d[i-1]+Math.hypot((g[i][0]-g[i-1][0])*111.2,(g[i][1]-g[i-1][1])*111.2*Math.cos(g[i][0]*Math.PI/180)));
 const D=d[d.length-1],n=Math.max(4,Math.round(D/.04)),v=[];let j=0;for(let i=0;i<n;i++){const q=(i+.5)/n*D;while(d[j+1]<q)j++;const t=(q-d[j])/(d[j+1]-d[j]||1);v.push(Math.min(max||6,at(g[j][0]+(g[j+1][0]-g[j][0])*t,g[j][1]+(g[j+1][1]-g[j][1])*t)))}
 let r=[];for(const t of v){const l=r[r.length-1];l&&l[0]===t?l[1]++:r.push([t,1])}
 for(;;){let m=-1;r.forEach((q,i)=>{if(q[1]<4&&!(q[0]===max&&q[1]>1)&&r.length>1&&(m<0||q[1]<r[m][1]))m=i});if(m<0)break;const a=r[m-1],b=r[m+1],to=!b||(a&&a[1]>b[1])?a:b;to[1]+=r[m][1];r.splice(m,1);const z=[];for(const q of r){const l=z[z.length-1];l&&l[0]===q[0]?l[1]+=q[1]:z.push(q)}r=z}
 return r.map(([t,c])=>[t,+(c/n*km).toFixed(2)]).flat()}
const tours=JSON.parse(fs.readFileSync(W+'tours.json')),R=JSON.parse(fs.readFileSync('routes.json')),D=JSON.parse(fs.readFileSync('schets/data.json')),want=new Set(D.routes.map(r=>r.a+r.b)),out={t:[],r:{}};
let k=[0,0,0,0,0,0,0],miss=0,legs=0;
for(const t of tours)out.t.push(t.L.map(x=>{const s=runs(x.g,x.km,x.T);legs++;let m=0;for(let i=0;i<s.length;i+=2){k[s[i]]+=s[i+1];m=Math.max(m,s[i])}if(m<x.T){miss++;}return s}));
for(const r of R){if(!want.has(r.a+r.b))continue;const g=[];let a=0,b=0;for(let i=0;i<r.g.length;i+=2){a+=r.g[i];b+=r.g[i+1];g.push([a/1e5,b/1e5])}out.r[r.a+r.b]=runs(g,r.km,r.T)}
fs.writeFileSync(W+'stukken.json',JSON.stringify(out));console.log('km per T (0 = onbekend)',k.map(x=>x.toFixed(0)).join(' '),'etappes',legs,'zwaarste stuk niet teruggevonden',miss);
console.log(tours.map((t,i)=>t.n+': '+out.t[i].map(s=>s.join(',')).join(' | ')).slice(0,3).join('\n'));
