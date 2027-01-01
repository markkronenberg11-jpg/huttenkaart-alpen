// Zet hutten, huttenroutes en de wegen van en naar het dal klaar voor de proef, in vakken van 0,5 x 0,35 graad.
//   node tools/tochtplanner/inpakken.js      (na haltes.py en dal.js)
// proef/willekeurige-tocht/d/<x>_<y>.json = {h: hutten, s: beginpunten, r: routes}; een route staat in het vak van punt a.
// d/index.json = {v: {vak: aantal beginpunten}, s: [[naam, lat, lon, regio, land, vak, id], ...]}
const fs=require('fs'),path=require('path'),ROOT=path.join(__dirname,'..','..'),W='/tmp/w/tocht/',J=f=>JSON.parse(fs.readFileSync(f));
const UIT=ROOT+'/proef/willekeurige-tocht/d/',DX=.5,DY=.35,DP=14,MAXDAL=8;
const mx=111320*Math.cos(46.5*Math.PI/180),my=110540,afst=(a,b)=>Math.hypot((a.la-b.la)*my,(a.lo-b.lo)*mx),vak=p=>Math.floor(p.lo/DX)+'_'+Math.floor(p.la/DY);
const I=J(ROOT+'/info.json');
const H=J(ROOT+'/huts.json').map(h=>{const f=I[h.i]||{},o={i:h.i,n:h.n,la:h.la,lo:h.lo,e:h.e,l:h.c,r:h.r,s:h.k!=='b'&&!/winterraum/i.test(h.n)&&!'zgso'.includes(f.c||'-')?1:0};
 // q = niemand heeft nagekeken of je er kunt slapen
 if(o.s&&!f.c&&!f.p&&!f.hp&&!/slapen|slaap/i.test(f.t||''))o.q=1;for(const [k,v] of [['p',f.p],['o',f.o],['t',/aanvraag/.test(f.t||'')?f.t:'']])if(v)o[k]=v;o.w_=(h.w?1:0)+(h.op?1:0)+(h.beds?1:0);return o});
// dezelfde hut staat soms twee keer in OpenStreetMap: maar één keer om te slapen
const raster=new Map();for(const h of H){const k=Math.floor(h.la*50)+'_'+Math.floor(h.lo*50);if(!raster.has(k))raster.set(k,[]);raster.get(k).push(h)}
const buur=h=>{const o=[],a=Math.floor(h.la*50),b=Math.floor(h.lo*50);for(let i=a-1;i<=a+1;i++)for(let j=b-1;j<=b+1;j++)o.push(...raster.get(i+'_'+j)||[]);return o};
for(const h of [...H].sort((a,b)=>a.w_-b.w_))if(h.s&&buur(h).some(o=>o!==h&&o.s&&afst(o,h)<(o.n===h.n?1500:120)))h.s=0;
H.forEach(h=>delete h.w_);
const P=J(W+'punten.json'),M=new Map([...H,...P].map(h=>[h.i,h]));
function dun(g){const k=new Uint8Array(g.length);k[0]=k[g.length-1]=1;const st=[[0,g.length-1]];while(st.length){const [a,b]=st.pop();let m=0,w=-1;const dx=(g[b][1]-g[a][1])*mx,dy=(g[b][0]-g[a][0])*my,L=dx*dx+dy*dy;
  for(let i=a+1;i<b;i++){const x=(g[i][1]-g[a][1])*mx,y=(g[i][0]-g[a][0])*my,t=L?Math.max(0,Math.min(1,(x*dx+y*dy)/L)):0,d=Math.hypot(x-t*dx,y-t*dy);if(d>m){m=d;w=i}}
  if(m>DP){k[w]=1;st.push([a,w],[w,b])}}return g.filter((_,i)=>k[i])}
const delta=a=>{let v=0;return a.map(x=>{const d=x-v;v=x;return d})},som=a=>{let v=0;return a.map(x=>v+=x)};
const code=g=>{let a=0,b=0;return dun(g).flatMap(([y,x])=>{const Y=Math.round(y*1e5),X=Math.round(x*1e5),r=[Y-a,X-b];a=Y;b=X;return r})};
const plat=d=>{let a=0,b=0;const g=[];for(let i=0;i<d.length;i+=2){a+=d[i];b+=d[i+1];g.push([a/1e5,b/1e5])}return g};
const hoog=(e,km)=>{const n=Math.max(4,Math.min(30,Math.round(km*3)));return delta(e.length<=n?e:Array.from({length:n},(_,i)=>Math.round(e[Math.round(i*(e.length-1)/(n-1))]/5)*5))};
const kort=(r,g,e)=>{const o={a:r.a,b:r.b,km:+r.km.toFixed(1),up:r.up,dn:r.dn,t:r.t,u:r.u,T:r.T};if(r.unk>.05)o.k=+r.unk.toFixed(1);if(r.gl)o.gl=1;if(r.vf)o.vf=1;if(r.weg>.05)o.w=+r.weg.toFixed(1);o.g=code(g);o.e=hoog(e,r.km);return o};
const R=[];for(const r of J(ROOT+'/routes.json'))if(M.has(r.a)&&M.has(r.b)&&Math.min(r.tab,r.tba)<=9.5)R.push(kort({...r,t:r.tab,u:r.tba},plat(r.g),som(r.e)));
const nh=R.length,per=new Map();
for(const f of fs.readdirSync(W).filter(f=>/^dal_/.test(f)))for(const r of J(W+f)){if(!M.get(r.b).s)continue;if(!per.has(r.b))per.set(r.b,[]);per.get(r.b).push(r)}
// per hut de snelste punten; van elk punt ook de makkelijkere weg
const inG=new Set();for(const l of per.values()){const t={};for(const r of l)t[r.a]=Math.min(t[r.a]||99,r.t);const ok=new Set(Object.keys(t).sort((a,b)=>t[a]-t[b]).slice(0,MAXDAL));for(const r of l)if(ok.has(r.a)){R.push(kort(r,r.g,r.e));inG.add(r.a)}}
fs.rmSync(UIT,{recursive:true,force:true});fs.mkdirSync(UIT,{recursive:true});
const V={},v=k=>V[k]=V[k]||{h:[],s:[],r:[]},met=new Set(R.flatMap(r=>[r.a,r.b]));
for(const h of H)if(met.has(h.i))v(vak(h)).h.push(h);
for(const r of R)v(vak(M.get(r.a))).r.push(r);
const S=[];for(const p of P){if(!inG.has(p.i))continue;let b=null,d=1e9;for(const r of R)if(r.a===p.i){const h=M.get(r.b),a=afst(h,p);if(a<d){d=a;b=h}}
 const e=R.find(r=>r.a===p.i).e[0],o={i:p.i,n:p.n,la:p.la,lo:p.lo,e,k:p.s,b:Object.fromEntries(Object.entries(p.b).filter(([k])=>inG.has(k)))};v(vak(p)).s.push(o);S.push([p.n,p.la,p.lo,b.r,b.l,vak(p),p.i])}
let tot=0,gr=0;for(const k in V){const t=JSON.stringify(V[k]);tot+=t.length;gr=Math.max(gr,t.length);fs.writeFileSync(UIT+k+'.json',t)}
fs.writeFileSync(UIT+'index.json',JSON.stringify({v:Object.fromEntries(Object.entries(V).map(([k,x])=>[k,x.s.length])),s:S}));
console.log(nh,'huttenroutes,',R.length-nh,'wegen van en naar het dal,',S.length,'beginpunten,',H.filter(h=>h.s&&per.has(h.i)).length,'slaaphutten bereikbaar,',Object.keys(V).length,'vakken,',(tot/1e6).toFixed(1)+' MB, grootste',(gr/1e3|0)+' kB');
