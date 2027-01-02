// Kopie van schets/stijl.js, met een ander pad naar de hoofdmap.
/* Kaartstijl van de echte huttenkaart, overgenomen uit ../index.html (regels "---------- style ----------" t/m placeLayers).
   Zonder luchtfoto en hellingskaart. Pas je de stijl van de echte kaart aan, neem het dan hier ook over. */
const ROOT=new URL('../../',location.href).href;
const font=w=>[w==='m'?'Noto Sans Bold':w==='i'?'Noto Sans Italic':'Noto Sans Regular'];
const BB=[5.0,43.4,16.6,48.5];
const OFM='https://tiles.openfreemap.org/planet';
// Hoogtedata van Mapterhorn (open, zonder sleutel, HTTP/2, tegels van 512 px; https://mapterhorn.com/attribution).
// Eerder AWS Terrarium: alleen HTTP/1.1 en ~330 ms per tegel vanuit Europa, daardoor kwam het reliëf traag (issue #23).
const DEM='https://tiles.mapterhorn.com/{z}/{x}/{y}.webp';
const demSource=new mlcontour.DemSource({url:DEM,encoding:'terrarium',maxzoom:11,worker:true,cacheSize:120});
demSource.setupMaplibre(maplibregl);
const NM=['coalesce',['get','name:latin'],['get','name']];
const Z=(...a)=>['interpolate',['linear'],['zoom'],...a];
const ZE=(...a)=>['interpolate',['exponential',1.5],['zoom'],...a];
const RC=['match',['get','class'],['motorway','trunk','primary'],'major','secondary','secondary','tertiary','tertiary','minor'];
const ROADS=['motorway','trunk','primary','secondary','tertiary','minor','service'];
const roadW=t=>ZE(...[7,10,12,15,18].flatMap((z,i)=>[z,['match',['get','class'],['motorway','trunk','primary'],t.major[i],'secondary',t.secondary[i],'tertiary',t.tertiary[i],'minor',t.minor[i],t.service[i]]]));
const PC=['case',['==',['get','c'],'ferrata'],'#111',['>=',['get','s'],4],'#2b2b2b',['>=',['get','s'],3],'#a3271d',['>=',['get','s'],2],'#c4421f','#9a5a2e'];
const style={version:8,glyphs:'https://tiles.openfreemap.org/fonts/{fontstack}/{range}.pbf',
 sources:{
  b:{type:'vector',url:OFM,attribution:'<a href="https://openfreemap.org" target="_blank">OpenFreeMap</a> © <a href="https://www.openmaptiles.org/" target="_blank">OpenMapTiles</a>'},
  o:{type:'vector',tiles:[ROOT+'o/{z}/{x}/{y}.pbf'],minzoom:10,maxzoom:13,bounds:BB},
  dem:{type:'raster-dem',tiles:[DEM],encoding:'terrarium',tileSize:512,maxzoom:12,attribution:'reliëf: <a href="https://mapterhorn.com/attribution" target="_blank">Mapterhorn</a>'},
  dem3d:{type:'raster-dem',tiles:[DEM],encoding:'terrarium',tileSize:512,maxzoom:11},
  ct:{type:'vector',tiles:[demSource.contourProtocolUrl({thresholds:{10:[200,1000],11:[100,500],12:[50,250],13:[20,100],14:[20,100]},elevationKey:'ele',levelKey:'level',contourLayer:'c',buffer:1})],maxzoom:15}
 },
 layers:[
  {id:'bg',type:'background',paint:{'background-color':'#f5f2e9'}},
  {id:'landuse',type:'fill',source:'b','source-layer':'landuse',filter:['in',['get','class'],['literal',['residential','suburb','neighbourhood','commercial','retail','industrial','quarry','cemetery','farmland']]],paint:{'fill-color':['match',['get','class'],['industrial','quarry'],'#e5dfe6','cemetery','#dfe6d4','farmland','#efecd8','#ebe4dd']}},
  {id:'landcover',type:'fill',source:'b','source-layer':'landcover',paint:{'fill-color':['match',['get','class'],'wood','#bcdca0','grass',['match',['get','subclass'],'scrub','#d3e4b4','#e3efcd'],'rock','#e2ddd6','sand','#ebe7e0','ice','#f3faff','wetland','#d9ebe4','farmland','#efecd8','#e8ecd8'],'fill-antialias':false}},
  {id:'park',type:'line',source:'b','source-layer':'park',minzoom:8,paint:{'line-color':'#6aa84f','line-opacity':.5,'line-width':Z(8,.8,13,2),'line-dasharray':[3,2]}},
  {id:'ice-line',type:'line',source:'b','source-layer':'landcover',filter:['==',['get','class'],'ice'],paint:{'line-color':'#8fc0e6','line-width':Z(8,.3,14,1.2)}},
  {id:'hill',type:'hillshade',source:'dem',paint:{'hillshade-exaggeration':Z(6,.45,13,.3),'hillshade-shadow-color':'#5c5240','hillshade-highlight-color':'#fffdf5','hillshade-accent-color':'#6d6250','hillshade-illumination-direction':315}},
  {id:'water',type:'fill',source:'b','source-layer':'water',paint:{'fill-color':'#9fcdee'}},
  {id:'waterway',type:'line',source:'b','source-layer':'waterway',paint:{'line-color':'#7db6e4','line-width':Z(8,['match',['get','class'],'river',.8,.2],12,['match',['get','class'],'river',2,.6],16,['match',['get','class'],'river',5,1.8])}},
  {id:'contour',type:'line',source:'ct','source-layer':'c',minzoom:10,paint:{'line-color':'#b88d5c','line-opacity':['match',['get','level'],1,.6,.35],'line-width':Z(10,['match',['get','level'],1,.6,.3],15,['match',['get','level'],1,1.1,.6])}},
  {id:'building',type:'fill',source:'b','source-layer':'building',minzoom:13,paint:{'fill-color':'#d6ccc4','fill-outline-color':'#b9aca2'}},
  {id:'border4',type:'line',source:'b','source-layer':'boundary',minzoom:5,filter:['all',['==',['get','admin_level'],4],['!=',['get','maritime'],1]],paint:{'line-color':'#8a4f85','line-opacity':Z(5,.55,12,.45),'line-width':Z(5,.9,9,1.3,13,1.8),'line-dasharray':[3,2]}},
  {id:'border-case',type:'line',source:'b','source-layer':'boundary',filter:['all',['==',['get','admin_level'],2],['!=',['get','maritime'],1]],layout:{'line-join':'round'},paint:{'line-color':'#fff','line-opacity':.7,'line-width':Z(4,3.5,8,5,13,7)}},
  {id:'border',type:'line',source:'b','source-layer':'boundary',filter:['all',['==',['get','admin_level'],2],['!=',['get','maritime'],1]],layout:{'line-join':'round'},paint:{'line-color':'#7d2f73','line-opacity':.9,'line-width':Z(4,1.6,8,2.4,13,3.5)}},
  {id:'o-track',type:'line',source:'o','source-layer':'path',filter:['==',['get','c'],'track'],paint:{'line-color':'#9a7448','line-width':Z(12,.7,16,1.8),'line-dasharray':[4,2]}},
  {id:'o-path',type:'line',source:'o','source-layer':'path',filter:['all',['in',['get','c'],['literal',['path','steps']]],['<',['get','s'],4]],paint:{'line-color':PC,'line-width':Z(11,['case',['>=',['get','s'],2],.8,.5],16,['case',['>=',['get','s'],2],2,1.4]),'line-dasharray':[3,1.5]}},
  {id:'o-path-alp',type:'line',source:'o','source-layer':'path',filter:['all',['in',['get','c'],['literal',['path','steps']]],['>=',['get','s'],4]],paint:{'line-color':PC,'line-width':Z(11,['case',['>=',['get','s'],2],.8,.5],16,['case',['>=',['get','s'],2],2,1.4]),'line-dasharray':[1.5,1.5]}},
  {id:'o-ferrata',type:'line',source:'o','source-layer':'path',filter:['==',['get','c'],'ferrata'],paint:{'line-color':'#111','line-width':Z(11,1,16,2.4),'line-dasharray':[.6,1.2]}},
  {id:'road-case',type:'line',source:'b','source-layer':'transportation',filter:['all',['in',['get','class'],['literal',ROADS]],['!=',['get','brunnel'],'tunnel']],layout:{'line-join':'round','line-cap':'round'},paint:{'line-opacity':Z(5,.3,8,.8,10,1),'line-color':['match',['get','class'],['motorway','trunk','primary'],'#c78a2e','secondary','#c9a54a','#b5aa9b'],'line-width':roadW({major:[1.6,3,5,12,24],secondary:[0,1.6,4,10,20],tertiary:[0,1,3,8,16],minor:[0,0,1.2,6,13],service:[0,0,0,3.5,8]})}},
  {id:'road',type:'line',source:'b','source-layer':'transportation',filter:['all',['in',['get','class'],['literal',ROADS]],['!=',['get','brunnel'],'tunnel']],layout:{'line-join':'round','line-cap':'round'},paint:{'line-opacity':Z(5,.35,8,.85,10,1),'line-color':['match',['get','class'],['motorway','trunk','primary'],'#f7c65c','secondary','#fde38d','#ffffff'],'line-width':roadW({major:[.9,2,3.6,10,21],secondary:[0,1,2.8,8,17],tertiary:[0,.5,2,6,13],minor:[0,0,.5,4.5,11],service:[0,0,0,2.5,6.5]})}},
  {id:'rail',type:'line',source:'b','source-layer':'transportation',filter:['all',['==',['get','class'],'rail'],['!=',['get','brunnel'],'tunnel']],paint:{'line-color':'#6f6f6f','line-width':Z(8,.6,14,2)}},
  {id:'o-aerial',type:'line',source:'o','source-layer':'aerial',paint:{'line-color':'#2b2b2b','line-width':Z(11,.8,15,1.5)}},
  {id:'o-aerial-tick',type:'symbol',source:'o','source-layer':'aerial',minzoom:13,layout:{'symbol-placement':'line','symbol-spacing':40,'text-field':'|','text-font':font('r'),'text-size':10,'text-rotation-alignment':'map','text-keep-upright':false,'text-allow-overlap':true},paint:{'text-color':'#2b2b2b'}},
  {id:'o-glacier',type:'fill',source:'o','source-layer':'glacier',paint:{'fill-color':'#4aa6e8','fill-opacity':.001}},
  {id:'contour-lbl',type:'symbol',source:'ct','source-layer':'c',minzoom:12.5,filter:['==',['get','level'],1],layout:{'symbol-placement':'line','text-field':['to-string',['get','ele']],'text-font':font('r'),'text-size':10,'symbol-spacing':350},paint:{'text-color':'#8f6a40','text-halo-color':'#f5f2e9','text-halo-width':1.5}},
  {id:'path-lbl',type:'symbol',source:'o','source-layer':'path',minzoom:14,filter:['has','n'],layout:{'symbol-placement':'line','text-field':['get','n'],'text-font':font('r'),'text-size':11},paint:{'text-color':'#5b4530','text-halo-color':'#fff','text-halo-width':1.4}},
  {id:'road-lbl',type:'symbol',source:'b','source-layer':'transportation_name',minzoom:13,filter:['in',['get','class'],['literal',['primary','secondary','tertiary','minor','trunk']]],layout:{'symbol-placement':'line','text-field':NM,'text-font':font('r'),'text-size':11},paint:{'text-color':'#555','text-halo-color':'#fff','text-halo-width':1.4}},
  {id:'aerial-lbl',type:'symbol',source:'o','source-layer':'aerial',minzoom:13,filter:['has','n'],layout:{'symbol-placement':'line','text-field':['get','n'],'text-font':font('i'),'text-size':11},paint:{'text-color':'#333','text-halo-color':'#fff','text-halo-width':1.4}},
  {id:'water-lbl',type:'symbol',source:'b','source-layer':'water_name',minzoom:9,filter:['==',['geometry-type'],'Point'],layout:{'text-field':NM,'text-font':font('i'),'text-size':12},paint:{'text-color':'#2d6ea8','text-halo-color':'#fff','text-halo-width':1.2}},
  {id:'water-lbl-l',type:'symbol',source:'b','source-layer':'water_name',minzoom:9,filter:['!=',['geometry-type'],'Point'],layout:{'symbol-placement':'line','text-field':NM,'text-font':font('i'),'text-size':12},paint:{'text-color':'#2d6ea8','text-halo-color':'#fff','text-halo-width':1.2}}
 ]};
const placeLayers=[
  {id:'peak',type:'symbol',source:'b','source-layer':'mountain_peak',minzoom:9,filter:['in',['get','class'],['literal',['peak','volcano']]],layout:{'text-field':['format','▲',{'font-scale':.8,'text-color':'#5b3a1e'},'\n',{},NM,{},['case',['>',['coalesce',['get','ele'],0],0],['concat','\n',['to-string',['get','ele']]],''],{'font-scale':.85}],'text-font':font('r'),'text-size':Z(9,10,14,12),'text-line-height':1.05,'symbol-sort-key':['-',5000,['coalesce',['get','ele'],0]],'text-padding':4,'text-anchor':'top','text-offset':[0,-.45]},paint:{'text-color':'#4a3524','text-halo-color':'rgba(255,255,255,.85)','text-halo-width':1.4}},
  {id:'place',type:'symbol',source:'b','source-layer':'place',filter:['in',['get','class'],['literal',['city','town','village','hamlet','isolated_dwelling']]],layout:{'text-field':NM,'text-font':['match',['get','class'],['city','town'],['literal',font('m')],['literal',font('r')]],'text-size':['match',['get','class'],'city',18,'town',15,'village',13,11],'symbol-sort-key':['match',['get','class'],'city',0,'town',1,'village',2,3],'text-padding':3},paint:{'text-color':['match',['get','class'],['city','town','village'],'#222','#444'],'text-halo-color':'rgba(255,255,255,.9)','text-halo-width':1.6}},
  {id:'state',type:'symbol',source:'b','source-layer':'place',minzoom:5.5,maxzoom:9.5,filter:['==',['get','class'],'state'],layout:{'text-field':NM,'text-font':font('i'),'text-size':Z(5.5,11,9,14),'text-transform':'uppercase','text-letter-spacing':.08,'text-max-width':8,'text-padding':6},paint:{'text-color':'#8a4f85','text-opacity':Z(5.5,.8,9,.6),'text-halo-color':'rgba(255,255,255,.85)','text-halo-width':1.5}},
  {id:'country',type:'symbol',source:'b','source-layer':'place',maxzoom:8,filter:['==',['get','class'],'country'],layout:{'text-field':NM,'text-font':font('m'),'text-size':Z(4,13,7,18),'text-transform':'uppercase','text-letter-spacing':.18,'text-max-width':8},paint:{'text-color':'#6b2a62','text-halo-color':'#fff','text-halo-width':2}}
];
// plaatsnamen en toppen boven de routes (de routes komen ervoor, zie rLagen in index.html)
style.layers.push(...placeLayers);
