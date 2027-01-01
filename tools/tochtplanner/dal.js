// Berekent hoe je van het dal naar de hutten loopt, voor de hele Alpen (issue #70). Volgorde: zie haltes.py.
//   node tools/tochtplanner/dal.js kies|lopen [vak]
// Gebruikt het padennet van router.js (paden uit o/, wegen van OpenFreeMap, hoogte van Mapterhorn). Een eigen servertje
// bewaart de tegels in /tmp/w/tegels, zodat elke tegel maar één keer wordt opgehaald. Kan worden onderbroken.
const fs=require('fs'),path=require('path'),http=require('http'),{chromium}=require('playwright');
const ROOT=path.join(__dirname,'..','..'),W='/tmp/w/tocht/',TG='/tmp/w/tegels/',J=f=>JSON.parse(fs.readFileSync(f));
const MODE=process.argv[2],ALLEEN=process.argv[3],DX=.5,DY=.35,RX=.13,RY=.09,N=3; // vak en rand in graden, pagina's tegelijk
const I=J(ROOT+'/info.json'),H=J(ROOT+'/huts.json').map(h=>({i:h.i,la:h.la,lo:h.lo,s:h.k!=='b'&&!'zgso'.includes((I[h.i]||{}).c||'-')}));
const P=J(W+(MODE==='kies'?'kand.json':'punten.json')),vak=p=>Math.floor(p.lo/DX)+'_'+Math.floor(p.la/DY);
let sjabloon;const bezig=new Map();
async function halen(u,f){if(fs.existsSync(f))return fs.readFileSync(f);if(!bezig.has(f))bezig.set(f,(async()=>{for(let k=0;;k++){try{const r=await fetch(u,{headers:{'user-agent':'hut-map-builder/0.1 (personal project)'}});if(r.status===404||r.status===204){fs.writeFileSync(f,'');return Buffer.alloc(0)}if(!r.ok)throw new Error(r.status);const b=Buffer.from(await r.arrayBuffer());fs.writeFileSync(f,b);return b}catch(e){if(k>4)throw e;await new Promise(r=>setTimeout(r,800*2**k))}}})().finally(()=>bezig.delete(f)));return bezig.get(f)}
const srv=http.createServer(async(q,a)=>{try{const u=q.url.split('?')[0];let b,m;
  if(m=u.match(/^\/ofm\/(\d+)\/(\d+)\/(\d+)$/)){sjabloon=sjabloon||(await(await fetch('https://tiles.openfreemap.org/planet')).json()).tiles[0];b=await halen(sjabloon.replace('{z}',m[1]).replace('{x}',m[2]).replace('{y}',m[3]),`${TG}b${m[1]}_${m[2]}_${m[3]}`)}
  else if(m=u.match(/^\/dem\/(\d+)\/(\d+)\/(\d+)$/))b=await halen(`https://tiles.mapterhorn.com/${m[1]}/${m[2]}/${m[3]}.webp`,`${TG}d${m[1]}_${m[2]}_${m[3]}`);
  else{const f=path.join(ROOT,path.normalize(u));b=u==='/'?'<!doctype html>':fs.existsSync(f)&&fs.readFileSync(f)}
  if(!b||!b.length){a.writeHead(404);return a.end()}a.writeHead(200,{'content-type':u==='/'?'text/html':'application/octet-stream'});a.end(b)}catch(e){a.writeHead(502);a.end()}});
const IN_PAGINA=async({MODE,vak,rand,H,P,MAXU})=>{
 if(!window.PR){let s=await(await fetch('/router.js')).text();s=s.replaceAll('https://tiles.mapterhorn.com/11/${x}/${y}.webp','/dem/11/${x}/${y}');window.__BASE='/';
  const t=s.replace('window.PathRouter={','window.PathRouter={graph,heights,lon2x,lat2y,x2lon,y2lat,mpuAt,EXT,');
  const o=t.replace("if(!ofmTpl){const j=await (await fetch('https://tiles.openfreemap.org/planet')).json();ofmTpl=j.tiles[0]}","ofmTpl='/ofm/{z}/{x}/{y}';");if(t===s||o===t||!s.includes('/dem/11'))throw new Error('router.js is veranderd');(0,eval)(o);window.PR=PathRouter;
  // gletsjers: tweede kopie van de tegeldecoder die ook vlakken leest
  (0,eval)(o.replace('(type!==2&&type!==1)||!geom','(type!==2&&type!==1&&type!==3)||!geom').replace('window.PathRouter={','window.__dec3=decode;window.__ongebruikt={'))}
 const R=PR,E4=R.EXT,x=v=>R.lon2x(v),y=v=>R.lat2y(v),f=v=>Math.floor(v/E4),mpu=R.mpuAt((vak[1]+vak[3])/2);let g;
 try{g=await R.graph(f(x(vak[0]-rand[0])),f(x(vak[2]+rand[0])),f(y(vak[3]+rand[1])),f(y(vak[1]-rand[1])),mpu)}catch(e){if(e.message==='geen')return null;throw e}
 const {NX,NY,adj,comp,size}=g,n=NX.length;
 // paden (o/) en wegen (OpenFreeMap) komen uit verschillende tegels en raken elkaar soms net niet: een doodlopend eind
 // verbinden met het dichtstbijzijnde stuk van een ander deel van het net, als dat binnen 30 m ligt
 const fa=size.map((_,i)=>i),top=i=>{while(fa[i]!==i)i=fa[i]=fa[fa[i]];return i},G=200/mpu,LIM=30/mpu,seg=new Map();
 for(let p=0;p<n;p++)for(const e of adj[p]){const q=e[0];if(q<p)continue;for(let a=Math.floor((Math.min(NX[p],NX[q])-LIM)/G);a<=Math.floor((Math.max(NX[p],NX[q])+LIM)/G);a++)for(let b=Math.floor((Math.min(NY[p],NY[q])-LIM)/G);b<=Math.floor((Math.max(NY[p],NY[q])+LIM)/G);b++){const k=a*1e6+b;let l=seg.get(k);if(!l)seg.set(k,l=[]);l.push(p,q)}}
 const erbij=[];for(let i=0;i<n;i++){if(adj[i].length!==1&&size[comp[i]]>3000)continue;const per=new Map(),l=seg.get(Math.floor(NX[i]/G)*1e6+Math.floor(NY[i]/G))||[];
  for(let k=0;k<l.length;k+=2){const p=l[k],q=l[k+1];if(comp[p]===comp[i])continue;const dx=NX[q]-NX[p],dy=NY[q]-NY[p],L=dx*dx+dy*dy,t=L?Math.max(0,Math.min(1,((NX[i]-NX[p])*dx+(NY[i]-NY[p])*dy)/L)):0,d=Math.hypot(NX[p]+t*dx-NX[i],NY[p]+t*dy-NY[i]);if(d>LIM)continue;const o=per.get(comp[p]);if(!o||d<o[0])per.set(comp[p],[d,p,q])}
  for(const [d,p,q] of per.values())erbij.push([d,i,p,q])}
 for(const [d,i,p,q] of erbij.sort((a,b)=>a[0]-b[0])){const a=top(comp[i]),b=top(comp[p]);if(a===b)continue;fa[a]=b;size[b]+=size[a];for(const v of [p,q]){const l=Math.max(1,Math.hypot(NX[v]-NX[i],NY[v]-NY[i])*mpu);adj[i].push([v,l,1,0,'track']);adj[v].push([i,l,1,0,'track'])}}
 for(let i=0;i<n;i++)size[comp[i]]=size[top(comp[i])];
 let E=await R.heights(NX,NY);
 for(let k=0;k<2;k++){const F=new Float64Array(n);for(let i=0;i<n;i++){let q=E[i],c=1;for(const e of adj[i])if(e[1]<60){q+=E[e[0]];c++}F[i]=q/c}E=F}
 // dichtstbijzijnde punt van een groot stuk padennet (losse stukjes tellen niet)
 const C=300/mpu,ras=new Map();for(let i=0;i<n;i++){if(size[comp[i]]<25000)continue;const k=Math.floor(NX[i]/C)+','+Math.floor(NY[i]/C);let a=ras.get(k);if(!a)ras.set(k,a=[]);a.push(i)}
 const pak=(p,m)=>{const X=x(p.lo),Y=y(p.la),a=Math.floor(X/C),b=Math.floor(Y/C);let w=-1,d=m/mpu;for(let i=a-1;i<=a+1;i++)for(let j=b-1;j<=b+1;j++)for(const q of ras.get(i+','+j)||[]){const e=Math.hypot(NX[q]-X,NY[q]-Y);if(e<d){d=e;w=q}}return w};
 const cost=(u,v,e)=>{const h=e[1]/4000,z=E[v]-E[u],w=z>0?z/300:-z/500;return(h>w?h+w/2:w+h/2)*e[2]};
 const D=new Float64Array(n),V=new Int32Array(n),K=new Array(n);
 function dijkstra(s,cap,max,terug){D.fill(Infinity);V.fill(-1);D[s]=0;K[s]=null;const Q=[[0,s]];
  const push=e=>{let i=Q.length;Q.push(e);while(i){const p=(i-1)>>1;if(Q[p][0]<=e[0])break;Q[i]=Q[p];i=p}Q[i]=e},pop=()=>{const t=Q[0],l=Q.pop(),m=Q.length;if(m){let i=0;for(;;){let a=2*i+1;if(a>=m)break;if(a+1<m&&Q[a+1][0]<Q[a][0])a++;if(Q[a][0]>=l[0])break;Q[i]=Q[a];i=a}Q[i]=l}return t};
  while(Q.length){const [d,u]=pop();if(d>D[u])continue;if(d>max)break;for(const e of adj[u]){if(e[3]>cap||(cap<6&&e[4]==='ferrata'))continue;const v=e[0],c=d+(terug?cost(v,u,e):cost(u,v,e));if(c<D[v]){D[v]=c;V[v]=u;K[v]=e;push([c,v])}}}}
 const inv=p=>p.lo>=vak[0]&&p.lo<vak[2]&&p.la>=vak[1]&&p.la<vak[3],pn=P.map(p=>pak(p,300)),uit=[];
 if(MODE==='kies'){const o={};for(const h of H){if(!h.s||!inv(h))continue;const s=pak(h,300);o[h.i]=[];if(s<0)continue;for(const cap of [3,6]){dijkstra(s,cap,MAXU,true);P.forEach((p,i)=>{if(pn[i]>=0&&D[pn[i]]<MAXU)o[h.i].push([p.k,+D[pn[i]].toFixed(2)])});if(o[h.i].length)break}}return o}
 const GT={},ijs=async l=>{for(const [la,lo] of l){const X=x(lo)/E4,Y=y(la)/E4,k=Math.floor(X)+'/'+Math.floor(Y);GT[k]=GT[k]||fetch('/o/13/'+k+'.pbf').then(r=>r.ok?r.arrayBuffer():null).then(b=>b&&__dec3(b,['glacier']).glacier||null);const L=await GT[k];if(!L)continue;const px=(X%1)*L.ext,py=(Y%1)*L.ext;
   for(const q of L.features){let inn=false;for(const r of q.lines)for(let i=0,j=r.length-1;i<r.length;j=i++){const [a,b]=r[i],[c,d]=r[j];if((b>py)!==(d>py)&&px<(c-a)*(py-b)/(d-b)+a)inn=!inn}if(inn)return 1}}return 0};
 const hn=H.map(h=>h.s?pak(h,300):-1),tijd=(km,a,b)=>{const h=km/4,v=a/300+b/500;return Math.max(h,v)+Math.min(h,v)/2};
 for(let i=0;i<P.length;i++){if(pn[i]<0||!inv(P[i]))continue;const had=new Set();
  for(const cap of [2,3,6]){dijkstra(pn[i],cap,MAXU*1.15,false);
   for(let j=0;j<H.length;j++){if(hn[j]<0||!(D[hn[j]]<MAXU*1.15))continue;const pt=[],ed=[];for(let v=hn[j];v>=0;v=V[v]){pt.push(v);if(V[v]>=0)ed.push(K[v])}pt.reverse();
    const sl=[0,0,0,0,0,0,0];let L=0,weg=0,vf=0;for(const e of ed){L+=e[1];sl[!e[3]&&(e[4]==='road'||e[4]==='track')?1:e[3]]+=e[1];if(e[4]==='road')weg+=e[1];if(e[4]==='ferrata')vf=1}
    let T=0;for(let k=6;k;k--)if(sl[k]>=40){T=k;break}const key=j+':'+Math.round(L/50);if(L<300||had.has(key))continue;had.add(key);
    const line=pt.map(v=>[+R.y2lat(NY[v]).toFixed(5),+R.x2lon(NX[v]).toFixed(5)]),km=L/1000,pr=await R.profile(line,km),t=tijd(km,pr.up,pr.dn);if(t>MAXU)continue;
    uit.push({a:P[i].i,b:H[j].i,km:+km.toFixed(2),up:pr.up,dn:pr.dn,t:+t.toFixed(2),u:+tijd(km,pr.dn,pr.up).toFixed(2),T,unk:+(sl[0]/L).toFixed(2),gl:await ijs(line),vf,weg:+(weg/L).toFixed(2),g:line,e:pr.p.map(q=>q[1])})}}}
 return uit};
(async()=>{fs.mkdirSync(TG,{recursive:true});await new Promise(r=>srv.listen(8770,'127.0.0.1',r));const t0=Date.now();
 P.forEach((p,k)=>p.k=k);const vakken=[...new Set((MODE==='kies'?H.filter(h=>h.s):P).map(vak))].filter(v=>ALLEEN?v===ALLEEN:!fs.existsSync(`${W}${MODE==='kies'?'kies':'dal'}_${v}.json`));let klaar=0;const tot=vakken.length;
 const werker=async()=>{for(let v;v=vakken.pop();){const b=await chromium.launch({args:['--js-flags=--max-old-space-size=3800']});try{const p=await b.newPage();await p.goto('http://127.0.0.1:8770/');
   const [a,c]=v.split('_').map(Number),V=[a*DX,c*DY,(a+1)*DX,(c+1)*DY],bij=q=>q.lo>V[0]-RX&&q.lo<V[2]+RX&&q.la>V[1]-RY&&q.la<V[3]+RY;
   const r=await p.evaluate(IN_PAGINA,{MODE,vak:V,rand:[RX,RY],H:H.filter(bij),P:P.filter(bij).map(({i,la,lo,k})=>({i,la,lo,k})),MAXU:6});
   fs.writeFileSync(`${W}${MODE==='kies'?'kies':'dal'}_${v}.json`,JSON.stringify(r||(MODE==='kies'?{}:[])));console.log(`${++klaar}/${tot} ${v} ${r?Array.isArray(r)?r.length+' wegen':Object.keys(r).length+' hutten':'leeg'} ${(Date.now()-t0)/1000|0} s`)}catch(e){console.log('FOUT',v,String(e.message).slice(0,200))}finally{await b.close()}}};
 await Promise.all(Array.from({length:N},werker));srv.close();process.exit(0)})();
