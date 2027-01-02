// Weerbericht per hut, voor de kaart (index.html) en de schets (schets/index.html).
// toonWeer(hut,element[,kop]): hut heeft i (id), la, lo en e (hoogte in m). De opmaak gebruikt de kleuren --mute, --line en --chip of --soft van de pagina.
// Verwachting voor 7 dagen van Open-Meteo (gratis zonder sleutel, CC BY 4.0, bronvermelding verplicht naast de gegevens).
// De hoogte van de hut gaat mee, zodat de temperatuur voor de hut geldt en niet voor het dal. Een uur onthouden per hut.
document.head.append(Object.assign(document.createElement('style'),{textContent:`
.weer h3{font-size:18px;margin:0 0 6px}
.wd{display:grid;grid-template-columns:repeat(7,minmax(0,1fr));gap:3px}
.wd button{all:unset;box-sizing:border-box;cursor:pointer;text-align:center;padding:5px 0;border-radius:8px;background:var(--chip,var(--soft));font-size:12px;line-height:1.3}
.wd button:focus-visible{outline:3px solid #f3b33d}
.wd button[aria-pressed=true]{box-shadow:inset 0 0 0 2px #c8261e}
.wd svg{display:block;width:26px;height:26px;margin:1px auto}
.wd b{display:block;font-size:14px}
.wd span{display:block;color:var(--mute)}
.wd .nat{color:light-dark(#1a5fa0,#8cc4f5);font-size:11px;white-space:nowrap}
.weer .wtxt{font-size:13px;margin:6px 0 0;min-height:58px}
.weer p{margin:0}
.weer .wm{color:var(--mute);font-size:14px}
.weer .wb{color:var(--mute);font-size:12px;margin-top:4px}
.weer .wb a{color:inherit}
.weer .wo{min-height:40px;padding:0 14px;margin-top:8px;border-radius:8px;border:1px solid var(--line);background:none;color:inherit;font:inherit;font-weight:600;cursor:pointer}
`}));
const WEER={},WDAG={},WSVG=(()=>{
 const zon='<g stroke="#eda10c" stroke-width="2" stroke-linecap="round"><circle cx="12" cy="12" r="4.5" fill="#f6b820"/><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/></g>';
 const wolk='<path d="M7 16a4 4 0 0 1-.3-8A5.5 5.5 0 0 1 17 8.6 3.8 3.8 0 0 1 17 16z" fill="#98a3ac"/>',half='<circle cx="16" cy="7" r="4.5" fill="#f6b820"/><path d="M6.5 19a3.8 3.8 0 0 1-.2-7.6 5.2 5.2 0 0 1 9.9.5A3.6 3.6 0 0 1 16.5 19z" fill="#98a3ac"/>';
 const s=x=>`<svg viewBox="0 0 24 24" aria-hidden="true">${x}</svg>`,str=d=>`<path d="${d}" stroke="#2f7fc4" stroke-width="2" stroke-linecap="round"/>`;
 return {zon:s(zon),half:s(half),wolk:s(wolk),mist:s('<path d="M4 7h16M6 11h14M4 15h14M7 19h12" stroke="#98a3ac" stroke-width="2" stroke-linecap="round"/>'),
  regen:s(wolk+str('M8 18.500l-1 3M12.5 18.500l-1 3M17 18.500l-1 3')),sneeuw:s(wolk+'<g fill="#5aa9dd"><circle cx="7.5" cy="19" r="1.4"/><circle cx="12" cy="21.5" r="1.4"/><circle cx="16.5" cy="19" r="1.4"/></g>'),
  onweer:s(wolk+'<path d="M13 13l-4 5.500h3L10.5 23l5-6h-3l2-4z" fill="#eda10c"/>')}})();
const WCODE={0:['zon','zonnig'],1:['zon','vrij zonnig'],2:['half','half bewolkt'],3:['wolk','bewolkt'],45:['mist','mist'],48:['mist','mist met rijp'],51:['regen','lichte motregen'],53:['regen','motregen'],55:['regen','veel motregen'],56:['regen','motregen met ijzel'],57:['regen','motregen met ijzel'],
 61:['regen','lichte regen'],63:['regen','regen'],65:['regen','zware regen'],66:['regen','ijzel'],67:['regen','zware ijzel'],71:['sneeuw','lichte sneeuw'],73:['sneeuw','sneeuw'],75:['sneeuw','zware sneeuwval'],77:['sneeuw','korrelsneeuw'],80:['regen','lichte buien'],81:['regen','buien'],82:['regen','zware buien'],85:['sneeuw','sneeuwbuien'],86:['sneeuw','zware sneeuwbuien'],95:['onweer','onweer'],96:['onweer','onweer met hagel'],99:['onweer','onweer met zware hagel']};
async function haalWeer(h){
 const c=WEER[h.i];if(c&&(!c.d||Date.now()-c.t<36e5))return c.d||c.p; // p = al onderweg
 const p=laadWeer(h);WEER[h.i]={p};
 try{const d=await p;WEER[h.i]={t:Date.now(),d};return d}catch(e){delete WEER[h.i];throw e}}
async function laadWeer(h){
 const u=`https://api.open-meteo.com/v1/forecast?latitude=${h.la}&longitude=${h.lo}&elevation=${h.e}&daily=weather_code,temperature_2m_max,temperature_2m_min,precipitation_sum,snowfall_sum,precipitation_probability_max,wind_gusts_10m_max&hourly=freezing_level_height&timezone=auto&forecast_days=7`;
 const r=await fetch(u,{signal:AbortSignal.timeout(12000)});if(!r.ok)throw Error('weer '+r.status);
 const j=await r.json(),D=j.daily,nul=j.hourly?.freezing_level_height||[],heel=v=>v==null?null:Math.round(v)||0;
 const d=D.time.map((t,k)=>({t,w:WCODE[D.weather_code[k]]||['wolk','wisselend'],max:heel(D.temperature_2m_max[k]),min:heel(D.temperature_2m_min[k]),mm:D.precipitation_sum[k],cm:D.snowfall_sum[k],kans:D.precipitation_probability_max[k],wind:heel(D.wind_gusts_10m_max[k]),nul:nul[k*24+13]})).filter(x=>x.max!=null&&x.min!=null);
 if(!d.length)throw Error('weer leeg');
 return d}
async function toonWeer(h,el,kop='<h3>Weer op de hut</h3>'){
 if(!WEER[h.i]?.d)el.innerHTML=kop+'<p class="wm" style="min-height:206px">Weerbericht laden…</p>';
 let d;try{d=await haalWeer(h)}catch(e){
  el.innerHTML=kop+'<p class="wm">Het weerbericht is nu niet beschikbaar.</p><button type="button" class="wo">Opnieuw proberen</button>';el.querySelector('.wo').onclick=()=>toonWeer(h,el,kop);return}
 const dag=(t,o)=>new Date(t+'T12:00').toLocaleDateString(window.TAAL?.loc||'nl-NL',o),getal=v=>v<1?'<1':Math.round(v),sn=x=>x.cm>=.5;
 const nat=x=>sn(x)?getal(x.cm)+' cm':x.mm>=.1?getal(x.mm)+' mm':'droog';
 el.innerHTML=`${kop}<div class="wd">${d.map(x=>`<button type="button" aria-label="${dag(x.t,{weekday:'long',day:'numeric',month:'long'})}: ${x.w[1]}, ${x.min} tot ${x.max} graden">${dag(x.t,{weekday:'short'})} ${+x.t.slice(8)}${WSVG[x.w[0]]}<b>${x.max}°</b><span>${x.min}°</span><span class="nat">${nat(x).replace('<','&lt;')}</span></button>`).join('')}</div>
 <p class="wtxt" aria-live="polite"></p><div class="wb">Verwachting voor ${h.e} m hoogte · <a href="https://open-meteo.com/" target="_blank" rel="noopener">Weergegevens van Open-Meteo.com</a> (<a href="https://creativecommons.org/licenses/by/4.0/deed.nl" target="_blank" rel="noopener">CC BY 4.0</a>)</div>`;
 const bs=[...el.querySelectorAll('.wd button')],kies=k=>{const x=d[k],
  // Ligt de nulgradengrens onder de grond van het weermodel, dan geeft Open-Meteo de hoogte van die grond. Daarom alleen tonen als hij duidelijk boven de hut ligt.
  n=x.max<0?'de hele dag vorst':x.nul!=null&&x.nul>h.e+200?`nulgradengrens rond ${Math.round(x.nul/100)*100} m`:'';
  bs.forEach((b,i)=>b.setAttribute('aria-pressed',i===k));
  const s=[x.w[1],sn(x)?`${nat(x)} verse sneeuw`:x.mm>=.1?`${nat(x)} neerslag`:'',x.kans!=null&&(x.mm>=.1||x.kans>=20)?`${x.kans}% kans op neerslag`:'',x.wind!=null?`windstoten tot ${x.wind} km/u`:'',n].filter(Boolean).join(', ');
  const q=el.querySelector('.wtxt');q.textContent=` ${s}.`;const b=document.createElement('b');b.textContent=dag(x.t,{weekday:'long',day:'numeric',month:'long'})+':';q.prepend(b)};
 // onthoud de gekozen dag: de schets tekent het venster soms opnieuw, bijvoorbeeld als de prijslijst binnen is
 bs.forEach((b,k)=>b.onclick=()=>{WDAG[h.i]=d[k].t;kies(k)});kies(Math.max(0,d.findIndex(x=>x.t===WDAG[h.i])))}
