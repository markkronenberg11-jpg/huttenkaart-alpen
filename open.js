// Openingsmaanden van hutten, voor de kaart (index.html) en de schets (schets/index.html).
// De maanden komen uit tabellen/ (via info.json, veld o), bijvoorbeeld "mei tot en met oktober en december tot en met april".
// Weten we het niet, dan geeft alles hier null of "onbekend": we schatten nooit.
window.Open=(()=>{
const M=['januari','februari','maart','april','mei','juni','juli','augustus','september','oktober','november','december'],K=M.join('|');
const HEEL=new RegExp(`^(?:${K})(?: tot en met (?:${K}))?(?: en (?:${K})(?: tot en met (?:${K}))?)*$`),DEEL=new RegExp(`(${K})(?: tot en met (${K}))?`,'g');
document.head.append(Object.assign(document.createElement('style'),{textContent:`
.mb{display:grid;grid-template-columns:repeat(12,minmax(0,1fr));gap:2px;margin:6px 0 4px;max-width:420px}
.mb i{font-style:normal;font-size:12px;font-weight:600;line-height:1;text-align:center;padding:6px 0;border-radius:4px;background:var(--chip,var(--soft));color:var(--mute)}
.mb i.o{background:#2e7d4f;color:#fff}.mb i.r{background:light-dark(#b9dfc6,#24503a);color:light-dark(#14401f,#d3f0dd)}
.mb i.nu{position:relative;z-index:1;box-shadow:0 0 0 2px var(--panel,var(--bg,#fff)),0 0 0 4px #c8261e}
.ml{font-size:13px;color:var(--mute);display:flex;flex-wrap:wrap;gap:2px 12px}.ml span::before{content:"";display:inline-block;width:10px;height:10px;border-radius:3px;margin-right:5px;background:#2e7d4f}
.ml span.r::before{background:light-dark(#b9dfc6,#24503a)}.ml span.d::before{background:var(--chip,var(--soft));box-shadow:inset 0 0 0 1px var(--mute)}`}));
/* 12 tekens, januari eerst: o = open, r = eerste of laatste maand van het seizoen (vaak maar een deel open), d = dicht. null = onbekend */
function maanden(t){if(!t)return null;if(t==='hele jaar')return 'o'.repeat(12);if(t==='gesloten')return 'd'.repeat(12);if(!HEEL.test(t))return null;
 const a=Array(12).fill('d');for(const m of t.matchAll(DEEL)){const b=M.indexOf(m[1]),e=m[2]?M.indexOf(m[2]):b;for(let i=b;;i=(i+1)%12){if(i!==b&&i!==e)a[i]='o';else if(a[i]==='d')a[i]='r';if(i===e)break}}
 return a.join('')}
/* balkje van 12 maanden; nu = maand (1-12) die een rode rand krijgt. Leeg als we de maanden niet weten */
function balk(t,nu){const s=maanden(t);if(!s||t==='gesloten')return '';const w={o:'open',r:'deels open',d:'dicht'};
 return `<div class="mb" role="img" aria-label="${M.map((m,i)=>m+' '+w[s[i]]).join(', ')}">${M.map((m,i)=>`<i class="${s[i]}${nu===i+1?' nu':''}" title="${m}: ${w[s[i]]}">${m[0].toUpperCase()}</i>`).join('')}</div><div class="ml"><span>open</span>${s.includes('r')?'<span class="r">deels open (begin of eind seizoen)</span>':''}${s.includes('d')?'<span class="d">dicht</span>':''}</div>`}
/* hutten [{n, o}] (n = naam, al veilig voor HTML) op soort voor maand m (1-12): dicht, nu gesloten, rand van het seizoen of onbekend */
function check(L,m){const R={dicht:[],gesloten:[],rand:[],onbekend:[],open:[]};for(const h of L){const s=maanden(h.o);R[!s?'onbekend':h.o==='gesloten'?'gesloten':{o:'open',r:'rand',d:'dicht'}[s[m-1]]].push(h.n)}return R}
/* dezelfde controle als zinnen: [[ernst, html]], ernst 2 = dicht, 1 = let op, 0 = onbekend */
const rij=L=>new Intl.ListFormat('nl',{type:'conjunction'}).format(L);
function zinnen(L,m){const c=check(L,m),is=x=>x.length===1?'is':'zijn',Z=[];
 if(c.dicht.length)Z.push([2,`<b>Dicht in ${M[m-1]}:</b> ${rij(c.dicht)}.`]);
 if(c.gesloten.length)Z.push([2,`<b>Nu gesloten:</b> ${rij(c.gesloten)}. Vraag na of en wanneer de hut weer opengaat.`]);
 if(c.rand.length)Z.push([1,`<b>Misschien nog dicht in ${M[m-1]}:</b> ${rij(c.rand)} ${is(c.rand)} vaak maar een deel van de maand open.`]);
 if(c.onbekend.length)Z.push([0,`<b>Onbekend:</b> van ${rij(c.onbekend)} weten we de openingsmaanden niet.`]);
 return Z}
return {M,maanden,balk,check,zinnen}})();
