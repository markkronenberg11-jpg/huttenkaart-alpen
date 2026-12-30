"""Maakt de lijst van alle hutten op alpenverein.at (ÖAV en DAV): /tmp/w/av/lijst.json = [{nr, url, naam, hoogte, soort, land, gebirge}]
en /tmp/w/av/av-hutten.csv voor type_regel.py. Alleen in de werkmap, niet in de repository.
Hutpagina's heten /huetten/<4 cijfers>.php. De server noemt bij een onbekende naam van 3 cijfers de bestaande
pagina's die er één teken van verschillen; zo vinden we alle nummers. Daarna per nummer de naam (paginatitel), en hoogte, soort (Kategorie I–III of sonstige), deelstaat en gebergte.
Eén verzoek per seconde, hervatbaar.  python3 tools/tabellen/av_lijst.py [werkmap]"""
import json, os, re, sys, time, urllib.error, urllib.request
W = sys.argv[1] if len(sys.argv) > 1 else '/tmp/w/av'
os.makedirs(W, exist_ok=True)
UA = {'User-Agent': 'hut-map-builder/0.1 (personal project)'}
BASIS = 'https://www.alpenverein.at'


class Geen(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a):
        return None


kaal = urllib.request.build_opener(Geen)


def haal(url, volg=True):
    time.sleep(1)
    r = urllib.request.Request(url, headers=UA)
    try:
        x = (urllib.request.urlopen if volg else kaal.open)(r, timeout=40)
        return x.status, x.headers, x.read().decode('utf-8', 'replace'), x.url
    except urllib.error.HTTPError as e:
        return e.code, e.headers, e.read().decode('utf-8', 'replace'), url


nrs_pad = f'{W}/nummers.json'
st = json.load(open(nrs_pad)) if os.path.exists(nrs_pad) else {'klaar': [], 'nrs': []}
nrs = set(st['nrs'])
for i in range(1000):
    k = f'{i:03d}'
    if k in st['klaar']:
        continue
    code, _, body, _ = haal(f'{BASIS}/huetten/{k}.php', volg=False)
    nrs |= set(re.findall(r'/huetten/(\d{4})\.php', body))
    st['klaar'].append(k)
    st['nrs'] = sorted(nrs)
    if i % 20 == 0:
        json.dump(st, open(nrs_pad, 'w'))
        print(k, len(nrs), flush=True)
json.dump(st, open(nrs_pad, 'w'))
print('nummers:', len(nrs), flush=True)

lijst_pad = f'{W}/lijst.json'
lijst = {x['nr']: x for x in json.load(open(lijst_pad))} if os.path.exists(lijst_pad) else {}
for n in sorted(nrs):
    if n in lijst:
        continue
    code, _, body, url = haal(f'{BASIS}/huetten/{n}.php')
    t = re.search(r'<title>([^<]*)', body)
    lijst[n] = {'nr': n, 'code': code, 'url': url, 'naam': (t.group(1).strip() if t else '')}
    if len(lijst) % 20 == 0:
        json.dump(list(lijst.values()), open(lijst_pad, 'w'), ensure_ascii=False, indent=0)
        print(n, len(lijst), flush=True)
json.dump(list(lijst.values()), open(lijst_pad, 'w'), ensure_ascii=False, indent=0)
print('namen:', len(lijst), flush=True)

# per hut de regel 'Seehöhe 1.504 m, Kategorie II, Steiermark, Ennstaler Alpen' (partnerbedrijven: 'sonstige')
for n, x in sorted(lijst.items()):
    if 'regel' in x:
        continue
    code, _, body, _ = haal(f'{BASIS}/huetten/{n}.php')
    m = re.search(r'Seeh(?:ö|&ouml;)he ([\d.]+) m, ([^,<]+), ([^,<]+)(?:, ([^<]+?))?\s*<', body)
    x['regel'] = m.group(0)[:-1].strip() if m else ''
    if m:
        x.update(hoogte=int(m.group(1).replace('.', '')), soort=m.group(2).strip(), land=m.group(3).strip(), gebirge=(m.group(4) or '').strip())
    if sum('regel' in y for y in lijst.values()) % 20 == 0:
        json.dump(list(lijst.values()), open(lijst_pad, 'w'), ensure_ascii=False, indent=0)
        print(n, flush=True)
# 'sonstige' zijn meestal partnerbedrijven (hotels, pensions), maar soms ook hutten van een sectie
for n, x in sorted(lijst.items()):
    if x.get('soort') != 'sonstige' or 'partner' in x:
        continue
    code, _, body, _ = haal(f'{BASIS}/huetten/{n}.php')
    x['partner'] = 'Partnerbetrieb' in body
    json.dump(list(lijst.values()), open(lijst_pad, 'w'), ensure_ascii=False, indent=0)
print('KLAAR', len(lijst), flush=True)

# en als tabel in de werkmap, voor type_regel.py (niet in de repository)
import csv
UIT = f'{W}/av-hutten.csv'
with open(UIT, 'w', newline='', encoding='utf-8') as f:
    w = csv.DictWriter(f, ['Nr', 'Naam', 'Hoogte', 'Soort', 'Partner', 'Land', 'Gebirge', 'Pad', 'Url'], lineterminator='\n')
    w.writeheader()
    for x in sorted(lijst.values(), key=lambda x: x['nr']):
        seg = x['url'].split('/')[3]
        w.writerow({'Nr': x['nr'], 'Naam': re.sub(r'\s*Österreichischer Alpenverein$', '', x['naam']).strip(), 'Hoogte': x.get('hoogte', ''),
                    'Soort': x.get('soort', ''), 'Partner': {True: 'ja', False: 'nee'}.get(x.get('partner'), ''), 'Land': x.get('land', ''), 'Gebirge': x.get('gebirge', ''),
                    'Pad': '' if seg == 'huetten' else seg, 'Url': x['url']})
print('geschreven:', UIT, flush=True)
