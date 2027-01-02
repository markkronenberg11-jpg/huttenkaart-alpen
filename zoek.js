/* Zoekveld voor hutten, toppen en plaatsen, van de echte kaart (index.html) en de schets (schets/index.html).
   Eigen keuzelijst in plaats van een datalist: hoofdletters, accenten en kleine tikfouten maken niet uit (Rimpfishhorn vindt de Rimpfischhorn).
   Zoek.veld({q, lijst, root, items, kies}): q = invoerveld, lijst = <ul>, items() = {L: [hutten en toppen], t: toppen al geladen} of null, kies(o) = er is iets gekozen.
   Een hut of top is {k:'h'|'t', i, n, l (tekst rechts), e (hoogte, toppen)}; een plaats {k:'p', n, la, lo, s (soort), l}. Geeft vers() terug: de items zijn veranderd. */
window.Zoek=(()=>{
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ß/g,'ss').replace(/[^a-z0-9]+/g,' ').trim();
/* kleinste aantal tikfouten tussen q en een stuk van naam n (zoekt q als deel van n) */
function afstand(q,n){const m=q.length;let v=new Array(m+1);for(let j=0;j<=m;j++)v[j]=j;let best=m;
 for(let i=1;i<=n.length;i++){const w=[0];for(let j=1;j<=m;j++)w[j]=Math.min(v[j]+1,w[j-1]+1,v[j-1]+(q[j-1]===n[i-1]?0:1));best=Math.min(best,w[m]);v=w}return best}
/* steden, dorpen, stadsdelen en gehuchten (places.json, tools/pipeline/places.py); pas geladen als je het zoekveld gebruikt */
const SOORT=['stad','dorp','stadsdeel','gehucht'],ZOOM=[12,13.5,14,14.5],SINT=/\b(?:sankt|saint|sint)\b/g;
const goed=(q,z)=>z===q?0:z.startsWith(q)||z.includes(' '+q)?1:z.includes(q)?3:9;
/* de beste 8 uit L (hutten en toppen) en P (plaatsen, of null) */
function vind(q,L,P){const fout=q.length<4?0:q.length<8?1:2,qs=q.replace(SINT,'st'),R=[];
 const tik=(q,z)=>{if(!fout||z.length<q.length-fout||z.length>q.length*2+12)return 99;const d=afstand(q,z);return d>fout?99:3+d};
 for(const o of L){let sc=goed(q,o.z);if(sc===9)sc=tik(q,o.z);if(sc<9)R.push([sc,o])}
 for(const o of P||[]){let sc=9;
  for(const z of o.Z){const g=goed(q,z);if(g<2||z===o.z)sc=Math.min(sc,g); // midden in een andere naam telt niet (Insbruck is niet Martinsbruck)
   if(sc&&(qs!==q||z.startsWith('s')||z.includes(' s')))sc=Math.min(sc,goed(qs,z.replace(SINT,'st')))}
  if(!sc&&o.s===3)sc=.6;else if(sc===1&&!o.s&&(o.z+' ').startsWith(q+' '))sc=.5; // Chamonix-Mont-Blanc gaat voor het gehucht Chamonix
  if(sc<9)R.push([sc,o])}
 if(P&&fout&&R.filter(x=>x[0]<3).length<3)for(const o of P){const sc=Math.min(...o.Z.map((z,k)=>k&&Math.abs(z.length-q.length)>fout?99:tik(q,z)));if(sc<9&&goed(q,o.z)===9)R.push([sc,o])}
 /* bij gelijke stand: stad, hut, dorp, top, stadsdeel, gehucht */
 const rang=o=>o.k==='h'?1:o.k==='t'?3:[0,2,4,5][o.s];
 R.sort((a,b)=>a[0]-b[0]||rang(a[1])-rang(b[1])||(b[1].e||0)-(a[1].e||0)||(a[1].k==='p'?0:a[1].n.localeCompare(b[1].n)));
 /* hoogstens 4 van de 8 zijn plaatsen zolang er genoeg hutten en toppen gevonden zijn, en andersom */
 const V=R.map(x=>x[1]),A=V.filter(o=>o.k==='p'),B=V.filter(o=>o.k!=='p'),n=Math.min(A.length,Math.max(4,8-B.length)),in8=new Set([...A.slice(0,n),...B.slice(0,8-n)]);
 return V.filter(o=>in8.has(o))}
/* de speld bij een gezochte plaats */
let SP=null;function speldWeg(){SP?.remove();SP=null}
function speld(map,o){speldWeg();const d=document.createElement('div');d.className='speld';d.innerHTML=`<b>${esc(o.n)}</b><svg width="26" height="34" viewBox="0 0 26 34" aria-hidden="true"><path d="M13 1C6.4 1 1 6.3 1 12.8 1 21.5 13 33 13 33s12-11.5 12-20.2C25 6.3 19.6 1 13 1z" fill="#c8321f" stroke="#fff" stroke-width="2"/><circle cx="13" cy="12.5" r="4.5" fill="#fff"/></svg>`;
 SP=new maplibregl.Marker({element:d,anchor:'bottom'}).setLngLat([o.lo,o.la]).addTo(map)}
function veld({q,lijst:el,root,items,kies}){let I=null,P=null,PP=null,R=[],K=0;
 const laad=()=>PP||(PP=fetch(root+'places.json').then(r=>{if(!r.ok)throw r.status;return r.json()}).then(j=>{
  P=j.p.map(p=>{const Z=[p[0],...(p[5]?p[5].split('|'):[])].map(norm);return {k:'p',n:p[0],la:p[1],lo:p[2],s:p[3],l:SOORT[p[3]]+' · '+j.r[p[4]],z:Z[0],Z}});
  if(q.value)zoek()}).catch(e=>{PP=null;console.warn('plaatsen',e)}));
 const dicht=()=>{el.hidden=true;q.setAttribute('aria-expanded','false');q.removeAttribute('aria-activedescendant')};
 function zoek(){const s=norm(q.value);if(!I){I=items();I?.L.forEach(o=>o.z=norm(o.n))}R=[];K=0;if(!s||!I){dicht();return}
  R=vind(s,I.L,P);
  el.innerHTML=R.length?R.map((o,k)=>`<li role="option" id="zko${k}" data-zk="${k}" aria-selected="${k===0}">${o.k==='t'?'▲ ':''}<b>${esc(o.n)}</b><small>${esc(o.l)}</small></li>`).join(''):`<li class="geen">${I.t&&(P||!PP)?'Geen hut, top of plaats gevonden.':'Even laden…'}</li>`;
  el.hidden=false;q.setAttribute('aria-expanded','true')}
 const neem=o=>{q.value='';R=[];dicht();q.blur();if(!o)return;speldWeg();kies(o)};
 q.addEventListener('focus',laad);q.addEventListener('input',()=>{laad();zoek()});
 q.addEventListener('keydown',e=>{if(e.key==='Escape'){if(!el.hidden)e.stopPropagation();dicht();return}if(!R.length)return;
  if(e.key==='ArrowDown'||e.key==='ArrowUp'){e.preventDefault();K=(K+(e.key==='ArrowDown'?1:R.length-1))%R.length;el.querySelectorAll('li').forEach((li,k)=>li.setAttribute('aria-selected',k===K));q.setAttribute('aria-activedescendant','zko'+K)}
  else if(e.key==='Enter'){e.preventDefault();neem(R[K])}});
 el.addEventListener('mousedown',e=>{const li=e.target.closest('[data-zk]');if(li){e.preventDefault();neem(R[+li.dataset.zk])}});
 q.addEventListener('blur',()=>setTimeout(dicht,150));
 return {vers(){I=null;if(q.value&&document.activeElement===q)zoek()}}}
return {veld,speld,speldWeg,ZOOM}})();
