"""Haalt de nieuwe vrije foto's uit tabellen/fotos/ op voor de kaart: 500 px, webp, in img/<hut-id>.webp. Hervatbaar.
  python3 tools/tabellen/kaart_fotos.py <map met de tabellen> <map img>"""
import csv, io, sys, time, pathlib, urllib.parse, urllib.request, urllib.error
from PIL import Image, ImageOps
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1] / 'fotos'))
from wm_api import get
T, IMG = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
UA = {'User-Agent': 'hut-map-builder/0.1 (personal project)'}
w = [(r['ID'], urllib.parse.unquote(r['Foto'].split('File:')[1])) for f in sorted((T / 'fotos').glob('*.csv')) for r in csv.DictReader(open(f, encoding='utf-8'))]
w = [x for x in w if not (IMG / f'{x[0]}.webp').exists() and not (IMG / f'{x[0]}.jpg').exists()]
print('te doen', len(w), flush=True)
mini = {}
for a in range(0, len(w), 50):
    q = get('commons.wikimedia.org', action='query', titles='|'.join('File:' + t.replace('_', ' ') for _, t in w[a:a + 50]), prop='imageinfo', iiprop='url', iiurlwidth='500')['query']
    for p in q['pages']:
        if 'imageinfo' in p: mini[p['title'][5:]] = p['imageinfo'][0].get('thumburl') or p['imageinfo'][0]['url']
for i, t in w:
    u = mini.get(t.replace('_', ' '))
    if not u: print('niet gevonden', i, t, flush=True); continue
    for k in range(10):
        time.sleep(1.1)
        try:
            b = urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=60).read()
            im = ImageOps.exif_transpose(Image.open(io.BytesIO(b))).convert('RGB'); im.thumbnail((500, 500))
            im.save(IMG / f'{i}.webp', 'WEBP', quality=50, method=6); print('ok', i, flush=True); break
        except urllib.error.HTTPError as e:
            print(i, e.code, e.headers.get('retry-after'), flush=True)
            if e.code not in (429, 503): break
            time.sleep(min(int(e.headers.get('retry-after') or 10), 60) + 1)
        except Exception as e:
            print(i, str(e)[:80], flush=True); time.sleep(3)
print('KLAAR', flush=True)
