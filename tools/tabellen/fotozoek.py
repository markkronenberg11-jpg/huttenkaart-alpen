"""Zoekt voor hutten zonder foto kandidaten op Wikimedia Commons: foto's binnen 400 m en foto's met de naam in de titel.
  python3 tools/tabellen/fotozoek.py tabellen/hutten/AT-Tirol.csv      Hervatbaar; uitvoer /tmp/w/foto/zoek.json
Houdt zich aan de limiet van Wikimedia (zie tools/fotos/wm_api.py). De keuze maken we daarna met de hand."""
import csv, json, os, pathlib, re, sys
R = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(R / 'tools/fotos'))
from wm_api import get
F = '/tmp/w/foto/zoek.json'
uit = json.load(open(F)) if os.path.exists(F) else {}
plek = {h['i']: h for h in json.load(open(R / 'huts.json'))}
rs = [r for r in csv.DictReader(open(sys.argv[1], encoding='utf-8')) if r['Foto'] != 'ja']
rs.sort(key=lambda r: (r['Type'] == 'onbemand', not r['Website']))
for r in rs:
    if r['ID'] in uit:
        continue
    h = plek[r['ID']]
    naam = re.sub(r'[/()\-–"]', ' ', r['Naam'].split(' / ')[0])
    q = get('commons.wikimedia.org', action='query', list='geosearch|search', gscoord=f"{h['la']}|{h['lo']}", gsradius='400', gslimit='30',
            gsnamespace='6', srsearch=f'intitle:"{naam}"', srnamespace='6', srlimit='15')['query']
    uit[r['ID']] = {'naam': r['Naam'], 'geo': [[x['title'], round(x['dist'])] for x in q.get('geosearch', [])],
                    'titel': [x['title'] for x in q.get('search', [])]}
    json.dump(uit, open(F + '~', 'w'), ensure_ascii=False)
    os.replace(F + '~', F)
print('KLAAR', len(uit), flush=True)
