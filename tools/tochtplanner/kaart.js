// Maakt de achtergrondkaart van de proef (kaart.webp) met de stijl van de echte kaart, zonder hutten en routes.
//   python3 -m http.server 8765   en dan   node tools/tochtplanner/kaart.js
const fs=require('fs'),path=require('path'),{chromium}=require('playwright');
const Z=12,VAK=[11.05,46.93,11.44,47.20]; // zuidwest, noordoost
const X=lo=>(lo+180)/360*2**Z*512,Y=la=>{const r=la*Math.PI/180;return(1-Math.log(Math.tan(r)+1/Math.cos(r))/Math.PI)/2*2**Z*512};
(async()=>{const w=Math.round(X(VAK[2])-X(VAK[0])),h=Math.round(Y(VAK[1])-Y(VAK[3]));console.log(w,h);
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:w,height:h},deviceScaleFactor:1.5});
 p.on('pageerror',e=>console.log(e.message));
 await p.goto((process.argv[2]||'http://localhost:8765/')+'README.md');
 await p.setContent('<base href="http://localhost:8765/schets/"><link rel=stylesheet href="../maplibre-gl.css"><style>body{margin:0}#m{position:fixed;inset:0}</style><div id=m></div>');
 await p.addScriptTag({url:'/maplibre-gl.js'});await p.addScriptTag({url:'/mlcontour.js'});
 let s=fs.readFileSync(path.join(__dirname,'../../schets/stijl.js'),'utf8').replace("new URL('../',location.href).href","location.origin+'/'");
 await p.addScriptTag({content:s+';window.__stijl=style'});
 await p.evaluate(([c,Z])=>new Promise(ok=>{const m=window.m=new maplibregl.Map({container:'m',style:__stijl,center:c,zoom:Z,interactive:false,attributionControl:false,preserveDrawingBuffer:true,fadeDuration:0,pixelRatio:1.5,maxCanvasSize:[8192,8192]});m.once('idle',ok);setTimeout(ok,90000)}),[[(VAK[0]+VAK[2])/2,(()=>{const y=(Y(VAK[1])+Y(VAK[3]))/2/2**Z/512;return Math.atan(Math.sinh(Math.PI*(1-2*y)))*180/Math.PI})()],Z]);
 const png=await p.screenshot({timeout:120000});
 const q=await b.newPage();const u=await q.evaluate(async d=>{const i=await createImageBitmap(await(await fetch('data:image/png;base64,'+d)).blob());const c=new OffscreenCanvas(i.width,i.height);c.getContext('2d').drawImage(i,0,0);const r=await c.convertToBlob({type:'image/webp',quality:.72});const a=new Uint8Array(await r.arrayBuffer());let s='';for(let k=0;k<a.length;k+=8192)s+=String.fromCharCode(...a.subarray(k,k+8192));return btoa(s)},png.toString('base64'));
 const f=path.join(__dirname,'../../proef/willekeurige-tocht/kaart.webp');fs.writeFileSync(f,Buffer.from(u,'base64'));console.log(fs.statSync(f).size/1e6,'MB');await b.close()})();
