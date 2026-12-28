#!/usr/bin/env python3
"""Meet hoe soepel de kaart laadt en beweegt (issue #23).

Gebruik:  python3 tools/tests/meet.py [url] [--keer N]
Standaard-url: http://localhost:8766/ (start zelf een server in de repo op die poort).

Nodig: Firefox en het Python-pakket `websockets`. Firefox draait headless via WebDriver BiDi,
dus zonder Node of Playwright. Headless Firefox tekent vaak zonder grafische kaart: de getallen
zijn alleen onderling te vergelijken (voor en na een wijziging op dezelfde computer).

Meet:
- laden: tijd tot de hutten op de kaart staan, en hoeveel data er binnenkwam;
- slepen: echte muisbewegingen over de kaart bij zoom 11 (Stubaier Alpen), beeldjes per seconde
  en de langste hapering;
- zoomen: van zoom 9 naar 13 en terug, idem.
"""
import asyncio, json, subprocess, sys, tempfile, time, shutil

URL = next((a for a in sys.argv[1:] if a.startswith('http')), 'http://localhost:8766/')
KEER = int(sys.argv[sys.argv.index('--keer') + 1]) if '--keer' in sys.argv else 1
PORT = 9334

KLAAR = r"""(async()=>{const t0=performance.now();
 while(!(window.__map&&window.__map.getSource('huts')&&(window.__map.getSource('huts')._data?.features?.length||window.__map.getSource('huts')._data?.geojson?.features?.length)))await new Promise(r=>setTimeout(r,50));
 const nav=performance.getEntriesByType('navigation')[0],res=performance.getEntriesByType('resource');
 const kb=res.reduce((a,r)=>a+(r.transferSize||0),0)/1024,js=res.filter(r=>/\.json/.test(r.name)).map(r=>r.name.split('/').pop()+':'+Math.round(r.transferSize/1024)+'kB/'+Math.round(r.duration)+'ms');
 return JSON.stringify({hutten_ms:Math.round(performance.now()),kB:Math.round(kb),json:js})})()"""

# beeldjes tellen tot stop() wordt aangeroepen
START = r"""(()=>{window.__f=[];let last=performance.now();window.__on=true;
 const tick=t=>{window.__f.push(t-last);last=t;if(window.__on)requestAnimationFrame(tick)};requestAnimationFrame(tick);return 'ok'})()"""
STOP = r"""(()=>{window.__on=false;const f=window.__f.slice(2).sort((a,b)=>a-b),n=f.length,s=f.reduce((a,b)=>a+b,0);
 return JSON.stringify({fps:Math.round(1000*n/s),p95_ms:Math.round(f[Math.floor(n*.95)]||0),max_ms:Math.round(f[n-1]||0),lang:f.filter(x=>x>50).length})})()"""
IDLE = r"""new Promise(r=>{let n=0;const w=()=>{if(window.__map.loaded()&&!window.__map.isMoving()){if(++n>5)return r('idle')}else n=0;setTimeout(w,100)};w()})"""


async def main():
    import websockets
    prof = tempfile.mkdtemp()
    ff = subprocess.Popen(['firefox', '--headless', '--width', '1360', '--height', '850',
                           '--remote-debugging-port', str(PORT), '--profile', prof],
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(50):
            try:
                ws = await websockets.connect(f'ws://127.0.0.1:{PORT}/session', max_size=None); break
            except OSError:
                await asyncio.sleep(.2)
        n = 0

        async def cmd(m, p):
            nonlocal n; n += 1; await ws.send(json.dumps({'id': n, 'method': m, 'params': p}))
            while True:
                r = json.loads(await ws.recv())
                if r.get('id') == n:
                    if r.get('type') == 'error': raise RuntimeError(r)
                    return r['result']

        async def ev(js):
            r = await cmd('script.evaluate', {'expression': js, 'target': {'context': ctx}, 'awaitPromise': True})
            if r.get('type') == 'exception': raise RuntimeError(r['exceptionDetails'].get('text'))
            return r['result'].get('value')

        await cmd('session.new', {'capabilities': {}})
        for k in range(KEER):
            ctx = (await cmd('browsingContext.create', {'type': 'tab'}))['context']
            await cmd('browsingContext.setViewport', {'context': ctx, 'viewport': {'width': 1360, 'height': 850}})
            await cmd('browsingContext.navigate', {'context': ctx, 'url': URL, 'wait': 'interactive'})
            await asyncio.sleep(.3)
            uit = {"laden": json.loads(await ev(KLAAR))}
            await ev("(window.__map.jumpTo({center:[11.23,47.03],zoom:11}),1)"); await ev(IDLE)
            # slepen met de muis: 3 keer heen en weer
            await ev(START)
            acts = [{'type': 'pointerMove', 'x': 500, 'y': 450}, {'type': 'pointerDown', 'button': 0}]
            for rep in range(3):
                for i in range(40): acts.append({'type': 'pointerMove', 'x': 500 + (i + 1) * 8, 'y': 450 + (i + 1) * 3, 'duration': 16})
                for i in range(40): acts.append({'type': 'pointerMove', 'x': 820 - (i + 1) * 8, 'y': 570 - (i + 1) * 3, 'duration': 16})
            acts.append({'type': 'pointerUp', 'button': 0})
            await cmd('input.performActions', {'context': ctx, 'actions': [{'type': 'pointer', 'id': 'm', 'parameters': {'pointerType': 'mouse'}, 'actions': acts}]})
            uit['slepen'] = json.loads(await ev(STOP))
            # muis bewegen zonder te slepen (hover)
            await ev(IDLE); await ev(START)
            acts = [{'type': 'pointerMove', 'x': 300 + (i % 60) * 12, 'y': 300 + (i // 60) * 80, 'duration': 16} for i in range(240)]
            await cmd('input.performActions', {'context': ctx, 'actions': [{'type': 'pointer', 'id': 'm', 'parameters': {'pointerType': 'mouse'}, 'actions': acts}]})
            uit['muis'] = json.loads(await ev(STOP))
            # zoomen
            await ev("(window.__map.jumpTo({center:[11.23,47.03],zoom:9}),1)"); await ev(IDLE); await ev(START)
            await ev("new Promise(r=>{window.__map.once('moveend',()=>r(1));window.__map.easeTo({zoom:13,duration:4000})})")
            await ev("new Promise(r=>{window.__map.once('moveend',()=>r(1));window.__map.easeTo({zoom:9,duration:4000})})")
            uit['zoomen'] = json.loads(await ev(STOP))
            print(json.dumps(uit, ensure_ascii=False))
            await cmd('browsingContext.close', {'context': ctx})
    finally:
        ff.terminate(); ff.wait(); shutil.rmtree(prof, ignore_errors=True)

asyncio.run(main())
