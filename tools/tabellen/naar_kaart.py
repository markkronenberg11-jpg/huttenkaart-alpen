"""Zet de tabellen van een land om naar info.json voor de kaart. Alleen wat we weten komt mee; leeg blijft leeg.
  python3 tools/tabellen/naar_kaart.py <map met de tabellen> <map van de site> AT
info.json: {hut-id: {c: soort, o: open, p: overnachting, hp: halfpension, r: [link|mail|telefoon], v: reserveren via,
  t: opmerking, b: bron, ob: bron van de maanden als die anders is, d: nagekeken op, w: website ('' = weg), wr: 1 winterruimte, img/ic/iu: foto}}
Van hutten buiten dit land gaan alleen de openingsmaanden mee (o, ob en t), en alleen als de bron erbij staat ("open: <link>" in Bron)
of als de hut in openingsmaanden-overig.csv staat."""
import csv, json, pathlib, re, sys
T, SITE, LAND = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2]), sys.argv[3]
MND = dict(jan='januari', feb='februari', mrt='maart', apr='april', mei='mei', jun='juni', jul='juli', aug='augustus', sep='september', okt='oktober', nov='november', dec='december')
def soort(r):
    """b berghut, m alm met slaapplaats, z alm zonder, o onbemand, g andere plek zonder slaapplaats, s slapen onbekend"""
    if r['Type'] == 'onbemand': return 'o'
    if r['Slapen'] == 'false': return 'z' if r['Type'] == 'alm' else 'g'
    if r['Type'] == 'anders': return ''
    return {'berghut': 'b', 'alm': 'm'}.get(r['Type'], 's') if r['Slapen'] else 's'
# opmerkingen die voor onszelf zijn en niet voor bezoekers van de kaart
INTERN = re.compile(r'navragen|nakijken|niet gevonden|overnemen|opvragen|op de kaart|mogelijk dubbel|automatisch te lezen|gokreclame|gehackt|oude website|link weg|deze bron|'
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
F = {r['ID']: r for f in (T / 'fotos').glob(f'{LAND}-*.csv') for r in csv.DictReader(open(f, encoding='utf-8'))}
E = {r['ID']: r for r in csv.DictReader(open(pathlib.Path(__file__).with_name('kaart-extra.csv'), encoding='utf-8'))}
uit = {}; tel = {}
for f in sorted((T / 'hutten').glob(f'{LAND}-*.csv')):
    for r in csv.DictReader(open(f, encoding='utf-8')):
        h = H[r['ID']]; x = {}
        s = soort(r); e = E.get(r['ID'], {'Boekingslink': '', 'Opmerking': ''})
        if s: x['c'] = s
        if r['Nagekeken op']:
            if r['Open']: x['o'] = open_tekst(r['Open'])
            if r['Slapen'] != 'false':
                if r['Richtprijs overnachting'].startswith('€'): x['p'] = r['Richtprijs overnachting']
                if r['Richtprijs halfpension'] not in ('', '-'): x['hp'] = r['Richtprijs halfpension']
            c = [y for k in (e['Boekingslink'], r['Mail'], r['Telefoon']) for y in re.split(r' · |; ', k) if y] or ['niet nodig'] * (r['Reserveren via'] == 'niet nodig')
            if c: x['r'] = c
            if r['Reserveren via'] == 'aanvraagformulier': x['v'] = 1
            t = '; '.join(y.strip() for y in e['Opmerking'].split(';') if y.strip() and not INTERN.search(y))
            if t: x['t'] = t[0].upper() + t[1:]
            b = re.search(r'https?://\S+', r['Bron'].split('foto:')[0])
            if b: x['b'] = b[0]
            ob = re.search(r'(?:^| · )open: (https?://\S+)', r['Bron'])
            if ob and r['Open'] and (not b or ob[1] != b[0]): x['ob'] = ob[1]
            if 'heeft een winterruimte' in e['Opmerking'] and h.get('wr') != 'yes': x['wr'] = 1
            x['d'] = r['Nagekeken op']
            if r['Website'] != h.get('w', ''): x['w'] = r['Website']
        p = F.get(r['ID'])
        if p and (SITE / 'img' / f"{r['ID']}.webp").exists():
            x.update(img=2, ic=f"{p['Maker']} · {p['Licentie']}", iu=p['Foto'])
        if x: uit[r['ID']] = x
        for k in x: tel[k] = tel.get(k, 0) + 1
# de andere landen: alleen de openingsmaanden waar een bron bij staat
def maanden(i, naam, o, bron, opm):
    if i not in H:
        print('niet in huts.json:', i, naam); return
    t = '; '.join(y.strip() for y in opm.split(';') if y.strip() and not INTERN.search(y))
    uit[i] = {'o': open_tekst(o), 'ob': bron, **({'t': t[0].upper() + t[1:]} if t else {})}
    tel['maanden elders'] = tel.get('maanden elders', 0) + 1
for f in sorted((T / 'hutten').glob('*.csv')):
    if f.name.startswith(LAND + '-'): continue
    for r in csv.DictReader(open(f, encoding='utf-8')):
        ob = re.search(r'(?:^| · )open: (https?://\S+)', r['Bron'])
        if ob and r['Open']: maanden(r['ID'], r['Naam'], r['Open'], ob[1], E.get(r['ID'], {'Opmerking': ''})['Opmerking'])
if (T / 'openingsmaanden-overig.csv').exists():
    for r in csv.DictReader(open(T / 'openingsmaanden-overig.csv', encoding='utf-8')):
        maanden(r['ID'], r['Naam'], r['Open'], r['Bron'], r['Opmerking'])
json.dump(uit, open(SITE / 'info.json', 'w', encoding='utf-8'), ensure_ascii=False, separators=(',', ':'), sort_keys=True)
print(len(uit), 'hutten', tel)
