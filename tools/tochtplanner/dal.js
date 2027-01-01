// Maakt proef/willekeurige-tocht/data.js: de hutten, de huttenroutes en de wegen tussen dal en hut voor de
// proef met willekeurige tochten (issue #70). Alleen het Stubaital.
//   python3 -m http.server 8765      (in de hoofdmap)
//   node tools/tochtplanner/dal.js
// Huttenroutes komen uit routes.json. De stukken van en naar het dal staan daar niet in; die berekent dit script met
// het padennet van router.js (paden uit o/, wegen van OpenFreeMap, hoogte van Mapterhorn), vanaf echte bushaltes.
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const ROOT=path.join(__dirname,'..','..'),J=f=>JSON.parse(fs.readFileSync(path.join(ROOT,f)));
const URL=process.argv[2]||'http://localhost:8765/';
const VAK=[46.935,11.055,47.195,11.435]; // zuid, west, noord, oost: wat op kaart.webp past
// Haltes van de buslijn door het Stubaital, van beneden naar boven (plek uit OpenStreetMap). De Oberissalm ligt in een
// zijdal zonder gewone lijnbus.
const HALTES=[['Fulpmes',47.15544,11.35195],['Medraz',47.14239,11.3419],['Neder',47.12182,11.32639],['Neustift',47.11006,11.30607],['Milders',47.09872,11.28309],['Krößbach',47.07992,11.26594],['Volderau',47.0676,11.254],['Falbeson',47.04696,11.23148],['Ranalt',47.03536,11.22409],['Halte Nürnberger Hütte',47.02691,11.22194],['Grawa Alm',47.0148,11.18746],['Halte Sulzenauhütte',47.01532,11.18108],['Mutterbergalm',47.01104,11.15544],['Oberissalm',47.09484,11.19352]];
const MAXU=6.5,DP=8; // langste weg van of naar het dal (uur); vereenvoudigen van de lijn (m)
const mx=111320*Math.cos(47.05*Math.PI/180),my=110540,afst=(a,b)=>Math.hypot((a[0]-b[0])*my,(a[1]-b[1])*mx);
const I=J('info.json'),alle=J('huts.json'),inV=h=>h.la>VAK[0]&&h.la<VAK[2]&&h.lo>VAK[1]&&h.lo<VAK[3];
// slapen kan bij een bemande hut of alm met slaapplaats; z/g/s/o en bivakken tellen alleen als punt onderweg
const H=alle.filter(inV).map(h=>{const f=I[h.i]||{};return {i:h.i,n:h.n,la:h.la,lo:h.lo,e:h.e,s:h.k!=='b'&&!/winterraum/i.test(h.n)&&!'zgso'.includes(f.c||'-')?1:0,c:f.c||'',p:f.p||'',hp:f.hp||'',t:f.t||'',o:f.o||'',w:f.b||f.w||h.w||''}});
// dubbele invoer van dezelfde hut in OpenStreetMap: maar één keer om te slapen
H.forEach((h,i)=>{if(h.s&&H.some((o,j)=>j<i&&o.s&&o.n===h.n&&afst([o.la,o.lo],[h.la,h.lo])<1500))h.s=0});
const M=Object.fromEntries(H.map(h=>[h.i,h]));
function plat(d){let a=0,b=0;const g=[];for(let i=0;i<d.length;i+=2){a+=d[i];b+=d[i+1];g.push([a/1e5,b/1e5])}return g}
function dun(g){const k=new Uint8Array(g.length);k[0]=k[g.length-1]=1;const st=[[0,g.length-1]];while(st.length){const [a,b]=st.pop();let m=0,w=-1;const dx=(g[b][1]-g[a][1])*mx,dy=(g[b][0]-g[a][0])*my,L=dx*dx+dy*dy;
  for(let i=a+1;i<b;i++){const x=(g[i][1]-g[a][1])*mx,y=(g[i][0]-g[a][0])*my,t=L?Math.max(0,Math.min(1,(x*dx+y*dy)/L)):0,d=Math.hypot(x-t*dx,y-t*dy);if(d>m){m=d;w=i}}
  if(m>DP){k[w]=1;st.push([a,w],[w,b])}}return g.filter((_,i)=>k[i])}
const code=g=>{let a=0,b=0;return dun(g).flatMap(([y,x])=>{const Y=Math.round(y*1e5),X=Math.round(x*1e5),r=[Y-a,X-b];a=Y;b=X;return r})};
const som=d=>{let a=0;return d.map(v=>a+=v)};
const E=J('routes.json').filter(r=>M[r.a]&&M[r.b]).map(r=>({a:r.a,b:r.b,km:r.km,up:r.up,dn:r.dn,t:r.tab,u:r.tba,T:r.T,unk:r.unk,gl:r.gl,vf:r.vf,g:code(plat(r.g)),e:som(r.e)}));
(async()=>{
 const br=await chromium.launch();const p=await br.newPage();p.on('console',m=>console.log(m.text()));await p.goto(URL+'README.md');
 const uit=await p.evaluate(async({HALTES,H,MAXU})=>{
  window.__BASE='/';
  let s=await(await fetch('/router.js')).text();const t=s.replace('window.PathRouter={','window.PathRouter={graph,nearest,split,heights,lon2x,lat2y,x2lon,y2lat,mpuAt,EXT,');if(t===s)throw new Error('router.js is veranderd');(0,eval)(t);const P=PathRouter;
  const x=v=>P.lon2x(v),y=v=>P.lat2y(v),f=v=>Math.floor(v/P.EXT),mpu=P.mpuAt(47.05);
  const g=await P.graph(f(x(11.06)),f(x(11.43)),f(y(47.19)),f(y(46.96)),mpu);
  const cs=g.size.map((l,i)=>[Math.round(l/1000),i]).sort((a,b)=>b[0]-a[0]).slice(0,8);console.log('onderdelen km',JSON.stringify(cs),g.NX.length);
  // per punt: het dichtste punt op het grootste stuk padennet
  const big=g.size.indexOf(Math.max(...g.size));
  const pak=(la,lo,m)=>{const n=P.nearest(g,x(lo),y(la),m).get(big);return n?P.split(g,n):-1};
  const hs=HALTES.map(h=>pak(h[1],h[2],250)),hh=H.map(h=>h.la>46.96&&h.la<47.19&&h.lo>11.06&&h.lo<11.43?pak(h.la,h.lo,300):-1);
  const {NX,NY,adj}=g,N=NX.length;let E=await P.heights(NX,NY);
  for(let k=0;k<2;k++){const F=new Float64Array(N);for(let i=0;i<N;i++){let q=E[i],n=1;for(const e of adj[i])if(e[1]<60){q+=E[e[0]];n++}F[i]=q/n}E=F}
  const cost=(u,e)=>{const h=e[1]/4000,z=E[e[0]]-E[u],v=z>0?z/300:-z/500;return(h>v?h+v/2:v+h/2)*e[2]};
  // gletsjers: tweede kopie van de tegeldecoder die ook vlakken leest
  (0,eval)(s.replace('(type!==2&&type!==1)||!geom','(type!==2&&type!==1&&type!==3)||!geom').replace('window.PathRouter={','window.__dec3=decode;window.__ongebruikt={'));const GT={};
  const ijs=async l=>{for(const [la,lo] of l){const X=P.lon2x(lo)/P.EXT,Y=P.lat2y(la)/P.EXT,k=Math.floor(X)+'/'+Math.floor(Y);
   GT[k]=GT[k]||fetch('/o/13/'+k+'.pbf').then(r=>r.ok?r.arrayBuffer():null).then(b=>b&&__dec3(b,['glacier']).glacier||null);const L=await GT[k];if(!L)continue;const px=(X%1)*L.ext,py=(Y%1)*L.ext;
   for(const f of L.features){let inn=false;for(const q of f.lines)for(let i=0,j=q.length-1;i<q.length;j=i++){const [a,b]=q[i],[c,d]=q[j];if((b>py)!==(d>py)&&px<(c-a)*(py-b)/(d-b)+a)inn=!inn}if(inn)return 1}}return 0};
  const out=[];
  for(let i=0;i<hs.length;i++){if(hs[i]<0){out.push({fout:HALTES[i][0]});continue}const gehad=new Set();
   for(const cap of [2,3,6]){const D=new Float64Array(N).fill(Infinity),V=new Int32Array(N).fill(-1),W=new Array(N);D[hs[i]]=0;
    const Q=[[0,hs[i]]],push=e=>{Q.push(e);let i=Q.length-1;while(i){const p=(i-1)>>1;if(Q[p][0]<=Q[i][0])break;[Q[p],Q[i]]=[Q[i],Q[p]];i=p}},pop=()=>{const t=Q[0],l=Q.pop();if(Q.length){Q[0]=l;let i=0;for(;;){const a=2*i+1,b=a+1;let m=i;if(a<Q.length&&Q[a][0]<Q[m][0])m=a;if(b<Q.length&&Q[b][0]<Q[m][0])m=b;if(m===i)break;[Q[m],Q[i]]=[Q[i],Q[m]];i=m}}return t};
    while(Q.length){const [d,u]=pop();if(d>D[u]||d>MAXU*1.3)continue;for(const e of adj[u]){if(e[3]>cap||(cap<6&&e[4]==='ferrata'))continue;const n=d+cost(u,e);if(n<D[e[0]]){D[e[0]]=n;V[e[0]]=u;W[e[0]]=e;push([n,e[0]])}}}
    for(let j=0;j<H.length;j++){if(hh[j]<0||!isFinite(D[hh[j]]))continue;const pt=[],ed=[];for(let v=hh[j];v>=0;v=V[v]){pt.push(v);if(W[v])ed.push(W[v])}pt.reverse();
     const sl=[0,0,0,0,0,0,0];let L=0,weg=0,vf=0;for(const e of ed){L+=e[1];sl[!e[3]&&(e[4]==='road'||e[4]==='track')?1:e[3]]+=e[1];if(e[4]==='road')weg+=e[1];if(e[4]==='ferrata')vf=1}
     let T=0;for(let k=6;k;k--)if(sl[k]>=40){T=k;break}
     const key=j+':'+Math.round(L/50);if(L<300||gehad.has(key))continue;gehad.add(key);
     const line=pt.map(v=>[P.y2lat(NY[v]),P.x2lon(NX[v])]);const pr=await P.profile(line,L/1000);
     const km=L/1000,tijd=(a,b)=>{const h=km/4,v=a/300+b/500;return Math.max(h,v)+Math.min(h,v)/2};
     const tt=tijd(pr.up,pr.dn);if(tt>MAXU)continue;
     out.push({a:'h'+i,b:H[j].i,km:+km.toFixed(2),up:pr.up,dn:pr.dn,t:+tt.toFixed(2),u:+tijd(pr.dn,pr.up).toFixed(2),T,unk:+(sl[0]/L).toFixed(2),gl:await ijs(line),vf,weg:+(weg/L).toFixed(2),g:line,e:pr.p.map(q=>q[1])})}}}
  return out},{HALTES,H,MAXU});
 await br.close();
 for(const r of uit)if(r.fout)console.log('geen pad bij',r.fout);
 const dal=uit.filter(r=>!r.fout).map(r=>({...r,g:code(r.g)}));
 const K=[];let km=0;HALTES.forEach((h,i)=>{if(i&&i<HALTES.length-1)km+=afst(HALTES[i-1].slice(1),h.slice(1))*1.1/1000;const zij=i===HALTES.length-1;
  K.push({i:'h'+i,n:h[0],la:h[1],lo:h[2],e:0,bus:zij?null:+km.toFixed(1)})});
 for(const k of K){const r=dal.find(r=>r.a===k.i);k.e=r?r.e[0]:0}
 const R=[...E,...dal],in_=new Set(R.flatMap(r=>[r.a,r.b])),data={haltes:K,hutten:H.filter(h=>in_.has(h.i)),routes:R};
 const f=path.join(ROOT,'proef/willekeurige-tocht/data.js');fs.mkdirSync(path.dirname(f),{recursive:true});
 fs.writeFileSync(f,'// gemaakt door tools/tochtplanner/dal.js\nwindow.TOCHTDATA='+JSON.stringify(data)+';\n');
 console.log(E.length,'huttenroutes,',dal.length,'stukken van en naar het dal,',data.hutten.filter(h=>h.s).length,'hutten om te slapen,',(fs.statSync(f).size/1024|0)+' kB');
 for(const k of K)console.log(k.n,k.e+' m',k.bus+' km |',dal.filter(r=>r.a===k.i&&M[r.b].s).sort((a,b)=>a.t-b.t).slice(0,7).map(r=>`${M[r.b].n} ${r.t}u T${r.T}`).join(', '));
})();
