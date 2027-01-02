// Schets "jouw huttentocht" (issue #70): een paar vragen in gewone taal, en dan één kant-en-klare tocht met twee alternatieven.
// Zoekt met dezelfde zoeker en gegevens als ../willekeurige-tocht/.
{
const $=i=>document.getElementById(i),T=Tochtzoeker,D='../willekeurige-tocht/d/',R='../../',esc=s=>String(s).replace(/[&<>"']/g,c=>'&#'+c.charCodeAt(0)+';');
const url=u=>/^https?:\/\//i.test(u||'')?esc(u):'',getal=n=>Math.round(n).toLocaleString('nl-NL'),km=n=>n.toFixed(1).replace('.',','),uur=t=>{const m=Math.round(t*4)*15;return (m/60|0)+':'+String(m%60).padStart(2,'0')+' uur'},rij=a=>a.length>1?a.slice(0,-1).join(', ')+' en '+a[a.length-1]:a[0];
const LAND={AT:'Oostenrijk',CH:'Zwitserland',IT:'Italië',FR:'Frankrijk',DE:'Duitsland',SI:'Slovenië',LI:'Liechtenstein'},MND=['','januari','februari','maart','april','mei','juni','juli','augustus','september','oktober','november','december'];
// zwaarte in gewone woorden, met het niveau van zoek.js eronder
const ZW={2:['Rustig aan','Mijn eerste huttentocht, of gewoon relaxed. Goede bergpaden en korte dagen.'],3:['Stevig wandelen','Ik wandel vaker in de bergen. Smalle, steile paden en zo’n 4 tot 6 uur per dag.'],4:['Zwaar en avontuurlijk','Ik heb ervaring en geen hoogtevrees. Lange dagen en soms mijn handen nodig.'],5:['Alpien','Ik heb veel ervaring met klauteren, gletsjers en klettersteigen, en de uitrusting die erbij hoort.']};
const PAD={0:'moeilijkheid van het pad onbekend',1:'makkelijk pad',2:'goed bergpad',3:'smal en steil pad',4:'af en toe handen nodig',5:'klauteren',6:'heel moeilijk klauterterrein'};
$('dg').innerHTML=[2,3,4,5,6,7,8].map(n=>`<label><input type="radio" name="dagen" value="${n}" id="d${n}"><span>${n}</span></label>`).join('');
$('zw').innerHTML=Object.entries(ZW).map(([k,[a,b]])=>`<label><input type="radio" name="zw" value="${k}" id="z${k}"><span><b>${a}</b><small>${b}</small></span></label>`).join('');
// ---- wensen ----
let W={dagen:4,waar:'alles',mnd:0,zw:3,reis:'auto',max:0,T:0,gl:false,vf:false,biv:false};
try{const o=JSON.parse(localStorage.getItem('tom-1')||'{}');for(const k in W)if(typeof o[k]===typeof W[k])W[k]=o[k]}catch(e){}
function vul(){$('d'+W.dagen).checked=$('z'+W.zw).checked=$('r-'+W.reis).checked=true;for(const k of ['waar','mnd','max','T'])$(k).value=W[k];for(const k of ['gl','vf','biv'])$(k).checked=W[k];if(W.max||W.T||W.gl||W.vf||W.biv)$('det').open=true}
function zet(o){if(o.zw&&o.zw!==W.zw)o={gl:o.zw>4,vf:o.zw>4,T:0,...o};Object.assign(W,o);vul();try{localStorage.setItem('tom-1',JSON.stringify(W))}catch(e){}}
$('f').addEventListener('change',e=>{const t=e.target,k=t.name||t.id;zet({[k]:t.type==='checkbox'?t.checked:k==='waar'||k==='reis'?t.value:+t.value})});
const niv=w=>w.T||w.zw,eisen=w=>{const n=T.niveau(niv(w)),max=w.max||n.max;return {...T.standaard,dagen:w.dagen,rond:w.reis==='auto'&&!w.los,bus:w.reis==='ov'?60:45,T:niv(w),min:Math.min(n.min,max-1),max,gl:w.gl,vf:w.vf,biv:w.biv}};
// ---- gegevens ----
const haal=u=>fetch(u).then(r=>{if(!r.ok)throw new Error(u+' '+r.status);return r.json()});
let IX,H={},PR={},EST;
const ixKlaar=haal(D+'index.json').then(x=>{IX=x;const per={};for(const s of x.s)(per[s[4]]=per[s[4]]||new Set()).add(s[3]);
 $('waar').innerHTML='<option value="alles">Maakt niet uit</option>'+['AT','CH','IT','FR'].map(l=>{const r=[...per[l]].filter(r=>r!==LAND[l]).sort();return `<optgroup label="${LAND[l]}"><option value="l:${l}">Heel ${LAND[l]}</option>${r.map(r=>`<option value="r:${esc(r)}">${esc(r)}</option>`).join('')}</optgroup>`}).join('');
 if(![...$('waar').options].some(o=>o.value===W.waar))W.waar='alles';vul()});
const hutKlaar=Promise.all([haal(R+'huts.json'),haal(R+'info.json'),haal(R+'prices.json'),haal(R+'est.json')]).then(([h,f,p,e])=>{for(const x of h){const q=f[x.i];if(q){for(const k of ['w','img','ic','iu'])if(k in q)x[k]=q[k];x.nf=q}H[x.i]=x}PR=p;EST=e});
ixKlaar.catch(()=>{});hutKlaar.catch(()=>{});
// is de hut in die maand open? 1 = ja, 0 = nee, null = weten we niet
function open(o,m){if(!o||!m)return null;if(o==='hele jaar')return 1;if(o==='gesloten')return 0;let r=null;for(const q of o.matchAll(/([a-z]+) tot en met ([a-z]+)/g)){const a=MND.indexOf(q[1]),b=MND.indexOf(q[2]);if(a<1||b<1)return null;r=r||(a<=b?m>=a&&m<=b:m>=a||m<=b?1:0)?1:0}return r}
const VK=new Map(),laad=k=>{if(!(k in IX.v))return Promise.resolve(null);if(!VK.has(k)){const p=haal(D+k+'.json');p.catch(()=>VK.delete(k));VK.set(k,p)}return VK.get(k)};
const ZK=new Map();async function zoeker(k){let z=ZK.get(k);if(!z){z=T((await Promise.all(T.rondom(k).map(laad))).filter(Boolean));if(ZK.size>7)ZK.delete(ZK.keys().next().value);ZK.set(k,z)}return z}
const adem=()=>new Promise(r=>setTimeout(r,15));
// ---- zoeken ----
const naamWaar=w=>w==='alles'?'de Alpen':w[0]==='l'?LAND[w.slice(2)]:w.slice(2);
// hoe goed past een tocht? de score van zoek.js, plus wat telt als je hem echt wilt lopen
function pas(t,P,w){let s=t.score;const n=t.hutten.length;for(const i of t.hutten){const p=P[i],h=H[i]||{};s+=((h.img!==undefined?5:0)+(h.w||h.bk||h.ph?4:-8)-(p.q?4:0)+(w.mnd&&open(p.o,w.mnd)===1?4:0))/n}
 if(niv(w)<3)for(const d of t.d)s-=Math.max(0,d.up-800)/60+Math.max(0,d.dn-900)/60;s-=12*t.onb;if(w.reis==='auto'&&P[t.s].k!=='p')s-=15;return s}
async function zoek(w,aantal,ms,los){const E=eisen(w),per=new Map();for(const s of IX.s){if(w.waar[0]==='l'&&w.waar[1]===':'&&s[4]!==w.waar.slice(2)||w.waar[0]==='r'&&s[3]!==w.waar.slice(2))continue;if(!LAND[s[4]])continue;if(!per.has(s[5]))per.set(s[5],[]);per.get(s[5]).push(s[6])}
 const g=k=>(IX.g[k]||[])[(E.dagen>4?5:0)+E.T-2]||0,vak=[...per.keys()].map(k=>[los?(g(k)?1:0)+Math.random():g(k)+Math.random()*15,k]).sort((a,b)=>b[0]-a[0]).slice(0,aantal).map(x=>x[1]),uit=new Map();
 for(const k of vak){const z=await zoeker(k),P=z.P;await adem();for(const i in P){const p=P[i];if(p.e&&p.s0===undefined)p.s0=p.s||0;if(p.s0!==undefined)p.s=p.s0&&p.o!=='gesloten'&&!(w.mnd&&open(p.o,w.mnd)===0)?1:0}
  const st=per.get(k).filter(i=>P[i]&&(w.reis==='auto'||P[i].k==='b'));if(!st.length)continue;
  for(const t of z.zoek(E,st,ms).alle.slice(0,60)){if(w.reis==='ov'&&P[t.e].k!=='b')continue;const c=w.waar[1]===':'?w.waar[0]:0;if(c&&t.hutten.filter(h=>P[h][c]===w.waar.slice(2)).length*2<t.hutten.length)continue;
   const q=T.naam(t),f=pas(t,P,w);if(!uit.has(q)||uit.get(q).f<f)uit.set(q,{t,P,f,w})}await adem()}
 return [...uit.values()].sort((a,b)=>b.f-a.f)}
// de beste, en twee die echt anders zijn
const lijkt=(a,b)=>a.t.hutten.filter(h=>b.t.hutten.includes(h)).length/Math.min(a.t.hutten.length,b.t.hutten.length);
function drie(l,oud){let p=l.filter(x=>!oud.has(sl(x.t)));if(!p.length)p=l;const k=p.slice(0,1);for(const grens of [.01,.34,.67,1])for(const x of p){if(k.length>2)break;if(!k.includes(x)&&x.f>p[0].f-30&&k.every(y=>lijkt(x,y)<grens))k.push(x)}return k}
const gezien=new Set();// dezelfde hutten andersom is dezelfde tocht
const sl=t=>[...t.hutten].sort().join();let keus=[],nu=0,mis='',rand=false,eerder=[];
// verras me: een willekeurige tocht uit alles wat goed past, liefst een die je nog niet zag
function gok(l){const g=l.filter(x=>x.f>l[0].f-25),nw=g.filter(x=>!gezien.has(sl(x.t))),a=nw.length?nw:g.filter(x=>!keus[0]||sl(x.t)!==sl(keus[0].t)),p=a.length?a:g;return [p[Math.random()*p.length|0]]}
async function maak(nieuw,gk=false){const was=rand&&gk&&keus.length?{k:keus[0],mis}:null;rand=gk;if(!was)eerder=[];$('laden').hidden=false;$('lt').textContent='We vergelijken tochten in '+naamWaar(W.waar)+'.';mis='';if(!nieuw&&!was)gezien.clear();
 try{await Promise.all([ixKlaar,hutKlaar]);await adem();let l=await zoek(W,gk?4:7,400,gk);
  if(!l.length||gk&&!l.some(x=>x.f>l[0].f-25&&!gezien.has(sl(x.t)))){const m=await zoek(W,12,200,gk);if(m.length)l=m}
  if(!l.length){ // past niets? laat dan één wens los, en zeg eerlijk welke
   const n=niv(W),p=[];if(W.reis==='auto')p.push([{los:true},`Een tocht die weer bij je auto eindigt, lukt hier niet. Bij deze tocht ga je aan het eind met de bus terug.`]);
   for(const d of [W.dagen-1,W.dagen+1])if(d>1&&d<9)p.push([{dagen:d},`Een tocht van ${W.dagen} dagen lukt hier niet. Deze duurt ${d} dagen.`]);
   if(W.max)p.push([{max:0},`Met hoogstens ${W.max} uur lopen per dag lukt het hier niet. Bij deze tocht zijn de dagen langer.`]);
   if(W.mnd)p.push([{mnd:0},`In ${MND[W.mnd]} zijn hier te weinig hutten open. Deze tocht kan in een andere maand.`]);
   if(n>2)p.push([{zw:Math.min(5,n-1),T:n-1},`Zo zwaar als je wilt, lukt hier niet. Deze tocht is een stap makkelijker.`]);
   if(W.waar!=='alles')p.push([{waar:'alles'},`In ${naamWaar(W.waar)} vonden we niets dat past. Deze tocht ligt ergens anders in de Alpen.`]);
   for(const [o,tx] of p){$('lt').textContent='Precies jouw wensen lukt niet. We zoeken wat er het dichtst bij komt.';l=await zoek({...W,...o},4,250,gk);if(l.length){mis=tx;break}}}
  if(!l.length){keus=[];toonLeeg()}else{if(was)eerder.push(was);keus=gk?gok(l):drie(l,gezien);keus.forEach(k=>gezien.add(sl(k.t)));nu=0;scherm(true);toon();scrollTo(0,0)}
  if(location.hash!=='#tocht')history.pushState(null,'','#tocht');
 }catch(e){console.error(e);scherm(true);keus=[];$('tekst').innerHTML='<div class="balk v"><button type="button" class="tk" id="terug">Terug naar de vragen</button></div><h2 class="v">Laden is niet gelukt</h2><p class="v">Kijk of je internet hebt en probeer het nog eens.</p>';$('terug').onclick=terug}
 finally{$('laden').hidden=true}}
function scherm(a){$('vragen').hidden=a;$('antwoord').hidden=!a;if(a)kaartKlaar()}
const terug=()=>{if(location.hash)history.back();else scherm(false)};
addEventListener('popstate',()=>{const a=location.hash==='#tocht'&&keus.length>0;scherm(a);if(!a)scrollTo(0,0)});
$('verras').onclick=()=>maak(false,true);
$('f').onsubmit=e=>{e.preventDefault();maak()};
function toonLeeg(){scherm(true);$('tekst').innerHTML='<div class="balk v"><button type="button" class="tk" id="terug">Aanpassen</button></div><h1 class="v">Dit lukt niet</h1><p class="v">We vonden geen tocht die hierop lijkt, ook niet als we één wens loslaten. Kies een ander gebied of een ander niveau.</p>';$('terug').onclick=terug;teken();profiel()}
// ---- de tocht ----
// korte namen: geen dubbele naam in twee talen, en bij een naamloze parkeerplaats de eerste hut
const kaal=n=>n.split(' - ')[0],plek=n=>{const k=kaal(n).replace(/^(Parkeerplaats|Parkplatz|Parcheggio)( bij)?:? */i,'');return k||'de parkeerplaats'},kop=(i,h,P)=>{const k=plek(P[i].n).split(',')[0];return k==='de parkeerplaats'?'de parkeerplaats onder '+kaal(P[h].n):k},begin=(t,P)=>kop(t.s,t.hutten[0],P);
const streek=(t,P)=>{const c={};for(const h of t.hutten)c[P[h].r]=(c[P[h].r]||0)+1;const r=Object.keys(c).sort((a,b)=>c[b]-c[a])[0],l=LAND[P[t.hutten.find(h=>P[h].r===r)].l];return r===l?l:r+', '+l};
const titel=(t,P)=>t.s===t.e?`Rondje vanuit ${begin(t,P)}`:`Van ${begin(t,P)} naar ${kop(t.e,t.hutten[t.hutten.length-1],P)}`;
// in een paar woorden: waarin verschilt dit van de eerste keus?
function anders(k,a){const d=k.t.t/k.t.d.length-a.t.t/a.t.d.length;if(k.t.T&&a.t.T&&k.t.T<a.t.T)return 'Makkelijker pad';if(d<-.5)return 'Kortere dagen';if(k.t.top-a.t.top>250)return 'Hoger in de bergen';if(streek(k.t,k.P)!==streek(a.t,a.P))return 'Andere streek';if(d>.5)return 'Langere dagen';return ''}
const nachten=(t,P)=>{let a=0,b=0,n=0;for(const i of t.hutten){if(P[i].bv)continue;const e=(EST.r[P[i].r]||{}).hp||(EST.c[P[i].l]||{}).hp;if(!e)return null;a+=e[0];b+=e[1];n++}return n?[Math.round(a/10)*10,Math.round(b/10)*10,n]:null};
function opletten(d){const o=[];if(d.t>=7)o.push('Lange dag: vertrek vroeg.');if(d.up>=1000)o.push(`Veel klimmen: ${getal(d.up)} m omhoog.`);if(d.dn>=1000)o.push(`Lange afdaling van ${getal(d.dn)} m, neem wandelstokken mee.`);if(d.T===4)o.push('Op sommige stukken heb je je handen nodig. Niet doen bij hoogtevrees.');if(d.T>4)o.push('Klauteren in steil terrein. Alleen met ervaring.');if(d.gl)o.push('Je steekt een gletsjer over: touw, gordel, stijgijzers en ervaring nodig, of een gids.');if(d.vf)o.push('Klettersteig: set, gordel en helm nodig.');if(d.onb/d.km>.3)o.push('Van een deel van het pad is niet bekend hoe moeilijk het is.');return o}
const foto=(h,kl)=>`<img ${kl||''} loading="lazy" alt="${esc(h.n)}" src="${R}img/${encodeURIComponent(h.i)}${h.img===2?'.webp':'.jpg'}">`,fotoBron=h=>`<p class="bron">Foto: <a target="_blank" rel="noopener" href="${url(h.iu)}">${esc(h.ic||'Wikimedia Commons')}</a></p>`;
function hutBlok(i,P){const p=P[i],h=H[i]||{i,n:p.n},f=h.nf||{},o=W.mnd?open(p.o,W.mnd):null,r=[];
 if(p.bv)r.push('Onbemand: neem zelf eten, drinken en een slaapzak mee.');
 r.push(p.o?`${o===1?`Open in ${MND[W.mnd]} (${esc(p.o)})`:'Open: '+esc(p.o)}.`:'Kijk zelf na of de hut dan open is.');if(p.p)r.push('Slapen: '+esc(p.p)+' per nacht.');if(f.hp)r.push('Met avondeten en ontbijt: '+esc(f.hp)+'.');if(p.q)r.push('Vraag na of je er kunt slapen.');
 const k=[];if(url(h.bk))k.push(`<a class="tk" target="_blank" rel="noopener" href="${url(h.bk)}">Reserveren</a>`);if(url(h.w))k.push(`<a class="tk" target="_blank" rel="noopener" href="${url(h.w)}">Website</a>`);if(h.ph&&!url(h.bk))k.push(`<a class="tk" href="tel:${esc(h.ph.split(/[;,]/)[0].replace(/[^+\d]/g,''))}">Bellen</a>`);if(PR[i]&&url(PR[i].u)&&PR[i].u!==h.w)k.push(`<a class="tk" target="_blank" rel="noopener" href="${url(PR[i].u)}">Prijzen</a>`);
 const im=h.img!==undefined;return `<div class="hut${im?'':' zonder'}">${im?`<div>${foto(h)}${fotoBron(h)}</div>`:''}<div><b>Slapen: ${esc(kaal(p.n))}</b><p class="klein">${p.e?getal(p.e)+' m hoog. ':''}${r.join(' ')}</p>${k.length?`<div class="knop" style="margin-top:8px">${k.join('')}</div>`:'<p class="klein">We hebben nog geen website of telefoonnummer van deze hut.</p>'}</div></div>`}
function wensen(t,P,w){const l=[],g=t.t/t.d.length,ja=(x,o)=>l.push([o!==false,x]);ja(`${t.d.length} dagen`,t.d.length===W.dagen);if(W.waar!=='alles')ja('In '+streek(t,P),w.waar===W.waar);
 ja(`${ZW[Math.min(5,Math.max(2,niv(w)))][0]}: zo'n ${Math.round(g*2)/2} uur lopen per dag, zwaarste stuk is ${PAD[t.T]}${t.T?` (T${t.T})`:''}`.replace('.5',',5'),niv(w)===niv(W)&&w.max===W.max);
 ja(t.s===t.e?(W.reis==='auto'?'Je eindigt weer bij je auto':'Je begint en eindigt bij dezelfde halte'):W.reis==='ov'?'Begin en eind bij een halte':`Het eind is ongeveer ${t.bus} minuten met de bus van je auto`,W.reis==='ov'||t.s===t.e);
 if(W.mnd){const q=t.hutten.map(h=>open(P[h].o,W.mnd)),n=q.filter(x=>x===1).length;ja(n===q.length?`Alle hutten zijn open in ${MND[W.mnd]}`:n?`Van ${n} van de ${q.length} hutten weten we dat ze open zijn in ${MND[W.mnd]}, de rest moet je nakijken`:`Kijk nog na of de hutten open zijn in ${MND[W.mnd]}`,n===q.length)}
 return `<ul class="past">${l.map(([o,x])=>`<li${o?'':' class="nee"'}>${esc(x)}</li>`).join('')}</ul>`}
let dag=-1;
function toon(){const {t,P,w}=keus[nu],ph=t.hutten.map(i=>H[i]).filter(h=>h&&h.img!==undefined).sort((a,b)=>b.e-a.e)[0],pr=nachten(t,P),a=P[t.s],b=P[t.e],gm=(o,d,m)=>`https://www.google.com/maps/dir/?api=1&travelmode=${m}${o?`&origin=${o.la},${o.lo}`:''}&destination=${d.la},${d.lo}`;dag=-1;
 const kort=t.d.flatMap(d=>[d.gl&&'gl',d.vf&&'vf',d.T>4&&'t5']).filter(Boolean),mee=['stevige bergschoenen','regenkleding en iets warms','lakenzak','contant geld'];if(kort.includes('gl'))mee.push('touw, gordel en stijgijzers');if(kort.includes('vf'))mee.push('klettersteigset');if(kort.length)mee.push('helm');
 const n=niv(W),bij=[];if(n>2)bij.push(['Makkelijker',{zw:Math.min(5,n-1),T:0,max:0}]);if(W.zw<5&&n<5)bij.push(['Zwaarder',{zw:n+1,T:0,max:0}]);if(W.dagen>2)bij.push(['Een dag korter',{dagen:W.dagen-1}]);if(W.dagen<8)bij.push(['Een dag langer',{dagen:W.dagen+1}]);
 $('tekst').innerHTML=`<div class="balk v"><button type="button" class="tk" id="terug">Aanpassen</button><span class="knop">${eerder.length?'<button type="button" class="tk" id="vorige">Vorige</button>':''}<button type="button" class="tk" id="verras2">${rand?'Verras me opnieuw':'Verras me'}</button></span></div>
 ${mis?`<div class="let v" id="mis"><p><b>Niet alles lukt.</b> ${esc(mis)}</p></div>`:''}
 ${keus.length<2?'':`<div class="opties v" role="group" aria-label="Kies een tocht">${keus.map((k,i)=>`<button type="button" data-i="${i}" aria-pressed="${i===nu}"><b>${i?anders(k,keus[0])||'Andere route':'Past het best'}</b><span>${esc(begin(k.t,k.P).replace(/^d/,'D'))}, ${Math.round(k.t.t/k.t.d.length*2)/2} u per dag</span></button>`.replace('.5 u',',5 u')).join('')}</div>`}
 <header class="v" style="display:grid;gap:12px"><div><h1>${esc(titel(t,P))}</h1><p class="klein" style="margin-top:6px">${esc(streek(t,P))}. Zelf samengesteld uit paden op OpenStreetMap.</p></div>${ph?`<div>${foto(ph,'class="groot"')}${fotoBron(ph)}</div>`:''}
 <dl class="cijf"><div><dt>dagen</dt><dd>${t.d.length}</dd></div><div><dt>in totaal</dt><dd>${Math.round(t.km)} km</dd></div><div><dt>omhoog</dt><dd>${getal(t.up)} m</dd></div><div><dt>hoogste punt</dt><dd>${getal(t.top)} m</dd></div></dl></header>
 <section style="display:grid;gap:10px"><h2>Waarom deze past</h2>${wensen(t,P,w)}</section>
 <div class="knop"><button type="button" class="hoofd" id="gpx">Download de route (GPX)</button></div>
 <section style="display:grid;gap:8px"><h2>Zo kom je er</h2><p>Je begint bij <b>${esc(a.n)}</b>${t.s===t.e?' en komt daar weer uit':` en eindigt bij <b>${esc(b.n)}</b>`}.${t.s!==t.e&&W.reis==='auto'?' Tip: zet je auto bij het eindpunt en neem de eerste ochtend de bus.':''}${W.reis==='auto'&&(t.s===t.e?a:b).k!=='p'?' Dit is een bushalte: kijk na of je er mag parkeren.':''}</p><div class="knop"><a class="tk" target="_blank" rel="noopener" href="${gm(null,a,W.reis==='auto'?'driving':'transit')}">Route naar het begin</a>${t.s!==t.e?`<a class="tk" target="_blank" rel="noopener" href="${W.reis==='auto'?gm(b,a,'transit'):`https://www.google.com/maps/dir/?api=1&travelmode=transit&origin=${b.la},${b.lo}`}">${W.reis==='auto'?'Bus terug naar je auto':'Reis naar huis'}</a>`:''}</div></section>
 <section style="display:grid;gap:18px"><h2>Dag voor dag</h2><ol id="dagen">${t.d.map((d,i)=>{const van=i?t.d[i-1].b:t.s,o=opletten(d),via=d.st.slice(0,-1).map(s=>P[s.n].n),cc=[...new Set(d.st.flatMap(s=>s.r.cc||[]))];
  return `<li class="dag"><button type="button" class="kop" data-i="${i}"><i style="background:${i%2?'#1d4e89':'#c8261e'}">${i+1}</i><span><h3>${esc(plek(P[van].n))} naar ${esc(plek(P[d.b].n))}</h3><span class="klein">${uur(d.t)} lopen, ${km(d.km)} km, ${getal(d.up)} m omhoog, ${getal(d.dn)} m omlaag</span></span></button><div class="in"><p>${PAD[d.T][0].toUpperCase()+PAD[d.T].slice(1)}${d.T?` (T${d.T})`:''}.${via.length?` Onderweg kom je langs ${esc(rij(via))}.`:''}</p>${o.length?`<div class="let">${o.map(x=>`<p>${x}</p>`).join('')}</div>`:''}${cc.length?`<p class="klein">Deels een route van © Camptocamp (ODbL): ${cc.map((c,j)=>`<a target="_blank" rel="noopener" href="https://www.camptocamp.org/routes/${c}">beschrijving ${j+1}</a>`).join(', ')}.</p>`:''}${i<t.d.length-1?hutBlok(d.b,P):''}</div></li>`}).join('')}</ol></section>
 <section style="display:grid;gap:8px"><h2>Dit moet je regelen</h2><ul style="margin:0;padding-left:20px;display:grid;gap:5px"><li>Reserveer ${t.hutten.length===1?'de hut':t.hutten.length===2?'beide hutten':`alle ${t.hutten.length} hutten`}, in de zomer liefst maanden vooruit.</li>${pr?`<li>Reken op ongeveer € ${pr[0]} tot € ${pr[1]} per persoon voor ${pr[2]} ${pr[2]===1?'nacht':'nachten'} met avondeten en ontbijt. Dat is een schatting.</li>`:''}<li>Neem mee: ${rij(mee)}.</li><li>Kijk vlak voor vertrek naar het weer en vraag de hut hoe het pad erbij ligt.</li></ul></section>
 <section id="bij" style="display:grid;gap:10px"><h2>Toch net iets anders?</h2><div class="knop">${bij.map((x,i)=>`<button type="button" class="tk" data-i="${i}">${x[0]}</button>`).join('')}<button type="button" class="tk" id="nieuw">Andere tochten</button></div></section>
 <p class="klein">Dit is een schets. Looptijden zijn berekend, zonder pauzes. Controleer de route altijd met een actuele kaart.</p>`;
 $('terug').onclick=terug;$('gpx').onclick=gpx;$('nieuw').onclick=()=>maak(true);$('verras2').onclick=()=>maak(false,true);if($('vorige'))$('vorige').onclick=()=>{const v=eerder.pop();keus=[v.k];mis=v.mis;nu=0;toon();scrollTo(0,0)};
 $('bij').querySelectorAll('[data-i]').forEach(k=>k.onclick=()=>{zet(bij[k.dataset.i][1]);maak()});
 document.querySelectorAll('.opties button').forEach(k=>k.onclick=()=>{nu=+k.dataset.i;toon();document.querySelectorAll('.opties button')[nu].focus({preventScroll:true})});
 document.querySelectorAll('.dag .kop').forEach(k=>k.onclick=()=>kies(+k.dataset.i));teken();past();profiel()}
function kies(i,rol){dag=dag===i?-1:i;teken();past();profiel();if(rol&&innerWidth>900&&dag>=0)document.querySelectorAll('.dag')[i].scrollIntoView({behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'})}
// ---- GPX ----
const lijn=d=>d.st.flatMap(s=>s.om?[...s.r.L].reverse():s.r.L);
function gpx(){const {t,P}=keus[nu],x=esc,n=titel(t,P);
 const trk=t.d.map((d,i)=>{let s='';for(const q of d.st){const L=q.om?[...q.r.L].reverse():q.r.L,E=q.om?[...q.r.H].reverse():q.r.H;L.forEach(([a,b],j)=>{const e=E[Math.round(j/(L.length-1||1)*(E.length-1))];s+=`<trkpt lat="${a.toFixed(5)}" lon="${b.toFixed(5)}"><ele>${Math.round(e)}</ele></trkpt>`})}return `<trk><name>Dag ${i+1}: ${x(P[i?t.d[i-1].b:t.s].n)} - ${x(P[d.b].n)}</name><trkseg>${s}</trkseg></trk>`}).join('\n');
 const g=`<?xml version="1.0" encoding="UTF-8"?>\n<gpx version="1.1" creator="Huttenkaart Alpen" xmlns="http://www.topografix.com/GPX/1/1">\n<metadata><name>${x(n)}</name></metadata>\n${[...new Set([t.s,...t.hutten,t.e])].map(i=>`<wpt lat="${P[i].la}" lon="${P[i].lo}"><name>${x(P[i].n)}</name></wpt>`).join('\n')}\n${trk}\n</gpx>\n`;
 const a=document.createElement('a');a.href=URL.createObjectURL(new Blob([g],{type:'application/gpx+xml'}));a.download=n.toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g,'').replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'')+'.gpx';document.body.appendChild(a);a.click();setTimeout(()=>{URL.revokeObjectURL(a.href);a.remove()},1000)}
// ---- kaart: alleen deze tocht ----
let map=null,klaar=false,merk=[];const FC=f=>({type:'FeatureCollection',features:f}),pt=([a,b])=>[b,a];
function kaartKlaar(){if(map){map.resize();return}map=new maplibregl.Map({container:'kaart',style,bounds:[[5.6,43.9],[16.2,48.1]],minZoom:5,maxZoom:16.5,dragRotate:false,pitchWithRotate:false,cooperativeGestures:innerWidth<=900,locale:{'CooperativeGesturesHandler.MobileHelpText':'Gebruik twee vingers om de kaart te bewegen','CooperativeGesturesHandler.WindowsHelpText':'Houd Ctrl ingedrukt om te zoomen','CooperativeGesturesHandler.MacHelpText':'Houd ⌘ ingedrukt om te zoomen'},attributionControl:{compact:true,customAttribution:'© OpenStreetMap-bijdragers'}});
 map.touchZoomRotate.disableRotation();map.addControl(new maplibregl.NavigationControl({showCompass:false}),'top-right');window.__map=map;
 map.on('load',()=>{const c=document.createElement('canvas');c.width=c.height=40;const g=c.getContext('2d');g.beginPath();g.moveTo(5,35);g.lineTo(5,18);g.lineTo(20,5);g.lineTo(35,18);g.lineTo(35,35);g.closePath();g.fillStyle='#1b1f22';g.strokeStyle='#fff';g.lineWidth=5;g.stroke();g.fill();map.addImage('t-hut',g.getImageData(0,0,40,40),{pixelRatio:2});
  map.addSource('tl',{type:'geojson',data:FC([])});map.addSource('tp',{type:'geojson',data:FC([])});const op=['case',['==',['get','u'],1],.3,1],lay={'line-join':'round','line-cap':'round'};
  map.addLayer({id:'t-rand',type:'line',source:'tl',layout:lay,paint:{'line-color':'#fff','line-width':8,'line-opacity':op}});map.addLayer({id:'t-lijn',type:'line',source:'tl',layout:lay,paint:{'line-color':['get','k'],'line-width':4.5,'line-opacity':op}});
  map.addLayer({id:'t-dal',type:'circle',source:'tp',filter:['==',['get','s'],'dal'],paint:{'circle-radius':7,'circle-color':'#fff','circle-stroke-color':'#1b1f22','circle-stroke-width':4}});
  map.addLayer({id:'t-naam',type:'symbol',source:'tp',layout:{'icon-image':['case',['==',['get','s'],'hut'],'t-hut',''],'icon-allow-overlap':true,'text-field':['get','n'],'text-font':['Noto Sans Bold'],'text-size':14,'text-variable-anchor':['left','right','top','bottom'],'text-radial-offset':1,'text-justify':'auto','text-max-width':12,'text-optional':true},paint:{'text-color':'#1b1f22','text-halo-color':'#fff','text-halo-width':2}});
  map.on('click','t-lijn',e=>kies(e.features[0].properties.i,true));klaar=true;teken();past()})}
function teken(){if(!klaar)return;merk.forEach(m=>m.remove());merk=[];if(!keus.length){map.getSource('tl').setData(FC([]));map.getSource('tp').setData(FC([]));return}const {t,P}=keus[nu];
 map.getSource('tl').setData(FC(t.d.map((d,i)=>({type:'Feature',properties:{i,k:i%2?'#1d4e89':'#c8261e',u:dag>=0&&dag!==i?1:0},geometry:{type:'LineString',coordinates:lijn(d).map(pt)}}))));
 const f=(i,n,s)=>({type:'Feature',properties:{n,s},geometry:{type:'Point',coordinates:[P[i].lo,P[i].la]}});map.getSource('tp').setData(FC([...(t.s===t.e?[f(t.s,'Begin en eind','dal')]:[f(t.s,'Begin','dal'),f(t.e,'Eind','dal')]),...t.hutten.map(i=>f(i,kaal(P[i].n),'hut'))]));
 t.d.forEach((d,i)=>{const p=lijn(d),e=document.createElement('div');e.className='nr';e.textContent=i+1;e.style.background=i%2?'#1d4e89':'#c8261e';e.style.opacity=dag>=0&&dag!==i?.4:1;e.onclick=ev=>{ev.stopPropagation();kies(i,true)};merk.push(new maplibregl.Marker({element:e}).setLngLat(pt(p[p.length>>1])).addTo(map))})}
function past(){if(!map||!keus.length)return;const t=keus[nu].t,b=new maplibregl.LngLatBounds();(dag<0?t.d:[t.d[dag]]).forEach(d=>lijn(d).forEach(p=>b.extend(pt(p))));map.fitBounds(b,{padding:Math.min(70,map.getContainer().clientWidth/7),maxZoom:14,duration:matchMedia('(prefers-reduced-motion:reduce)').matches||!klaar?0:600})}
// ---- hoogteprofiel ----
function profiel(){const g=$('prof').firstElementChild;if(!keus.length){g.innerHTML='';return}const t=keus[nu].t,w=g.clientWidth,l=46,p=[],gr=[0];let x=0;if(!w)return;
 t.d.forEach((d,i)=>{for(const s of d.st){const e=s.om?[...s.r.H].reverse():s.r.H;e.forEach((v,j)=>p.push([x+s.r.km*j/(e.length-1||1),v,i]));x+=s.r.km}gr.push(x)});
 const a=Math.floor(Math.min(...p.map(q=>q[1]))/500)*500,b=Math.ceil((Math.max(...p.map(q=>q[1]))+1)/500)*500,X=v=>l+(w-l-6)*v/x,Y=v=>88-(v-a)/(b-a)*78;let o='';
 for(const v of [a,(a+b)/2,b])o+=`<path d="M${l} ${Y(v)}H${w}" stroke="var(--line)"/><text x="${l-6}" y="${Math.max(11,Y(v)+4)}" text-anchor="end">${getal(v)}</text>`;
 t.d.forEach((d,i)=>{const s=p.filter(k=>k[2]===i).map(k=>X(k[0]).toFixed(1)+' '+Y(k[1]).toFixed(1)).join('L'),k=i%2?'--dag2':'--dag';o+=`<g opacity="${dag>=0&&dag!==i?.3:1}"><path d="M${X(gr[i])} 88L${s}L${X(gr[i+1])} 88z" fill="var(${k})" opacity=".22"/><path d="M${s}" fill="none" stroke="var(${k})" stroke-width="2"/><text x="${(X(gr[i])+X(gr[i+1]))/2}" y="106" text-anchor="middle">${w<600?i+1:'dag '+(i+1)}</text></g>`});g.innerHTML=o}
new ResizeObserver(profiel).observe($('prof'));
window.__tom={get keus(){return keus},get nu(){return nu},get mis(){return mis},get W(){return W},zet,maak,open};
vul();if(location.hash)history.replaceState(null,'',location.pathname+location.search);
}
