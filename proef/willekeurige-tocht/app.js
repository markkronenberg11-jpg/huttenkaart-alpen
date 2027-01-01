// De pagina rond zoek.js: eisen, gebied kiezen, vakken laden, kaart en hoogteprofiel (issue #70).
{
const $=i=>document.getElementById(i),esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';'),T=Tochtzoeker;
const uur=t=>{const m=Math.round(t*12)*5;return (m/60|0)+':'+String(m%60).padStart(2,'0')},getal=n=>Math.round(n).toLocaleString('nl-NL'),km=n=>n.toFixed(1).replace('.',',');
const LAND={AT:'Oostenrijk',CH:'Zwitserland',IT:'Italië',FR:'Frankrijk'};
const TT={2:'Rustig: korte dagen over bergpaden, weinig klimmen.',3:'Stevig: smalle, steile paden en elke tocht komt boven de 2000 m.',4:'Zwaar: lange dagen, veel klimmen en soms handen nodig. Komt boven de 2400 m.',5:'',6:''};
// bij Combinatie gaat T alleen over de stukken tussen de hutten
const TC={2:'Tussen de hutten: rustige bergpaden.',3:'Tussen de hutten: hoogstens smalle, steile paden.',4:'Tussen de hutten: ook stukken waar je handen nodig hebt.',5:'Tussen de hutten: klauteren, en ook gletsjers en klettersteigen.',6:'Tussen de hutten: ook heel steil terrein en gletsjers.'};
const ST={hut:'Van hut naar hut lopen, zonder toppen die moeten.',combi:'Van hut naar hut, met onderweg een of meer toppen.',berg:'Je slaapt in één hut en gaat elke dag naar een andere top, steeds boven de 3000 m.'};
const GT={F:'F (facile): de makkelijkste alpiene graad. Vaak een gletsjer zonder steile stukken, maar wel met touw en stijgijzers.',P:'PD (peu difficile): steilere sneeuw, spleten en korte stukken klimmen. Je moet zelf kunnen zekeren.',A:'AD (assez difficile): lange, steile sneeuw of ijs en klimmen op graten. Alleen voor ervaren alpinisten.'},GN={F:'F',P:'PD',A:'AD'};
const klim=()=>E.soort!=='hut',berg=()=>E.soort==='berg',waar=()=>klim()?'alles':E.waar;
$('Ts').innerHTML=[2,3,4,5,6].map(t=>`<label><input type="radio" name="T" value="${t}" id="T${t}"><span>T${t}</span></label>`).join('');
// ---- eisen ----
const LEEG={...T.standaard,waar:'alles',plek:'',bg:0};let E={...LEEG};
try{const o=JSON.parse(localStorage.getItem('wt-eisen4')||'{}');for(const k in E)if(typeof o[k]===typeof E[k])E[k]=o[k]}catch(e){}
if(!klim()&&E.T>4)E.T=4;
function vul(){const k=klim(),b0=berg();$('s-'+E.soort).checked=true;$('soortt').textContent=ST[E.soort];$('bg'+E.bg).checked=true;$('g-'+E.graad).checked=true;$('grt').textContent=GT[E.graad];$('toppen').textContent=E.toppen;$('tmin').disabled=E.toppen<=1;$('tplus').disabled=E.toppen>=E.dagen-2;
 $('bgv').hidden=$('grv').hidden=!k;$('waarv').hidden=k;$('topv').hidden=E.soort!=='combi';$('rondv').hidden=$('Tv').hidden=$('urenv').hidden=$('glv').hidden=$('vfv').hidden=b0;$('urent').hidden=!k;$('Tl').textContent=k?'Looproutes tussen de hutten':'Niveau van de tocht';for(const t of [5,6])$('T'+t).parentNode.hidden=!k;
 $('dagen').textContent=E.dagen;$('min1').disabled=E.dagen<=(k?3:2);$('plus1').disabled=E.dagen>=9;$(E.rond?'rond1':'rond0').checked=true;$('busv').hidden=E.rond||b0;const b=$('bus'+E.bus);if(b)b.checked=true;$('min').value=E.min;$('max').value=E.max;$('T'+E.T).checked=true;$('Tt').textContent=(k?TC:TT)[E.T];$('gl').checked=E.gl;$('vf').checked=E.vf;$('biv').checked=E.biv;$('bivv').hidden=!k;$('c2c').hidden=!k;c2cLaag();$('waar').value=E.waar;$('zoekv').hidden=k||E.waar!=='plek'}
// een ander niveau past ook de uren per dag aan; die kun je daarna zelf nog veranderen
// bij T5 en T6 (alpineren) gaan gletsjer en klettersteig vanzelf aan, en daaronder weer uit
const uren=t=>({min:T.NIV[t].uren[0],max:T.NIV[t].uren[1]}),bijT=(t,nu)=>({T:t,...uren(t),...(t>4!==nu>4?{gl:t>4,vf:t>4,}:{})});
function zet(o){if(o.soort&&o.soort!==E.soort){const t=o.soort==='hut'?Math.min(4,o.T||E.T):o.T||E.T;o={...bijT(t,E.T),...(o.soort==='hut'?{biv:false}:{}),...o,T:t};E.T=t}if(o.T&&o.T!==E.T)o={...bijT(o.T,E.T),...o};Object.assign(E,o);if(klim()){E.dagen=Math.max(3,E.dagen);E.toppen=Math.max(1,Math.min(E.toppen,E.dagen-2))}if(E.min>E.max)E.min=E.max;vul();try{localStorage.setItem('wt-eisen4',JSON.stringify(E))}catch(e){}}
$('min1').onclick=()=>zet({dagen:Math.max(2,E.dagen-1)});$('tmin').onclick=()=>zet({toppen:E.toppen-1});$('tplus').onclick=()=>zet({toppen:E.toppen+1});$('plus1').onclick=()=>zet({dagen:Math.min(9,E.dagen+1)});
$('f').addEventListener('change',e=>{const t=e.target;if(t.id==='plaats')return;if(t.id==='waar'){zet({waar:t.value});if(t.value==='plek')$('plaats').focus();return}
 if(t.name==='rond')zet({rond:t.value==='1'});else if(t.name==='soort'||t.name==='graad')zet({[t.name]:t.value});else if(t.name)zet({[t.name]:+t.value});else if(t.type==='checkbox')zet({[t.id]:t.checked});else zet({[t.id]:+t.value})});
// ---- gebieden en beginplaatsen ----
let IX=null;const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/ß/g,'ss');
const ixKlaar=fetch('d/index.json').then(r=>{if(!r.ok)throw new Error(r.status);return r.json()}).then(x=>{IX=x;const per={};for(const s of x.s)if(LAND[s[4]])(per[s[4]]=per[s[4]]||new Set()).add(s[3]);
 $('waar').innerHTML='<option value="alles">Hele Alpen</option><option value="beeld">Wat nu op de kaart te zien is</option><option value="plek">Een beginplaats kiezen</option>'+Object.keys(LAND).map(l=>{const r=[...per[l]||[]].filter(r=>r!==LAND[l]).sort();return `<optgroup label="${LAND[l]}"><option value="l:${l}">Heel ${LAND[l]}</option>${r.map(r=>`<option value="r:${esc(r)}">${esc(r)}</option>`).join('')}</optgroup>`}).join('');
 if(![...$('waar').options].some(o=>o.value===E.waar))E.waar='alles';$('plaats').value=E.plek;vul()});
function zoekPlek(q){const n=norm(q);if(n.length<2)return [];const a=[];for(const s of IX.s){const i=norm(s[0]).indexOf(n);if(i>=0)a.push([i?1:0,s[0].length,s])}return a.sort((x,y)=>x[0]-y[0]||x[1]-y[1]).slice(0,6).map(x=>x[2])}
function plekUit(){const s=IX.s.find(s=>s[0]===E.plek);return s||null}
$('plaats').oninput=()=>{if(!IX)return;const l=zoekPlek($('plaats').value);E.plek='';$('sug').innerHTML=l.map((s,i)=>`<button type="button" data-i="${i}">${esc(s[0])} <span class="klein">${esc(s[3])}</span></button>`).join('');$('sug').querySelectorAll('button').forEach(b=>b.onclick=()=>{const s=l[b.dataset.i];$('plaats').value=s[0];$('sug').innerHTML='';zet({plek:s[0]})})};
$('plaats').onkeydown=e=>{if(e.key==='Enter'){const b=$('sug').querySelector('button');if(b){e.preventDefault();b.click()}}};
// welke beginpunten mogen?
let bij0=null;function punten(){if(klim()){bij0=bij0||new Set(IX.k.flatMap(k=>T.rondom(k)));return IX.s.filter(s=>bij0.has(s[5])&&(!E.bg||(s[1]>45.4)===(E.bg===1)))}
 const w=E.waar;let f=()=>true;if(w==='beeld'){const b=map.getBounds();f=s=>b.contains([s[2],s[1]])}else if(w==='plek'){const p=plekUit();if(!p)return null;f=s=>Math.hypot((s[1]-p[1])*110.5,(s[2]-p[2])*76)<=3}else if(w.startsWith('l:'))f=s=>s[4]===w.slice(2);else if(w.startsWith('r:'))f=s=>s[3]===w.slice(2);return IX.s.filter(f)}
// ---- vakken laden ----
const VK=new Map(),laad=k=>{if(!(k in IX.v))return Promise.resolve(null);if(!VK.has(k)){const p=fetch('d/'+k+'.json').then(r=>{if(!r.ok)throw new Error(r.status);return r.json()});p.catch(()=>VK.delete(k));VK.set(k,p)}return VK.get(k)};
const ZK=new Map();async function zoeker(k){if(ZK.has(k))return ZK.get(k);const v=(await Promise.all(T.rondom(k).map(laad))).filter(Boolean),z=T(v);if(ZK.size>5)ZK.delete(ZK.keys().next().value);ZK.set(k,z);return z}
const adem=()=>new Promise(r=>setTimeout(r,20));
// ---- zoeken ----
let lijst=[],nr=-1,sel=-1,bezig=false;const gezien=[];
async function verras(){if(bezig)return;bezig=true;const kn=$('gaan'),was=kn.textContent;kn.disabled=true;kn.textContent='Zoeken…';
 try{await ixKlaar;const S=punten();if(!S){$('uit').innerHTML='<h2>Kies een beginplaats</h2><p>Typ een dorp of halte en kies hem uit de lijst.</p>';$('plaats').focus();return false}
  const per=new Map();for(const s of S){if(!per.has(s[5]))per.set(s[5],[]);per.get(s[5]).push(s[6])}
  // willekeurige volgorde: eerst de vakken waar vooraf goede tochten van dit niveau zijn gevonden (rang.js), daarna de rest
  // voor T4 en T5 alleen gebieden waar zulke routes zijn
  const kan=k=>klim()||E.T<4||E.T>5||E.gl||E.vf||T.rondom(k).some(q=>IX.t[q]&&IX.t[q][E.T-4]);
  const goed=k=>{if(klim())return IX.k.includes(k)?1:0;const g=(IX.g[k]||[])[(E.dagen>4?5:0)+E.T-2]||0;return g>=60?2:g?1:0};
  const vol=[...per].filter(([k])=>kan(k)).map(([k,l])=>[goed(k)+Math.pow(Math.random(),1/Math.sqrt(l.length)),k]).sort((a,b)=>b[0]-a[0]).map(x=>x[1]),max=Math.min(vol.length,20);let best=null;const gedaan=[];
  for(let i=0;i<max;i++){if(i)kn.textContent=`Zoeken in gebied ${i+1}…`;const z=await zoeker(vol[i]);await adem();const r=z.zoek(E,per.get(vol[i]),max===1?1500:900);gedaan.push([z,per.get(vol[i])]);
   // bij een land of regio: minstens de helft van de hutten moet daar staan (een tocht mag wel de grens over)
   const w=waar(),hoort=h=>w[1]!==':'||z.P[h][w[0]]===w.slice(2),al=r.alle.filter(t=>t.hutten.filter(hoort).length*2>=t.hutten.length),t=T.kies(al,gezien);if(!t)continue;
   if(!best||t.score>best.t.score)best={t,n:al.length,klaar:r.klaar,P:z.P};if(best.t.score>=60||i>=9)break}
  if(!best){await geen(gedaan);return false}
  gezien.push(T.naam(best.t));if(gezien.length>20)gezien.shift();lijst=lijst.slice(0,nr+1);lijst.push(best);nr=lijst.length-1;toon();return true
 }catch(e){console.error(e);$('uit').innerHTML='<h2>Laden is niet gelukt</h2><p>Kijk of je internet hebt en probeer het nog eens.</p>';return false}
 finally{bezig=false;kn.disabled=false;kn.textContent=was}}
async function geen(gedaan){const vb=[],proef=[];const bij=(o,tx)=>proef.push([o,tx]);
 if(klim()){const g='FPA'.indexOf(E.graad);if(g)bij({graad:'FPA'[g-1]},'Makkelijkere toppen: graad '+GN['FPA'[g-1]]);if(g<2)bij({graad:'FPA'[g+1]},'Moeilijkere toppen: graad '+GN['FPA'[g+1]]);if(E.soort==='combi'&&E.toppen>1)bij({toppen:E.toppen-1},E.toppen===2?'1 top':`${E.toppen-1} toppen`);if(!E.biv)bij({biv:true},'Slapen in een bivak mag')}
 if(!berg()){if(E.rond)bij({rond:false},'Niet terug bij het startpunt');else if(E.bus<60)bij({bus:60},'Tot 60 minuten in de bus');
 if(E.T>2)bij(bijT(E.T-1,E.T),'Makkelijker: niveau T'+(E.T-1));if(E.T<(klim()?6:4))bij(bijT(E.T+1,E.T),'Zwaarder: niveau T'+(E.T+1));const ur=uren(E.T);if(E.min!==ur.min||E.max!==ur.max)bij(ur,`${ur.min} tot ${ur.max} uur lopen per dag, passend bij T${E.T}`);if(E.max<10)bij({max:E.max+1},`Tot ${E.max+1} uur lopen per dag`);if(E.min>2)bij({min:E.min-1},`Vanaf ${E.min-1} uur lopen per dag`);if(!E.gl)bij({gl:true},'Gletsjer mag');if(!E.vf)bij({vf:true},'Klettersteig mag')}if(E.dagen>(klim()?3:2))bij({dagen:E.dagen-1},`${E.dagen-1} dagen`);if(E.dagen<9)bij({dagen:E.dagen+1},`${E.dagen+1} dagen`);
 for(const [o,tx] of proef){await adem();if(gedaan.slice(0,3).some(([z,s])=>z.zoek({...E,...o},s,150).alle.length))vb.push([o,tx])}
 if(klim()&&E.bg)vb.push([{bg:0},'Zoek bij de Mont Blanc en in de Écrins']);if(!klim()&&E.waar!=='alles')vb.push([{waar:'alles'},'In de hele Alpen zoeken']);
 const u=$('uit');u.innerHTML=`<h2>Geen tocht gevonden</h2><p>Hier past niets bij al je eisen samen. ${vb.length?'Dit kun je proberen:':'Verander een paar eisen en probeer het opnieuw.'}</p><div class="tips">${vb.map((v,i)=>`<button type="button" data-i="${i}">${v[1]}</button>`).join('')}</div>`;
 u.querySelectorAll('.tips button').forEach(b=>b.onclick=()=>{zet(vb[b.dataset.i][0]);verras()});huidig=null;teken();profiel()}
$('f').onsubmit=async e=>{e.preventDefault();if(await verras()&&innerWidth<=800)$('rechts').scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})};
// ---- resultaat ----
let huidig=null,P={};
const moeil=d=>(d.T?'T'+d.T:'moeilijkheid onbekend')+(d.T&&d.onb/d.km>.3?' (deels onbekend)':'');
const code=t=>['@'+P[t.s].la+','+P[t.s].lo,...t.d.map((d,i)=>i===t.d.length-1?'~@'+P[t.e].la+','+P[t.e].lo:(i&&d.st.length===1?'':'~')+d.b)].join('|');
const rij=a=>a.length>1?a.slice(0,-1).join(', ')+' en '+a[a.length-1]:a[0];
const niveau=t=>{const top=Math.max(...t.d.map(d=>d.top?0:d.T)),op=T=>t.d.map((d,i)=>!d.top&&d.T===T?i+1:0).filter(Boolean),z=(T,a)=>`T${T} op dag ${rij(a)}`,b=op(top-1);return top?`${t.toppen.length?'Zwaarste looproutes':'Zwaarste stukken'}: ${z(top,op(top))}${top>3&&b.length?', '+z(top-1,b):''}.`:''};
// stukken van Camptocamp: link naar de beschrijving, want dit zijn geen gewone wandelpaden
const cc=d=>[...new Set(d.st.flatMap(s=>s.r.cc||[]))],G=['F','F+','PD-','PD','PD+','AD-','AD','AD+'],graad=d=>d.st.map(s=>s.r.al).filter(Boolean).sort((a,b)=>G.indexOf(b)-G.indexOf(a))[0];
const bronnen=d=>cc(d).length?`Paars op de kaart: route van Camptocamp${graad(d)&&!d.top?`, alpien niveau ${graad(d)}`:''}. `:'';
const bron=t=>{const l=t.d.map((d,i)=>[i+1,cc(d)]).filter(x=>x[1].length);return l.length?`<p class="klein" id="bron">Bron van de alpiene stukken: © bijdragers van Camptocamp (ODbL). Lees de beschrijving voor je gaat: ${l.map(([i,a])=>`dag ${i}: ${a.map((c,j)=>`<a target="_blank" rel="noopener" href="https://www.camptocamp.org/routes/${c}">route ${j+1}</a>`).join(', ')}`).join('; ')}.</p>`:''};
// waar zit een gletsjer of klettersteig, en wat heb je daar nodig?
const dagen=(t,k)=>t.d.map((d,i)=>d[k]?i+1:0).filter(Boolean);
const alpien=t=>{const g=dagen(t,'gl'),v=dagen(t,'vf'),tp=t.d.map((d,i)=>d.top?i+1:0).filter(Boolean),hg=[...t.toppen].sort((a,b)=>G.indexOf(b.g)-G.indexOf(a.g))[0],z=t.d.map((d,i)=>d.T===6&&!d.top?i+1:0).filter(Boolean),bv=t.hutten.map((h,i)=>P[h].bv?i+1:0).filter(Boolean);return tp.length||g.length||v.length||z.length||bv.length?`<div class="let" id="alpien">${tp.length?`<p><b>Top op dag ${rij(tp)}, tot graad ${hg.g}.</b> Dit is bergbeklimmen en geen wandelen. Ga alleen met ervaring en de juiste uitrusting, of met een gids.</p>`:''}${z.length?`<p><b>T6 op dag ${rij(z)}.</b> Klimmen in heel steil en los terrein. Alleen met alpiene ervaring of een gids.</p>`:''}${g.length?`<p><b>Gletsjer op dag ${rij(g)}.</b> Je hebt touw, gordel, stijgijzers en ervaring nodig, of een gids.</p>`:''}${v.length?`<p><b>Klettersteig op dag ${rij(v)}.</b> Je hebt een klettersteigset, gordel en helm nodig.</p>`:''}${bv.length?`<p><b>Bivak na dag ${rij(bv)}.</b> Daar is niemand en je krijgt er geen eten. Neem zelf eten, drinken en een slaapzak mee.</p>`:''}</div>`:''};
function toon(){const b=lijst[nr],t=b.t;P=b.P;huidig=t;sel=-1;const naam={rond:'Rondje',hoef:'Hoefijzer',lijn:'Van A naar B'}[t.vorm],tel=k=>{const c={};for(const h of t.hutten)c[P[h][k]]=(c[P[h][k]]||0)+1;return Object.keys(c).sort((a,b)=>c[b]-c[a])},w=waar(),[l0,...ld]=w.startsWith('l:')?[w.slice(2),...tel('l').filter(l=>l!==w.slice(2))]:tel('l'),r0=w.startsWith('r:')?w.slice(2):tel('r').find(r=>t.hutten.some(h=>P[h].r===r&&P[h].l===l0)),gebied=[r0,LAND[l0]].filter((x,i,a)=>x&&a.indexOf(x)===i).join(', ')+(ld.length?', deels in '+ld.map(l=>LAND[l]||P[t.hutten.find(h=>P[h].l===l)].r).join(' en '):''),park=P[t.s].k==='p';
 const terug=t.s===t.e?`<p>Je begint en eindigt bij ${esc(P[t.s].n)}.${park?' Dit is een parkeerplaats: reken op de auto.':''}</p>`:
  `<div class="let"><p><b>Terug met de bus of trein: ongeveer ${t.bus} minuten</b>, van ${esc(P[t.e].n)} naar ${esc(P[t.s].n)}. ${t.recht?'Er is een rechtstreekse lijn volgens OpenStreetMap.':'Waarschijnlijk moet je overstappen.'} De tijd is een schatting; kijk hem nog na in de <a target="_blank" rel="noopener" href="https://www.google.com/maps/dir/?api=1&travelmode=transit&origin=${P[t.e].la},${P[t.e].lo}&destination=${P[t.s].la},${P[t.s].lo}">reisplanner</a>.</p><p>Met de auto? Zet hem bij ${esc(P[t.e].n)} en neem de eerste ochtend de bus naar het begin.</p></div>`;
 const nT=t.toppen.length,tops=nT===1?'1 top':nT+' toppen',titel=t.soort==='berg'?`${tops} vanuit ${P[t.hutten[0]].n}`:`${naam} van ${t.d.length} dagen${nT?' met '+tops:''}`;
 const q=t.hutten.some(h=>P[h].q);
 $('uit').innerHTML=`<div class="kop"><div><h2>${esc(titel)}</h2><p class="klein">${esc(gebied)}. ${b.n===1?'De enige tocht hier die aan je eisen voldoet':`Eén van de ${b.klaar?'':'minstens '}${b.n} tochten hier die aan je eisen voldoen`}</p></div><button type="button" class="tk" id="terug" ${nr?'':'disabled'}>Vorige</button></div>
 <p class="cijf"><span>${km(t.km)} km</span><span>${uur(t.t)} uur lopen</span><span>${getal(t.up)} m omhoog</span><span>hoogste punt ${getal(t.top)} m</span><span>${nT?'toppen tot graad '+[...t.toppen].sort((a,b)=>G.indexOf(b.g)-G.indexOf(a.g))[0].g:t.T?'tot T'+t.T:'moeilijkheid onbekend'}</span></p>
 <p>${niveau(t)} ${t.dal>=.3?`In totaal loop je ${km(t.dal)} km door een dorp of het dal, vooral aan het begin en eind.`:'Je loopt bijna nergens door een dorp of het dal.'}</p>${alpien(t)}${terug}
 <ol>${t.d.map((d,i)=>{const van=i?t.d[i-1].b:t.s,h=P[d.b],via=d.st.slice(0,-1).map(s=>P[s.n].n),x=[d.gl&&'gletsjer',d.vf&&'klettersteig'].filter(Boolean);
  return `<li><button type="button" data-i="${i}"><i>${i+1}</i><b>${d.top?(d.b===van?`${esc(d.top.n)} en terug naar ${esc(h.n)}`:`Over ${esc(d.top.n)} naar ${esc(h.n)}`):`${esc(P[van].n)} naar ${esc(h.n)}`}</b><span>${uur(d.t)} uur, ${km(d.km)} km, ↑ ${getal(d.up)} m, ↓ ${getal(d.dn)} m, ${d.top?`top ${getal(d.top.e)} m, graad ${d.top.g}`:moeil(d)}${x.length?', '+x.join(', '):''}</span><span class="klein">${via.length?'Langs '+esc(via.join(' en '))+'. ':''}${bronnen(d)}${i<t.d.length-1?[h.bv?'Bivak of onbemande hut: neem eten en een slaapzak mee en kijk na of hij open is.':'',h.q?'Slapen nog niet nagekeken.':'',h.o?'Open '+esc(h.o)+'.':'Openingstijd onbekend.',h.t?'Slapen alleen op aanvraag.':'',h.p?'Nacht '+esc(h.p)+'.':''].filter(Boolean).join(' '):''}</span></button></li>`}).join('')}</ol>
 ${q?'<p class="klein">Bij "slapen nog niet nagekeken" staat de hut als berghut in OpenStreetMap, maar hebben wij nog niet gekeken of je er echt kunt slapen.</p>':''}
 ${bron(t)}${t.d.some(d=>cc(d).length)?'<p class="klein">Deze tocht kun je nog niet openen op de huttenkaart, want die kent de routes van Camptocamp nog niet.</p>':`<p><a target="_blank" rel="noopener" href="https://markkronenberg11-jpg.github.io/huttenkaart-alpen/#tocht=${encodeURIComponent(code(t))}">Open deze tocht op de huttenkaart</a></p>`}
 <p class="klein">Looptijden zijn berekend, zonder pauzes. Op de huttenkaart kan een stuk iets anders lopen, omdat die het opnieuw uitrekent. Controleer de tocht altijd met een actuele kaart, het weer en de hut.</p>`;
 $('terug').onclick=()=>{if(nr){nr--;toon()}};
 $('uit').querySelectorAll('ol button').forEach(b=>b.onclick=()=>kiesDag(+b.dataset.i));teken();pas(t.d);profiel()}
function kiesDag(i){sel=sel===i?-1:i;$('uit').querySelectorAll('ol button').forEach((q,j)=>q.classList.toggle('aan',j===sel));teken();pas(sel<0?huidig.d:[huidig.d[sel]]);profiel()}
// ---- kaart ----
// alle routes van Camptocamp als paarse lijnen, alleen bij Combinatie en Bergbeklimmen; pas laden als het nodig is
let c2cData=null;
const ontc=a=>{let y=0,x=0;const o=[];for(let i=0;i<a.length;i+=2){y+=a[i];x+=a[i+1];o.push([x/1e5,y/1e5])}return o};
async function c2cLaag(){if(!kaartKlaar)return;const aan=klim();for(const l of ['cc-lijn','cc-naam'])map.setLayoutProperty(l,'visibility',aan?'visible':'none');
 if(aan&&!c2cData){c2cData=fetch('d/camptocamp.json').then(r=>r.json()).then(d=>map.getSource('cc').setData(FC(d.map(([i,n,g,e,l])=>({type:'Feature',properties:{i,n,g,e},geometry:{type:'MultiLineString',coordinates:l.map(ontc)}}))))).catch(()=>{c2cData=null})}}
$('c2c').querySelectorAll('button').forEach(b=>b.onclick=()=>{const [w,s,o,n]=b.dataset.b.split(',').map(Number);map.fitBounds([[w,s],[o,n]],{padding:20});if(innerWidth<=800)$('rechts').scrollIntoView()});
const map=new maplibregl.Map({container:'kaart',style,bounds:[[5.6,43.9],[16.2,48.1]],fitBoundsOptions:{padding:10},minZoom:5,maxZoom:16.5,dragRotate:false,pitchWithRotate:false,attributionControl:{compact:true,customAttribution:'© OpenStreetMap-bijdragers'}});
map.touchZoomRotate.disableRotation();map.addControl(new maplibregl.NavigationControl({showCompass:false}),'top-right');
const FC=f=>({type:'FeatureCollection',features:f}),pt=([la,lo])=>[lo,la],punten2=d=>d.st.flatMap(s=>s.om?[...s.r.L].reverse():s.r.L);let kaartKlaar=false,merk=[];
map.on('load',()=>{const c=document.createElement('canvas');c.width=c.height=40;const g=c.getContext('2d');g.beginPath();g.moveTo(5,35);g.lineTo(5,18);g.lineTo(20,5);g.lineTo(35,18);g.lineTo(35,35);g.closePath();g.fillStyle='#1b1f22';g.strokeStyle='#fff';g.lineWidth=5;g.stroke();g.fill();map.addImage('wt-hut',g.getImageData(0,0,40,40),{pixelRatio:2});
 g.clearRect(0,0,40,40);g.beginPath();g.moveTo(3,36);g.lineTo(20,5);g.lineTo(37,36);g.closePath();g.fillStyle='#7b2cbf';g.stroke();g.fill();map.addImage('wt-top',g.getImageData(0,0,40,40),{pixelRatio:2});
 map.addSource('wt-l',{type:'geojson',data:FC([])});map.addSource('wt-p',{type:'geojson',data:FC([])});
 map.addSource('cc',{type:'geojson',data:FC([]),attribution:'© <a href="https://www.camptocamp.org">Camptocamp</a> (ODbL)'});map.addSource('wt-cc',{type:'geojson',data:FC([])});
 map.addLayer({id:'cc-lijn',type:'line',source:'cc',minzoom:7,layout:{'line-join':'round','line-cap':'round'},paint:{'line-color':'#7b2cbf','line-width':['interpolate',['linear'],['zoom'],8,1.2,12,2.4,15,4],'line-opacity':.75}});
 map.addLayer({id:'cc-naam',type:'symbol',source:'cc',minzoom:11.5,layout:{'symbol-placement':'line','text-field':['get','g'],'text-font':['Noto Sans Bold'],'text-size':12},paint:{'text-color':'#7b2cbf','text-halo-color':'#fff','text-halo-width':2}});
 map.on('click','cc-lijn',e=>{if(map.queryRenderedFeatures(e.point,{layers:['wt-lijn']}).length)return;const q=e.features[0].properties;new maplibregl.Popup({maxWidth:'280px'}).setLngLat(e.lngLat).setHTML(`<b>${esc(q.n)}</b><br>${/^T/.test(q.g)?'Wandelniveau':'Alpiene graad'} ${esc(q.g)}${q.e?`, hoogste punt ${getal(q.e)} m`:''}<br><a target="_blank" rel="noopener" href="https://www.camptocamp.org/routes/${+q.i}">Lees de beschrijving op Camptocamp</a>`).addTo(map)});
 for(const l of ['cc-lijn','wt-lijn']){map.on('mouseenter',l,()=>map.getCanvas().style.cursor='pointer');map.on('mouseleave',l,()=>map.getCanvas().style.cursor='')}
 const op=['case',['==',['get','u'],1],.3,1],lay={'line-join':'round','line-cap':'round'};
 map.addLayer({id:'wt-rand',type:'line',source:'wt-l',layout:lay,paint:{'line-color':'#fff','line-width':8,'line-opacity':op}});map.addLayer({id:'wt-lijn',type:'line',source:'wt-l',layout:lay,paint:{'line-color':['get','k'],'line-width':4.5,'line-opacity':op}});
 map.addLayer({id:'wt-cc',type:'line',source:'wt-cc',layout:lay,paint:{'line-color':'#7b2cbf','line-width':4.5,'line-opacity':op}});
 map.addLayer({id:'wt-dal',type:'circle',source:'wt-p',filter:['==',['get','s'],'dal'],paint:{'circle-radius':7,'circle-color':'#fff','circle-stroke-color':'#1b1f22','circle-stroke-width':4}});
 map.addLayer({id:'wt-naam',type:'symbol',source:'wt-p',layout:{'icon-image':['case',['==',['get','s'],'hut'],'wt-hut',['==',['get','s'],'top'],'wt-top',''],'icon-allow-overlap':true,'text-field':['get','n'],'text-font':['Noto Sans Bold'],'text-size':14,'text-variable-anchor':['left','right','top','bottom'],'text-radial-offset':1,'text-justify':'auto','text-max-width':12,'text-optional':true},paint:{'text-color':'#1b1f22','text-halo-color':'#fff','text-halo-width':2}});
 map.on('click','wt-lijn',e=>kiesDag(e.features[0].properties.i));kaartKlaar=true;c2cLaag();teken()});
function teken(){if(!kaartKlaar)return;merk.forEach(m=>m.remove());merk=[];const t=huidig;if(!t){map.getSource('wt-l').setData(FC([]));map.getSource('wt-cc').setData(FC([]));map.getSource('wt-p').setData(FC([]));return}
 map.getSource('wt-l').setData(FC(t.d.map((d,i)=>({type:'Feature',properties:{i,k:i%2?'#1d4e89':'#c8261e',u:sel>=0&&sel!==i?1:0},geometry:{type:'LineString',coordinates:punten2(d).map(pt)}}))));
 // de stukken van Camptocamp in deze tocht paars over de daglijn heen
 map.getSource('wt-cc').setData(FC(t.d.flatMap((d,i)=>d.st.flatMap(s=>(s.r.cl||[]).map(l=>({type:'Feature',properties:{u:sel>=0&&sel!==i?1:0},geometry:{type:'LineString',coordinates:ontc(l)}}))))));
 const f=(i,n,s)=>({type:'Feature',properties:{n,s},geometry:{type:'Point',coordinates:[P[i].lo,P[i].la]}});
 map.getSource('wt-p').setData(FC([...(t.s===t.e?[f(t.s,'Begin en eind: '+P[t.s].n,'dal')]:[f(t.s,'Begin: '+P[t.s].n,'dal'),f(t.e,'Eind: '+P[t.e].n,'dal')]),...[...new Set(t.hutten)].map(i=>f(i,P[i].n,'hut')),...t.toppen.map(x=>({type:'Feature',properties:{n:`${x.n} (${x.g})`,s:'top'},geometry:{type:'Point',coordinates:[x.p[1],x.p[0]]}}))]));
 t.d.forEach((d,i)=>{const p=punten2(d),e=document.createElement('div');e.className='nr';e.textContent=i+1;e.style.background=i%2?'#1d4e89':'#c8261e';e.style.opacity=sel>=0&&sel!==i?.4:1;e.onclick=ev=>{ev.stopPropagation();kiesDag(i)};merk.push(new maplibregl.Marker({element:e}).setLngLat(pt(p[p.length>>(d.top?2:1)])).addTo(map))})}
function pas(ds){const b=new maplibregl.LngLatBounds();ds.forEach(d=>punten2(d).forEach(p=>b.extend(pt(p))));const w=map.getContainer().clientWidth;map.fitBounds(b,{padding:Math.min(70,w/7),maxZoom:14,duration:matchMedia('(prefers-reduced-motion:reduce)').matches?0:700})}
// ---- hoogteprofiel ----
function profiel(){const g=$('prof').firstElementChild;if(!huidig){g.innerHTML='';return}const t=huidig,w=g.clientWidth,l=46,p=[];let x=0;const gr=[0];
 t.d.forEach((d,i)=>{for(const s of d.st){const e=s.om?[...s.r.H].reverse():s.r.H;e.forEach((v,j)=>p.push([x+s.r.km*j/(e.length-1),v,i]));x+=s.r.km}gr.push(x)});
 const a=Math.floor(Math.min(...p.map(q=>q[1]))/500)*500,b=Math.ceil((Math.max(...p.map(q=>q[1]))+1)/500)*500,X=v=>l+(w-l-6)*v/x,Y=v=>92-(v-a)/(b-a)*82;let o='';
 for(const v of [a,(a+b)/2,b])o+=`<path d="M${l} ${Y(v)}H${w}" stroke="var(--line)"/><text x="${l-6}" y="${Math.max(11,Y(v)+4)}" text-anchor="end">${getal(v)}</text>`;
 t.d.forEach((d,i)=>{const s=p.filter(k=>k[2]===i).map(k=>X(k[0]).toFixed(1)+' '+Y(k[1]).toFixed(1)).join('L'),k=i%2?'--dag2':'--dag';o+=`<g opacity="${sel>=0&&sel!==i?.3:1}"><path d="M${X(gr[i])} 92L${s}L${X(gr[i+1])} 92z" fill="var(${k})" opacity=".22"/><path d="M${s}" fill="none" stroke="var(${k})" stroke-width="2"/><text x="${(X(gr[i])+X(gr[i+1]))/2}" y="110" text-anchor="middle">${w<600?i+1:'dag '+(i+1)}</text></g>`});g.innerHTML=o}
const maat=new ResizeObserver(profiel);maat.observe($('prof'));
window.__tocht={get huidig(){return huidig},get E(){return E},zet,verras,map};
vul();verras();
}
