#!/usr/bin/env python3
"""Vult routes aan voor hutten die er door een buurhut geen enkele kregen.

route2.py gooide elke route weg die binnen 120 m langs een andere hut kwam. Staat er vlak bij een hut een
winterruimte, bijgebouw of dubbele invoer (de Dresdner Hütte met de Zollhütte op 91 m), dan viel zo elke route
van die hut weg. route2.py is verbeterd (BUUR), maar de hele berekening opnieuw draaien kan alleen met de
OSM-extracten en hoogtedata in /tmp/w. Dit script rekent intussen alleen die hutten na, met dezelfde
padenplanner als de site (router.js: paden uit o/ en wegen van OpenFreeMap, hoogte van Mapterhorn) in headless
Firefox, en past dezelfde regels toe als route2.py en build_data3.py (lengte, wegen, langs een andere hut, snoeien).

Gebruik (vanuit de hoofdmap, met een server: python3 -m http.server 8765):
  python3 tools/pipeline/routes_aanvullen.py                 # rekenen, tussenresultaat in /tmp/w/aanvul
  python3 tools/pipeline/routes_aanvullen.py --schrijf       # en de nieuwe routes achter routes.json zetten
Opties: --url http://localhost:8765/  --hut <id> (alleen deze hut)  --km 12  --max 15
Nodig: Firefox en het Python-pakket websockets. Het rekenen kan worden onderbroken en gaat daarna verder.
"""
import asyncio, json, math, os, subprocess, sys, tempfile, time, collections

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..'))
arg = lambda k, d: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
URL = arg('--url', 'http://localhost:8765/')
WERK = arg('--werk', '/tmp/w/aanvul')
KM = float(arg('--km', 12))       # buurhutten tot zoveel km hemelsbreed
MAXB = int(arg('--max', 15))      # hoogstens zoveel buurhutten per hut, de dichtste eerst
BUUR = 150                        # zelfde als BUUR in route2.py
os.makedirs(WERK, exist_ok=True)
RES = os.path.join(WERK, 'res.jsonl')

H = json.load(open(os.path.join(ROOT, 'huts.json'), encoding='utf-8'))
R = json.load(open(os.path.join(ROOT, 'routes.json')))
HM = {h['i']: h for h in H}
K = math.cos(math.radians(46.5))
def afst(a, b): return math.hypot((a['la'] - b['la']) * 111200, (a['lo'] - b['lo']) * 111200 * K)
raster = collections.defaultdict(list)
for h in H: raster[(int(h['la'] * 10), int(h['lo'] * 10))].append(h)
def bij(p, m):
    """hutten binnen m meter van punt p (dict met la, lo)"""
    a, b, n = int(p['la'] * 10), int(p['lo'] * 10), int(m / 7000) + 1
    return [h for x in range(a - n, a + n + 1) for y in range(b - n, b + n + 1) for h in raster.get((x, y), []) if afst(p, h) <= m]

n_r = collections.Counter(x for r in R for x in (r['a'], r['b']))
doel = [h for h in H if not n_r[h['i']] and any(o['i'] != h['i'] for o in bij(h, BUUR))]
if '--hut' in sys.argv: doel = [HM[arg('--hut', '')]]
buren = {h['i']: {o['i'] for o in bij(h, BUUR)} for h in H}
paren = []
for h in doel:
    for o in sorted((o for o in bij(h, KM * 1000) if o['i'] not in buren[h['i']]), key=lambda o: afst(h, o))[:MAXB]:
        k = tuple(sorted((h['i'], o['i'])))
        if k not in paren: paren.append(k)
klaar = {}
if os.path.exists(RES):
    for l in open(RES):
        x = json.loads(l); klaar[(x['a'], x['b'])] = x
print(len(doel), 'hutten zonder route met een buurhut binnen', BUUR, 'm;', len(paren), 'paren,', sum(p in klaar for p in paren), 'al gerekend', flush=True)

# ---- rekenen in de browser ----
JS_LADEN = r"""(async()=>{window.__BASE=%s;const src=await (await fetch(__BASE+'router.js')).text();
 // wegen en karrensporen zonder SAC-schaal tellen als T1, zoals in route2.py (anders als onbekend)
 const s1=src.replace('sl[e[3]]+=e[1];',"sl[!e[3]&&(e[4]==='road'||e[4]==='track')?1:e[3]]+=e[1];");if(s1===src)throw new Error('router.js is veranderd');(0,eval)(s1);
 // tweede kopie van de tegeldecoder die ook vlakken leest, voor de gletsjers
 (0,eval)(src.replace('(type!==2&&type!==1)||!geom','(type!==2&&type!==1&&type!==3)||!geom').replace('window.PathRouter={route,profile,snap,place,MAXKM};','window.__dec3=decode;'));
 const GT={};window.__gl=async(g)=>{const Z=13,n=2**Z,out=new Set();
  for(const [la,lo] of g){const x=(lo+180)/360*n,r=la*Math.PI/180,y=(1-Math.log(Math.tan(r)+1/Math.cos(r))/Math.PI)/2*n,k=Math.floor(x)+'/'+Math.floor(y);
   if(!GT[k])GT[k]=fetch(__BASE+'o/13/'+k+'.pbf').then(r=>r.ok?r.arrayBuffer():null).then(b=>b?(__dec3(b,['glacier']).glacier||null):null).catch(()=>null);
   const L=await GT[k];if(!L)continue;const px=(x-Math.floor(x))*L.ext,py=(y-Math.floor(y))*L.ext;
   for(const f of L.features){let inn=false;for(const ring of f.lines)for(let i=0,j=ring.length-1;i<ring.length;j=i++){const [xi,yi]=ring[i],[xj,yj]=ring[j];
     if((yi>py)!==(yj>py)&&px<(xj-xi)*(py-yi)/(yj-yi)+xi)inn=!inn}if(inn)return 1}}return 0};
 window.__reken=async(a,b)=>{try{const r=await PathRouter.route(a,b);const p=await PathRouter.profile(r.g,r.km);const gl=await __gl(r.g);
   return JSON.stringify({ok:1,g:r.g.map(q=>[+q[0].toFixed(5),+q[1].toFixed(5)]),km:r.km,T:r.T,vf:r.vf?1:0,unk:r.unk,road:r.road,up:p.up,dn:p.dn,p:p.p,gl})}
  catch(e){return JSON.stringify({ok:0,fout:String(e.message||e)})}};return 'ok'})()"""

async def browser(werk):
    import websockets
    prof = tempfile.mkdtemp()
    ff = subprocess.Popen(['firefox', '--headless', '--remote-debugging-port', '9335', '--profile', prof], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            try: ws = await websockets.connect('ws://127.0.0.1:9335/session', max_size=None); break
            except OSError: await asyncio.sleep(.3)
        n = 0
        async def cmd(m, p):
            nonlocal n; n += 1; i = n; await ws.send(json.dumps({'id': i, 'method': m, 'params': p}))
            while True:
                r = json.loads(await ws.recv())
                if r.get('id') == i:
                    if r.get('type') == 'error': raise RuntimeError(r)
                    return r['result']
        await cmd('session.new', {'capabilities': {}})
        ctx = (await cmd('browsingContext.create', {'type': 'tab'}))['context']
        async def ev(js):
            r = await cmd('script.evaluate', {'expression': js, 'target': {'context': ctx}, 'awaitPromise': True})
            if r.get('type') == 'exception': raise RuntimeError(r['exceptionDetails'].get('text'))
            return r['result'].get('value')
        async def laad():
            await cmd('browsingContext.navigate', {'context': ctx, 'url': URL + 'tools/', 'wait': 'complete'})
            await ev(JS_LADEN % json.dumps(URL))
        await laad()
        await werk(ev, laad)
    finally:
        ff.terminate()

async def werk(ev, laad):
    open_ = [p for p in paren if p not in klaar]
    f = open(RES, 'a'); t0 = time.time()
    for n in range(0, len(open_), 4):
        if n and n % 200 == 0: await laad()  # tegelgeheugen van de pagina leegmaken
        groep = open_[n:n + 4]
        js = '(async()=>JSON.stringify(await Promise.all([' + ','.join(
            f'__reken([{HM[a]["lo"]},{HM[a]["la"]}],[{HM[b]["lo"]},{HM[b]["la"]}])' for a, b in groep) + '])))()'
        for (a, b), s in zip(groep, json.loads(await ev(js))):
            x = json.loads(s); x.update(a=a, b=b); klaar[(a, b)] = x; f.write(json.dumps(x) + '\n')
        f.flush()
        print(f'{n + len(groep)}/{len(open_)}  {time.time() - t0:.0f} s', flush=True)

if any(p not in klaar for p in paren):
    asyncio.run(browser(werk))

# ---- dezelfde regels als route2.py en build_data3.py ----
def tijd(km, up, dn):
    h = km / 4; v = up / 300 + dn / 500
    return max(h, v) + min(h, v) / 2
nieuw = []; waarom = collections.Counter()
for (a, b) in paren:
    x = klaar.get((a, b))
    if not x or not x['ok']: waarom['geen pad' if x else 'niet gerekend'] += 1; continue
    if x['km'] < .2 or x['km'] > 26: waarom['te kort of te lang'] += 1; continue
    if x['road'] > .5: waarom['meer dan de helft weg'] += 1; continue
    vrij = buren[a] | buren[b]
    if any(o['i'] not in vrij for q in x['g'][1:-1] for o in bij({'la': q[0], 'lo': q[1]}, 120)):
        waarom['langs een andere hut'] += 1; continue
    km = round(x['km'], 2)
    nieuw.append(dict(a=a, b=b, km=km, up=x['up'], dn=x['dn'], tab=round(tijd(km, x['up'], x['dn']), 2), tba=round(tijd(km, x['dn'], x['up']), 2),
                      T=x['T'], unk=round(x['unk'], 2), gl=x['gl'], vf=x['vf'], g=x['g'], p=x['p']))
# snoeien zoals build_data3.py: weg als het via een gezamenlijke buurhut duidelijk sneller kan, of langer dan 9 uur
t = {}; adj = collections.defaultdict(set)
for r in R + nieuw:
    v = min(r['tab'], r['tba']); t[(r['a'], r['b'])] = t[(r['b'], r['a'])] = min(v, t.get((r['a'], r['b']), 99)); adj[r['a']].add(r['b']); adj[r['b']].add(r['a'])
houd = [r for r in nieuw if min(r['tab'], r['tba']) <= 9 and not any(max(t[(r['a'], c)], t[(c, r['b'])]) < min(r['tab'], r['tba']) * .85 for c in adj[r['a']] & adj[r['b']])]
waarom['gesnoeid'] = len(nieuw) - len(houd)

def dp(p, tol):  # Douglas-Peucker in graden, zoals shapely simplify in build_data3.py
    if len(p) < 3: return p
    keep = [False] * len(p); keep[0] = keep[-1] = True; st = [(0, len(p) - 1)]
    while st:
        a, b = st.pop(); (ay, ax), (by, bx) = p[a], p[b]; dx, dy = bx - ax, by - ay; L = math.hypot(dx, dy); m = 0; mi = 0
        for i in range(a + 1, b):
            y, x = p[i][0] - ay, p[i][1] - ax; d = abs(x * dy - y * dx) / L if L > 1e-12 else math.hypot(x, y)
            if d > m: m, mi = d, i
        if m > tol: keep[mi] = True; st += [(a, mi), (mi, b)]
    return [q for q, k in zip(p, keep) if k]
def enc(x, i):
    gg = []; pa = pb = 0
    for la, lo in dp(x['g'], .00012):
        a = round(la * 1e5); b = round(lo * 1e5); gg += [a - pa, b - pb]; pa, pb = a, b
    pp = x['p']; n = len(pp); pp = [pp[round(k * (n - 1) / 59)] for k in range(60)] if n > 60 else pp
    e = []; pe = 0
    for _, v in pp: v = int(v); e.append(v - pe); pe = v
    return dict(id=i, a=x['a'], b=x['b'], km=x['km'], up=x['up'], dn=x['dn'], tab=x['tab'], tba=x['tba'], T=x['T'], unk=x['unk'], gl=x['gl'], vf=x['vf'], g=gg, e=e)
al = {tuple(sorted((r['a'], r['b']))) for r in R}
houd = [r for r in houd if tuple(sorted((r['a'], r['b']))) not in al]
i0 = max(r['id'] for r in R) + 1
RR = [enc(x, i0 + k) for k, x in enumerate(houd)]
geholpen = {x for r in RR for x in (r['a'], r['b'])} & {h['i'] for h in doel}
print(len(RR), 'nieuwe routes;', len(geholpen), 'van de', len(doel), 'hutten hebben er nu een;', dict(waarom))
json.dump(RR, open(os.path.join(WERK, 'nieuw.json'), 'w'), separators=(',', ':'))
if '--schrijf' in sys.argv:
    json.dump(R + RR, open(os.path.join(ROOT, 'routes.json'), 'w'), separators=(',', ':'))
    print('routes.json:', len(R), '+', len(RR))
