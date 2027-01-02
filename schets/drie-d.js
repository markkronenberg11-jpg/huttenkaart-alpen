/* 3D in de schets (Kaartlagen → 3D). De schets tekent hutten, namen en tochten zelf op een canvas boven de kaart.
   In 2D is dat een plat vlak; hier rekenen we elk punt om met de camera van de kaart en de hoogte van het terrein:
   - punten (hutten, namen, tekens) blijven op het canvas: px() geeft de plek op het scherm, ziet() of er geen berg voor staat;
   - lijnen (je tocht, keuzes) gaan als kaartlagen over het terrein, zodat ze er echt op liggen en achter een berg verdwijnen.
     Ze gaan alleen opnieuw naar de kaart als er iets aan verandert, niet bij elke beweging.
   Snel houden:
   - MapLibre tekent alle vlakken en lijnen onder het terrein in texturen, één set per aaneengesloten groep lagen, en bewaart er hoogstens 30.
     Labels tussen de lijnen geven extra groepen; dan past het niet en tekent hij alles elk beeld opnieuw. Daarom staan in 3D alle labels bovenaan.
   - Verre tegels zijn grover (setSourceTileLodParams), de scherpte is hoogstens 2×, en gaat omlaag als draaien of schuiven hapert.
   - Hoogtes en "staat er een berg voor" bewaren we per punt tot er nieuwe hoogtedata is of de camera beweegt.
   Zonder 3D doet dit bestand niets: er wordt ook geen hoogtedata voor opgehaald. */
const DrieD=(()=>{
const OVERDRIJF=1.3,KANTEL=60,DRAAI=-20; // zoals op de echte kaart
const PLAT=new Set(['background','fill','line','raster','hillshade','color-relief']); // lagen die over het terrein gaan
const WEG=[-1e5,-1e5];
const lng=x=>(x-.5)*360,lat=y=>Math.atan(Math.sinh(Math.PI*(1-2*y)))*180/Math.PI;
return class{
 constructor(k){this.k=k;this.map=k.map;this.hv=1;this.zv=1;this.vak=0;this.cmd=[];this.lg=[];this.aan=false}

 start(){const M=this.map;if(this.aan)return;this.aan=true;
  this.pr=M.getPixelRatio();this.ber=[];this.traag=0;if(this.pr>2)M.setPixelRatio(2);
  M.setSourceTileLodParams(4,2.5);this.labelsOp();
  if(!M.getSource('d3l'))M.addSource('d3l',{type:'geojson',data:{type:'FeatureCollection',features:[]}});this.lk='';
  M.setTerrain({source:'dem3d',exaggeration:OVERDRIJF});M.setMaxPitch(72);
  M.setSky({'sky-color':'#9cc7ef','horizon-color':'#eef4f8','fog-color':'#f2efe6','sky-horizon-blend':.6,'horizon-fog-blend':.6,'fog-ground-blend':.5});
  M.dragRotate.enable();M.touchZoomRotate.enableRotation();M.touchPitch.enable();M.keyboard.enableRotation();
  if(!this.ev){this.ev={
    data:e=>{if(e.sourceId!=='dem3d'||!e.tile)return;this.kantel();if(!this.ht)this.ht=setTimeout(()=>{this.ht=0;this.hv++;this.zv++;this.k.paint()},150)},
    render:()=>this.beeld(),moveend:()=>{this.zv++;this.meet();this.k.paint()},movestart:()=>{this.tv=0}};
   for(const n in this.ev)M.on(n==='data'?'sourcedata':n,this.ev[n])}
  /* pas kantelen als de hoogte in het midden er is: komt die halverwege binnen, dan verschuift MapLibre het midden van de kaart */
  this.op=false;this.kt=setTimeout(()=>this.kantel(true),2500);this.kantel()}
 kantel(nu){const M=this.map;if(!this.aan||this.op)return;this.camera();const c=M.getCenter();if(!nu&&!this.hoog(X3(c.lng),Y3(c.lat)))return;
  this.op=true;clearTimeout(this.kt);M.stop();M.easeTo({pitch:KANTEL,bearing:M.getBearing()||DRAAI,duration:900})}

 /* terug naar plat: eerst rechtop zetten, dan pas weer als 2D tekenen */
 stop(){const M=this.map;if(!this.aan)return;this.aan=false;clearTimeout(this.kt);M.stop();M.setTerrain(null);this.hv++;this.zv++;
  M.dragRotate.disable();M.touchZoomRotate.disableRotation();M.touchPitch.disable();M.keyboard.disableRotation();
  M.once('moveend',()=>this.klaar());M.easeTo({pitch:0,bearing:0,duration:600})}
 klaar(){const M=this.map;if(this.aan||this.k.d3!==this)return;
  for(const n in this.ev)M.off(n==='data'?'sourcedata':n,this.ev[n]);this.ev=null;clearTimeout(this.ht);this.ht=0;
  this.k.d3=null;if(M.getPitch()||M.getBearing())M.jumpTo({pitch:0,bearing:0});
  for(const l of this.lg)M.removeLayer(l.id);this.lg=[];if(M.getSource('d3l'))M.removeSource('d3l');
  for(const [id,voor] of this.terug.reverse())M.moveLayer(id,voor);
  M.setSourceTileLodParams(9.314,3);M.setMaxPitch(60);if(M.getPixelRatio()!==this.pr)M.setPixelRatio(this.pr); // standaard van MapLibre
  this.k.now()}

 /* alle labels en tekens boven de lijnen en vlakken, zodat er maar één groep is om over het terrein te leggen */
 labelsOp(){const M=this.map;if(this.terug)for(const [id,voor] of this.terug.reverse())M.moveLayer(id,voor);
  this.terug=[];const L=M.getStyle().layers,eind=L.findLastIndex(l=>PLAT.has(l.type));this.voor=L[eind+1]?.id;
  let eerste=null;L.forEach((l,i)=>{if(i<eind&&!PLAT.has(l.type)){this.terug.push([l.id,L[i+1].id]);M.moveLayer(l.id,this.voor);eerste??=l.id}});this.voor=eerste||this.voor}

 /* ---- punten ---- */
 camera(){const t=this.map.transform,f=t.pixelsPerMeter/t.worldSize,m=t.getProjectionDataForCustomLayer().mainMatrix,c=t.getCameraLngLat(),e=this.k.el;
  this.m=m;this.f=f;this.w=e.clientWidth;this.h=e.clientHeight;this.tz=t.tileZoom;this.T=this.map.terrain;
  this.cam=[X3(c.lng),Y3(c.lat),t.getCameraAltitude()];
  const q=[X3(t.center.lng),Y3(t.center.lat)];this.cw=m[3]*q[0]+m[7]*q[1]+m[11]*t.elevation*f+m[15]}
 hoog(x,y){return this.T?this.T.getElevationForLngLatZoom(new maplibregl.LngLat(lng(x),Math.max(-85,Math.min(85,lat(y)))),this.tz):0}
 z(q){if(q.hv!==this.hv){q.hv=this.hv;q.h=this.hoog(q[0],q[1])}return q.h}
 px(q){if(!this.m)this.camera();const m=this.m,x=q[0],y=q[1],z=this.z(q)*this.f,w=m[3]*x+m[7]*y+m[11]*z+m[15];
  if(w<=this.cw*.02)return WEG; // achter de camera
  return [((m[0]*x+m[4]*y+m[8]*z+m[12])/w+1)*this.w/2,(1-(m[1]*x+m[5]*y+m[9]*z+m[13])/w)*this.h/2,w/this.cw]}
 /* staat er geen berg tussen dit punt en de camera? We lopen in groter wordende stappen naar de camera toe. */
 ziet(q){if(q.zv===this.zv)return q.zi;q.zv=this.zv;if(!this.T)return q.zi=true;
  const [cx,cy,cz]=this.cam,z0=this.z(q)+25,dx=cx-q[0],dy=cy-q[1],dz=cz-z0,L=Math.hypot(dx,dy)/this.f;
  const top=4810*OVERDRIJF;for(let s=90;s<L;s*=1.28){const t=s/L,z=z0+dz*t;if(z>top)break;if(this.hoog(q[0]+dx*t,q[1]+dy*t)>z+8)return q.zi=false}
  return q.zi=true}
 /* de hutten die in beeld zijn, van ver naar dichtbij (dichtbij komt bovenop). altijd: hutten van je tocht, ook achter een berg. */
 hutten(E,mag,altijd){const u=[],W=this.w,H=this.h;for(const e of E){const i=e[0];if(!mag(i))continue;const q=hq3(e[1]),p=this.px(q);
   if(!(p[0]>-20&&p[1]>-20&&p[0]<W+20&&p[1]<H+20))continue;const a=altijd(i);if(!a&&(p[2]>5||!this.ziet(q)))continue;u.push([e,p])}
  return u.sort((a,b)=>b[1][2]-a[1][2]).map(o=>o[0])}
 maat(p){return Math.max(.6,Math.min(1.1,Math.pow(p[2]||1,-.5)))} // verder weg is kleiner

 /* ---- lijnen ---- */
 lijn(p,c,w,al,halo,dash,cap){const L=p.length-1,id=p.length+':'+p[0]+':'+p[L>>1]+':'+p[L]; // op inhoud: sommige lijnen worden elke keer opnieuw gemaakt
  if(halo)this.cmd.push([this.vak,id,p,halo,w+3.5,al,dash,cap]);this.cmd.push([this.vak,id,p,c,w,al,dash,cap])}
 lijnen(){const C=this.cmd,M=this.map;this.cmd=[];this.vak=0;if(!M.getSource('d3l'))return;
  const k=C.map(c=>[c[0],c[1],c[3],c[4],c[5],c[6].join(),c[7]].join()).join(';');if(k===this.lk)return;this.lk=k;
  /* één laag per streepjespatroon en per deel van de tekening (vak), in de volgorde van tekenen */
  const G=new Map(),F=[];C.forEach(([v,,p,c,w,o,d,cap],n)=>{const s=d.length?d.map(x=>+(x/w).toFixed(2)).join():'',g=v+'|'+s+'|'+cap;if(!G.has(g))G.set(g,{n:G.size,d:s?s.split(',').map(x=>+x||.01):null,cap});
   const ll=p.ll||(p.ll=p.map(q=>[lng(q[0]),lat(q[1])]));if(ll.length>1)F.push({type:'Feature',properties:{l:G.get(g).n,c,w,o,s:n},geometry:{type:'LineString',coordinates:ll}})});
  [...G.values()].forEach(({n,d,cap})=>{let l=this.lg[n];if(!l){l=this.lg[n]={id:'d3l-'+n};
    M.addLayer({id:l.id,type:'line',source:'d3l',filter:['==',['get','l'],n],layout:{'line-join':'round','line-cap':cap,'line-sort-key':['get','s']},paint:{'line-color':['get','c'],'line-width':['get','w'],'line-opacity':['get','o']}},this.voor)}
   const dk=JSON.stringify(d);if(l.dk!==dk){l.dk=dk;M.setPaintProperty(l.id,'line-dasharray',d||undefined)}if(l.cap!==cap){l.cap=cap;M.setLayoutProperty(l.id,'line-cap',cap)}});
  M.getSource('d3l').setData({type:'FeatureCollection',features:F})}

 /* ---- per beeld: het canvas in hetzelfde beeld als de kaart, en alleen als de camera bewoog ---- */
 beeld(){const t=performance.now();
  if(this.map.isMoving()){if(this.tv)this.ber.push(t-this.tv);this.tv=t;if(!(t-this.zt<140)){this.zt=t;this.zv++}}
  const o=this.m;this.camera();if(o&&!o.some((v,i)=>v!==this.m[i]))return;this.k.now()}
 /* hapert het (meer dan 45 ms per beeld), dan iets minder scherp. Pas na de beweging, anders flitst het. */
 meet(){if(!this.aan||this.ber.length<12)return;const b=this.ber.splice(0).sort((a,c)=>a-c),med=b[b.length>>1];if(med<45||this.traag>1)return;
  const nu=this.map.getPixelRatio(),r=[1.25,1][this.traag++];if(nu>r)this.map.setPixelRatio(r)}
};
function X3(l){return l/360+.5}function Y3(l){return .5-Math.log(Math.tan(Math.PI/4+l*Math.PI/360))/2/Math.PI}
function hq3(h){return h.q||(h.q=[X3(h.lo),Y3(h.la)])}
})();
