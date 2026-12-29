"""Zet de tabellen van een land om naar info.json voor de kaart. Alleen wat we weten komt mee; leeg blijft leeg.
  python3 tools/tabellen/naar_kaart.py <map met de tabellen> <map van de site> AT
info.json: {hut-id: {c: soort, o: open, p: overnachting, hp: halfpension, r: [link|mail|telefoon], v: reserveren via,
  t: opmerking, b: bron, d: nagekeken op, w: website ('' = weg), wr: 1 winterruimte, img/ic/iu: foto}}"""
import csv, json, pathlib, re, sys
T, SITE, LAND = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
MND = dict(jan='januari', feb='februari', mrt='maart', apr='april', mei='mei', jun='juni', jul='juli', aug='augustus', sep='september', okt='oktober', nov='november', dec='december')
SOORT = {'berghut': 'b', 'alm met slaapplaats': 'm', 'alm zonder slaapplaats': 'z', 'onbemand': 'o', 'slapen onbekend': 's'}
# opmerkingen die voor onszelf zijn en niet voor bezoekers van de kaart
INTERN = re.compile(r'navragen|nakijken|niet gevonden|overnemen|opvragen|op de kaart|mogelijk dubbel|automatisch te lezen|gokreclame|gehackt|deze bron|'
                    r'slapen is niet bekend|winterruimte|niet op de website|over slapen staat|OpenStreetMap|gevonden websites|bronnen spreken|bezoeker|noemt ze niet|noemt alleen|'
                    r'\d\d:\d\d|\boff\b|\bclosed\b|is niet bekend|Wikimedia|noemt de sluiting|deels bewaard', re.I)

def open_tekst(o):
    if o in ('', 'gesloten', 'hele jaar'):
        return o
    d = []
    for x in o.split(', '):
        m = x.split('–')
        d.append(MND[m[0]] if len(m) == 1 else f'{MND[m[0]]} tot en met {MND[m[1]]}')
    return ' en '.join(d)

H = {h['i']: h for h in json.load(open(SITE / 'huts.json', encoding='utf-8'))}
F = {r['Id']: r for f in (T / 'fotos').glob(f'{LAND}-*.csv') for r in csv.DictReader(open(f, encoding='utf-8'))}
uit = {}; tel = {}
for f in sorted((T / 'hutten').glob(f'{LAND}-*.csv')):
    for r in csv.DictReader(open(f, encoding='utf-8')):
        h = H[r['Id']]; x = {}
        s = 'g' if r['Type'] == 'geen slaapplaats' and r['Categorie'] == 'anders' else SOORT.get(r['Categorie'])
        if s: x['c'] = s
        if r['Nagekeken op']:
            if r['Open']: x['o'] = open_tekst(r['Open'])
            if r['Type'] != 'geen slaapplaats':
                if r['Richtprijs overnachting'].startswith('€'): x['p'] = r['Richtprijs overnachting']
                if r['Richtprijs halfpension']: x['hp'] = r['Richtprijs halfpension']
            if r['Reserveren']: x['r'] = [y for y in re.split(r' · |; ', r['Reserveren']) if y]
            if r['Reserveren via'] == 'aanvraagformulier': x['v'] = 1
            t = '; '.join(y.strip() for y in r['Opmerking'].split(';') if y.strip() and not INTERN.search(y))
            if t: x['t'] = t[0].upper() + t[1:]
            b = re.search(r'https?://\S+', r['Bron'].split('foto:')[0])
            if b: x['b'] = b[0]
            if 'heeft een winterruimte' in r['Opmerking'] and h.get('wr') != 'yes': x['wr'] = 1
            x['d'] = r['Nagekeken op']
            if r['Website'] != h.get('w', ''): x['w'] = r['Website']
        p = F.get(r['Id'])
        if p and (SITE / 'img' / f"{r['Id']}.webp").exists():
            x.update(img=2, ic=f"{p['Maker']} · {p['Licentie']}", iu=p['Foto'])
        if x: uit[r['Id']] = x
        for k in x: tel[k] = tel.get(k, 0) + 1
json.dump(uit, open(SITE / 'info.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'), sort_keys=True)
print(len(uit), 'hutten', tel)
