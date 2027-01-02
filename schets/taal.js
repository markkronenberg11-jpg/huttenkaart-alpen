/* Talen van de schets: Nederlands (de bron), Duits en Engels. De vertalingen staan in teksten.js; daar staat ook hoe je er een toevoegt.
   index.html blijft gewoon Nederlands. Staat de taal op Duits of Engels, dan vertaalt dit bestand elke tekst op het moment dat hij op de pagina komt
   (ook title, aria-label en placeholder). In het Nederlands doet het niets. Een tekst zonder vertaling blijft Nederlands.
   Alleen wat niet op de pagina zelf staat, vertaal je in de code met taal('…'): tekst op het canvas, confirm/prompt en de inhoud van een GPX.
   TAAL.nu = 'nl' | 'de' | 'en', TAAL.loc = voor getallen en datums, TAAL.opnieuw = tekent de pagina opnieuw na een wissel (index.html). */
window.TAAL=(()=>{
const LOC={nl:'nl-NL',de:'de-DE',en:'en-GB'},NAAM={nl:'Nederlands',de:'Deutsch',en:'English'},SL='schets-taal';
const VLAG={nl:'<path fill="#fff" d="M0 0h30v20H0z"/><path fill="#ae1c28" d="M0 0h30v6.67H0z"/><path fill="#21468b" d="M0 13.33h30V20H0z"/>',
 de:'<path d="M0 0h30v20H0z"/><path fill="#d00" d="M0 6.67h30V20H0z"/><path fill="#ffce00" d="M0 13.33h30V20H0z"/>',
 en:'<path fill="#012169" d="M0 0h30v20H0z"/><path stroke="#fff" stroke-width="4" d="m0 0 30 20M30 0 0 20"/><path stroke="#c8102e" stroke-width="1.6" d="m0 0 30 20M30 0 0 20"/><path stroke="#fff" stroke-width="6.6" d="M15 0v20M0 10h30"/><path stroke="#c8102e" stroke-width="4" d="M15 0v20M0 10h30"/>'};
const vlag=t=>`<svg viewBox="0 0 30 20" aria-hidden="true">${VLAG[t]}</svg>`;
let nu='nl';try{const t=localStorage.getItem(SL);if(LOC[t])nu=t}catch(e){}

/* ---- de tabel: vaste teksten in een Map, teksten met plekhouders als regex (de meest precieze eerst) ---- */
let VAST,PAT,CA=new Map();const MIS=new Set(); // MIS: stukken zonder vertaling, voor de controle
function laad(){if(VAST)return;VAST=new Map();PAT=[];const kaal=s=>s.replace(/[.:]$/,'');
 for(const r of window.TEKSTEN.split('\n')){if(!r.trim()||r.startsWith('//'))continue;const [nl,de,en]=r.split(' | ').map(s=>s.trim());if(!en)console.warn('teksten.js: regel zonder drie talen:',r);
  for(const f of /[.:]$/.test(nl)?[s=>s,kaal]:[s=>s]){const k=f(nl),v={de:f(de||nl),en:f(en||nl)};
   if(!/#|\{\}/.test(k)){if(!VAST.has(k))VAST.set(k,v);continue}
   const re=new RegExp('^'+k.split(/(#|\{\})/).map(p=>p==='#'?'([-−<>]?\\d(?:[\\d.,:–]*\\d)?)':p==='{}'?'(.+?)':p.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')).join('')+'$');
   PAT.push({re,v,num:k.match(/#|\{\}/g).map(x=>x==='#'),w:k.replace(/#|\{\}/g,'').length+k.split('#').length*.1})}}
 PAT.sort((a,b)=>b.w-a.w)}
const vul=(s,g)=>{let n=0;return s.replace(/#|\{(\d?)\}/g,(_,i)=>g[i?i-1:n++])};
const DEEL=[' · ','. ','; ',', ',': ',' (',' en ',' of '],VGW={' en ':{de:' und ',en:' and '},' of ':{de:' oder ',en:' or '}};
/* geeft de vertaling, of null als er niets te vertalen viel */
function zoek(s){if(!/[a-zà-ÿ]/i.test(s))return null;const k=nu+s;if(CA.has(k))return CA.get(k);const r=reken(s);if(CA.size>2e4)CA.clear();CA.set(k,r);return r}
function reken(s){const v=VAST.get(s);if(v)return v[nu];
 if(/\) en .*\)$/.test(s)){const R=s.split(' en ').map(zoek);if(R.every(r=>r!==null))return R.join(VGW[' en '][nu])} // twee liften: "A (gondel) en B (kabelbaan)"
 for(const p of PAT){const m=p.re.exec(s);if(m)return vul(p.v[nu],m.slice(1).map((g,i)=>p.num[i]?g:zoek(g)??g))}
 const q=/^([\s,.;:()·▲↶‹›+–|"]*)(.*?)([\s,.;:()…"·]*)$/s.exec(s);if(q&&q[2]&&q[2]!==s){const r=zoek(q[2]);if(r!==null)return q[1]+r+q[3]}
 /* eindigt de tekst met een vaste tekst van meer zinnen, dan blijft die heel */
 for(let i=s.indexOf('. ');i>0;i=s.indexOf('. ',i+2)){const e=VAST.get(s.slice(i+2));if(e){const k=s.slice(0,i);return (zoek(k)??k)+'. '+e[nu]}}
 for(const d of DEEL){if(!s.includes(d))continue;const D=s.split(d),R=D.map(zoek),w=VGW[d];
  /* "en" en "of" zitten ook in namen: alleen knippen als elk stuk een vertaling heeft of een getal is */
  if(w?R.every((r,i)=>r!==null||/^[\d\s.,:]+$/.test(D[i])):R.some(r=>r!==null))return R.map((r,i)=>r??D[i]).join(w?w[nu]:d)}
 MIS.add(s);return null}
function taal(s){if(nu==='nl'||s==null)return s;laad();const t=String(s).replace(/\u00a0/g,' '),m=/^(\s*)(.*?)(\s*)$/s.exec(t);return m[2]?m[1]+(zoek(m[2].replace(/\s+/g,' '))??m[2])+m[3]:s}

/* ---- de pagina: elke tekst onthoudt zijn Nederlandse bron, zodat wisselen heen en terug kan ---- */
const ATT=['title','aria-label','placeholder','alt','label'],BRON=new WeakMap();
const zet=(o,naam,oud,schrijf)=>{let b=BRON.get(o);if(!b)BRON.set(o,b={});const e=b[naam],nl=e&&e.uit===oud?e.nl:oud,uit=taal(nl);b[naam]={nl,uit};if(uit!==oud)schrijf(uit)};
const tekst=n=>{const p=n.parentNode?.nodeName;if(p!=='SCRIPT'&&p!=='STYLE'&&/\S/.test(n.nodeValue))zet(n,'t',n.nodeValue,v=>n.nodeValue=v)};
const attr=(e,a)=>{const v=e.getAttribute(a);if(v)zet(e,a,v,w=>e.setAttribute(a,w))};
function boom(n){if(n.nodeType===3)return tekst(n);if(n.nodeType!==1)return;const el=e=>{for(const a of ATT)if(e.hasAttribute(a))attr(e,a)};el(n);
 const w=document.createTreeWalker(n,5);while(w.nextNode()){const c=w.currentNode;c.nodeType===3?tekst(c):el(c)}}
const ob=new MutationObserver(L=>{for(const m of L){if(m.type==='characterData')tekst(m.target);else if(m.type==='attributes')attr(m.target,m.attributeName);else m.addedNodes.forEach(boom)}});
const kijk=()=>{ob.disconnect();if(nu!=='nl')ob.observe(document.body,{subtree:true,childList:true,characterData:true,attributes:true,attributeFilter:ATT})};
let titel=null;
function alles(){document.documentElement.lang=nu;titel??=document.title;document.title=taal(titel);boom(document.body);kijk();knop()}

/* ---- het vlaggetje in de kop, met een menu ---- */
function knop(){const b=document.getElementById('tlk');if(!b)return;b.innerHTML=vlag(nu);b.setAttribute('aria-label','Taal: '+NAAM[nu]);b.title='Kies een taal';
 document.querySelectorAll('#tlm button').forEach(x=>x.setAttribute('aria-pressed',x.dataset.taal===nu))}
function kies(t){if(!LOC[t]||t===nu)return;nu=t;try{localStorage.setItem(SL,t)}catch(e){}ob.disconnect();api.opnieuw?.();alles()}
function start(){const b=document.getElementById('tlk'),m=document.getElementById('tlm');
 m.innerHTML=Object.keys(LOC).map(t=>`<button type="button" data-taal="${t}" lang="${t}">${vlag(t)}${NAAM[t]}</button>`).join('');
 const open=o=>{m.hidden=!o;b.setAttribute('aria-expanded',o)};
 b.addEventListener('click',()=>open(m.hidden));
 m.addEventListener('click',e=>{const x=e.target.closest('[data-taal]');if(x){open(false);kies(x.dataset.taal);b.focus()}});
 document.addEventListener('pointerdown',e=>{if(!e.target.closest('.tlw'))open(false)});
 document.addEventListener('keydown',e=>{if(e.key==='Escape'&&!m.hidden){open(false);b.focus()}});alles()}
const api={get nu(){return nu},get loc(){return LOC[nu]},kies,start,opnieuw:null,mis:MIS};
window.taal=taal;return api})();
