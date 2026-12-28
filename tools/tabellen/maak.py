"""Eenmalig: vult tabellen/hutten/*.csv vanuit huts.json en prices.json. Daarna met de hand (of met Claude) bijhouden
en bijwerken.py draaien. Weigert als de tabellen er al zijn, zodat ingevuld werk niet verloren gaat.

Nodig: shapely, en in /tmp/w:
  nuts/n2.json, nuts/n3.json  Eurostat GISCO, NUTS 2024 1:1M, 4326, niveau 2 en 3
  nom.json                    Nominatim reverse voor hutten binnen 300 m van een grens: {hut-id: address}
  wd.json                     Wikidata: berghutten met P4552 (gebergte) en P625 (coördinaat)
"""
import collections, json, math, re, sys, unicodedata
from shapely import transform
from shapely.geometry import Point, shape
from shapely.strtree import STRtree
from gemeen import HUTTEN, KOL, LAND, ROOT, schrijf, slug

W = '/tmp/w/'
if HUTTEN.exists() and '--opnieuw' not in sys.argv:
    sys.exit('tabellen/hutten bestaat al; --opnieuw overschrijft al het ingevulde werk')
huts = json.load(open(ROOT / 'huts.json'))
prijzen = json.load(open(ROOT / 'prices.json'))
nom = json.load(open(W + 'nom.json'))
OSM_DATUM, PRIJS_DATUM = '2026-12-23', '2026-12-27'

# --- provincie
NL = {'Kärnten': 'Karinthië', 'Niederösterreich': 'Neder-Oostenrijk', 'Oberösterreich': 'Opper-Oostenrijk', 'Steiermark': 'Stiermarken',
      'Valais / Wallis': 'Wallis', 'Bern / Berne': 'Bern', 'Fribourg / Freiburg': 'Fribourg', 'Graubünden / Grigioni / Grischun': 'Graubünden',
      'Valle d’Aosta/Vallée d’Aoste': "Valle d'Aosta", 'Bolzano-Bozen': 'Bolzano (Zuid-Tirol)'}
ISO = {'AT-2': 'AT21', 'AT-3': 'AT12', 'AT-4': 'AT31', 'AT-5': 'AT32', 'AT-6': 'AT22', 'AT-7': 'AT33', 'AT-8': 'AT34', 'AT-1': 'AT11',
       'CH-VD': 'CH011', 'CH-VS': 'CH012', 'CH-BE': 'CH021', 'CH-FR': 'CH022', 'CH-GL': 'CH051', 'CH-AR': 'CH053', 'CH-AI': 'CH054',
       'CH-SG': 'CH055', 'CH-GR': 'CH056', 'CH-LU': 'CH061', 'CH-UR': 'CH062', 'CH-SZ': 'CH063', 'CH-OW': 'CH064', 'CH-NW': 'CH065', 'CH-TI': 'CH070',
       'FR-01': 'FRK21', 'FR-26': 'FRK23', 'FR-38': 'FRK24', 'FR-73': 'FRK27', 'FR-74': 'FRK28', 'FR-04': 'FRL01', 'FR-05': 'FRL02', 'FR-06': 'FRL03',
       'FR-83': 'FRL05', 'FR-84': 'FRL06', 'IT-TO': 'ITC11', 'IT-VC': 'ITC12', 'IT-BI': 'ITC13', 'IT-VB': 'ITC14', 'IT-NO': 'ITC15', 'IT-CN': 'ITC16',
       'IT-23': 'ITC20', 'IT-AO': 'ITC20', 'IT-IM': 'ITC31', 'IT-SV': 'ITC32', 'IT-VA': 'ITC41', 'IT-CO': 'ITC42', 'IT-LC': 'ITC43', 'IT-SO': 'ITC44',
       'IT-BG': 'ITC46', 'IT-BS': 'ITC47', 'IT-BZ': 'ITH10', 'IT-TN': 'ITH20', 'IT-VR': 'ITH31', 'IT-VI': 'ITH32', 'IT-BL': 'ITH33', 'IT-TV': 'ITH34',
       'IT-PN': 'ITH41', 'IT-UD': 'ITH42'}
# prices.json wijst bij deze hutten naar de prijspagina van een andere hut (nagekeken op de link, 2026-12-28)
FOUTE_PRIJS = {'Sepp-Sollner-Hütte', 'Stuttgarter Hütte', 'Schwabenhaus', 'Bivacco Carlo Valli', 'Chalet du Drizon', "Chalet d'Aigue Faru",
               'Eiger-Ostegghütte', 'Nauderer Hütte', 'Hochlandhütte', 'Duisburger Hütte', 'Fidelitas Hütte'}
km = lambda a: a * [77.2, 111.2]
vlak, naam = [], {}
for niv in (2, 3):
    for f in json.load(open(f'{W}nuts/n{niv}.json'))['features']:
        p = f['properties']
        if (p['CNTR_CODE'] == 'AT') == (niv == 2) and p['CNTR_CODE'] in ('AT', 'CH', 'IT', 'FR', 'DE', 'LI', 'SI'):
            g = shape(f['geometry'])
            if g.bounds[2] > 4 and g.bounds[0] < 17 and g.bounds[1] < 49.5 and g.bounds[3] > 43:
                vlak.append((p['NUTS_ID'], transform(g, km)))
                n = p['NUTS_NAME'].strip()
                naam[p['NUTS_ID']] = NL.get(n, n)
boom = STRtree([v[1] for v in vlak])
BUITEN = {'DE': 'Duitsland', 'SI': 'Slovenië', 'LI': 'Liechtenstein'}


def provincie(h):
    """(landcode, provincie). Vlak bij een grens telt de preciezere grens van OpenStreetMap (Nominatim)."""
    a = nom.get(h['i'])
    if a:
        for k in ('ISO3166-2-lvl6', 'ISO3166-2-lvl4'):
            if a.get(k) in ISO:
                return a['country_code'].upper(), naam[ISO[a[k]]]
        if a.get('country_code', '').upper() in BUITEN:
            return a['country_code'].upper(), a.get('state') or a.get('county') or ''
        sys.exit(f'onbekend gebied: {h["n"]} {a}')
    q = Point(h['lo'] * 77.2, h['la'] * 111.2)
    for i in boom.query(q):
        if vlak[i][1].contains(q):
            return vlak[i][0][:2], naam[vlak[i][0]]
    sys.exit(f'geen provincie: {h["n"]}')


# --- openingsmaanden uit de OSM-tag opening_hours; alleen als er echt maanden in staan
MND = 'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()
NLM = 'jan feb mrt apr mei jun jul aug sep okt nov dec'.split()
M1 = r'(?:20\d\d )?(' + '|'.join(MND) + r')(?![a-z])(?: ?(\d{1,2})\b(?!:))?'
BEREIK = re.compile(M1 + r'(?: ?[-–] ?(?:' + M1 + r'|(\d{1,2})\b(?!:)))?')


def maanden(oh):
    t = re.sub(r'"[^"]*"', '', oh).replace('Mai', 'May').strip()
    t = re.sub(r'\b(mid|end of|(Mo|Tu|We|Th|Fr|Sa|Su)\[-?\d\])\s*', '', t, flags=re.I)
    t = re.sub(r'\s+-', '-', t)
    if re.search(r'easter|week|20\d\d.*\boff\b|Jan ?- ?Jan', t):
        return ''
    if t in ('closed', 'off', 'Jan-Dec off'):
        return 'gesloten'
    if re.fullmatch(r'24/7|Jan ?- ?Dec', t):
        return 'hele jaar'
    op, dicht, basis = set(), set(), False
    for regel in t.split(';'):
        weg = re.search(r'\b(off|closed)\b', regel, re.I)
        ms = list(BEREIK.finditer(regel))
        if weg and ms and re.search(r'\b(Mo|Tu|We|Th|Fr|Sa|Su|PH)\b', regel):
            continue                        # alleen bepaalde weekdagen dicht
        if not ms:
            basis |= not weg and bool(regel.strip())
            continue
        for m in ms:
            a = MND.index(m[1])
            b = MND.index(m[3]) if m[3] else a
            r = [(a + i) % 12 for i in range((b - a) % 12 + 1)]
            if not weg:
                if m[2] and not m[3] and not m[5]:
                    continue                # losse dag
                if m[4] and int(m[4]) <= 5 and len(r) > 1:
                    r.pop()                 # 1 tot 5 dagen in de laatste maand telt niet
                if m[3] and m[2] and int(m[2]) >= 27 and len(r) > 1:
                    r.pop(0)
                op.update(r)
            elif m[3]:                      # sluiting met dagen: de randmaanden zijn dan deels open
                dicht.update(r[(1 if m[2] and int(m[2]) > 1 else 0):(-1 if m[4] and int(m[4]) < 28 else None)])
            elif not m[2]:
                dicht.add(a)
    if not op and dicht:
        op = set(range(12))
    op -= dicht
    if not op:
        return ''
    if len(op) == 12:
        return 'hele jaar'
    uit = []
    for a in sorted(op):
        if (a - 1) % 12 not in op:
            b = a
            while (b + 1) % 12 in op:
                b = (b + 1) % 12
            uit.append(NLM[a] if a == b else f'{NLM[a]}–{NLM[b]}')
    return ', '.join(uit)


# --- prijs: alleen duidelijke regels voor een volwassene; anders leeg laten
BEDRAG = re.compile(r'(?:€|EUR|CHF|SFr\.?|Fr\.)\s?(\d{1,3}(?:[.,]\d{1,2})?)(?![\d])|(?<![\d.,])(\d{1,3}(?:[.,]\d{1,2})?)(?:,-|\.-|,–)?\s?(?:€|EUR|Euro|CHF|Fr\.|SFr)', re.I)
HP = r'halbpension|\bhp\b|mezza pensione|demi[- ]?pension|half[- ]board'
NIET = (r'kind|jugend|junior|bambin|ragazz|enfant|child|youth|jeune|giovan|minor|\bjr\b|anni|\bans\b|jahre|years|student|studen|senior|guide|führer|leiter|accompagn|'
        r'hund|chien|\bcan[ei]\b|\bdog|haustier|reserv|gebühr|taxe|tassa|abgabe|steuer|anzahl|acconto|caparra|storno|annull|no-show|arrhes|acompte|zzgl|zuschlag|aufpreis|'
        r'suppl|rabatt|sconto|réduc|ermäß|ermäss|winterraum|locale invernale|hiver|hors gard|gruppe|grupp|group|école|scuol|schule|endreinig|dusch|doccia|douche|sauna|'
        r'wäsche|schlafsack|sacco|sheet|drap|parkplatz|camping|zelt|tent[ea]?\b|bivou|pique|picknick|lunch|repas|\bmenu|menü|woche|week|settiman|semaine|'
        r'1/2|½|party|arrangement|silvester|capodanno|réveillon|non gard|notlager|not-lager|cadre|gardien|zubuchbar|\bjun\b|\bbb\b|2 pers|zwei pers|due pers|deux pers|pro zimmer|a camera|la chambre|per room|einzel|singol|single|ganze hütte|vollpension|pensione completa|full board')
NACHT = r'übernacht|nächtig|pernott|nuit|overnight|lager|dormitor|dortoir|camerat|mehrbett|bettenlager'


def bedragen(xs, wel, niet, lo, hi):
    v = []
    for x in xs:
        t, p = x['t'], x.get('p', '')
        if x.get('k') or not re.search(wel, t, re.I) or re.search(niet, t, re.I):
            continue
        slot = t.split(' · ')[-1]           # 'kop · regel': gaat de regel over iets anders dan de kop?
        if not re.search(wel, slot, re.I) and re.search('colazione|breakfast|frühst|petit|picnic|pension', slot, re.I):
            continue
        b = [float((m[1] or m[2]).replace(',', '.')) for m in BEDRAG.finditer(p or t)]
        if not b or len(b) > 2 or any(not lo <= q <= hi for q in b):
            continue
        v += b
    if not v or max(v) > 2.5 * min(v):
        return ''
    f = lambda q: f'{q:.2f}'.replace('.', ',').removesuffix(',00')
    return f(min(v)) if min(v) == max(v) else f'{f(min(v))}–{f(max(v))}'


# --- gebergte uit Wikidata, op plek en naam
def woorden(s):
    s = unicodedata.normalize('NFKD', s.lower().replace('ß', 'ss')).encode('ascii', 'ignore').decode()
    s = re.sub(r'(hutte|haus|hut|alm)\b', ' ', s)
    return {w for w in re.findall(r'[a-z]{4,}', s)} - {'rifugio', 'refuge', 'bivacco', 'cabane', 'capanna', 'chalet', 'bivouac', 'alte', 'neue', 'casera', 'malga', 'club', 'alpino'}


wd = collections.defaultdict(set)
for b in json.load(open(W + 'wd.json'))['results']['bindings']:
    m = re.match(r'Point\((\S+) (\S+)\)', b['c']['value'])
    if m and 'ml' in b and 'hl' in b and b['ml']['value'] not in ('Alpen', 'Ostalpen', 'Westalpen', 'Zentralalpen'):
        wd[(float(m[2]), float(m[1]), b['hl']['value'])].add(b['ml']['value'])


def afst(a, b, c, d):
    return math.hypot((a - c) * 111.2, (b - d) * 77.2)


def gebied(h):
    ks = [(afst(h['la'], h['lo'], k[0], k[1]), k) for k in wd if abs(k[0] - h['la']) < .01 and woorden(k[2]) & woorden(h['n'])]
    ks = [k for k in ks if k[0] < .8]
    return ' / '.join(sorted(wd[min(ks)[1]])) if ks else ''


# --- mogelijk dubbel: zelfde naam binnen 300 m
opnaam = collections.defaultdict(list)
for h in huts:
    opnaam[h['n'].lower()].append(h)

per = collections.defaultdict(list)
for h in huts:
    land, prov = provincie(h)
    pr = prijzen.get(h['i'])
    fout = pr and h['n'] in FOUTE_PRIJS
    if fout:
        pr = None
    mt = 'CHF ' if land in ('CH', 'LI') else '€ '
    if pr and land == 'IT' or pr and land == 'CH':     # munt volgens de prijslijst zelf
        s = json.dumps(pr['c'], ensure_ascii=False)
        mt = 'CHF ' if len(re.findall(r'CHF|Fr\.', s)) > len(re.findall('€|EUR', s)) else '€ '
    xs = [x for c in ('lager', 'kamer', 'hp') for x in pr['c'].get(c, [])] if pr else []
    if pr and re.search('ffcam|vanoise', pr['u']):   # '12 €/nuitée' is daar meestal het tarief als er geen huttenwaard is
        xs = [x for x in xs if not re.search('plein tarif|adhérent|nuitée', x['t'], re.I) or re.search(HP, x['t'], re.I)]
    nacht = bedragen(xs, NACHT, NIET + '|' + HP + '|frühst|colazione|petit[- ]d|breakfast|cena|abend|dîner|diner|zimmer|chambre|camera\\b', 10, 85 if mt == 'CHF ' else 60)
    half = bedragen(xs, HP, NIET + '|cena', 60 if mt == 'CHF ' else 55 if land in ('AT', 'DE') else 45, 200)   # lager is meestal alleen de toeslag
    opm = []
    oh = h.get('oh', '')
    op = maanden(oh) if oh else ''
    if op == 'gesloten':
        opm.append('gesloten volgens OpenStreetMap, nakijken')
    elif oh and (not op or '"' in oh or re.search(r'20[12]\d|Sa|Su|PH|We|Mo|Tu|Th|Fr', oh)):
        opm.append('openingstijd in OpenStreetMap: ' + oh.replace('"', "'"))
    if fout:
        opm.append('prijslijst op de kaart hoort bij een andere hut')
    if pr and not nacht:
        opm.append('prijslijst gevonden, overnachtingsprijs nog overnemen')
    if h.get('wr', '').startswith('yes'):
        opm.append('heeft een winterruimte')
    if any(o is not h and afst(h['la'], h['lo'], o['la'], o['lo']) < .3 for o in opnaam[h['n'].lower()]):
        opm.append('staat mogelijk dubbel')
    res = [h[k] for k in ('bk', 'em', 'ph') if h.get(k)]
    if h.get('res') == 'no' and not res:
        res = ['niet nodig']
    geb = gebied(h)
    bron = 'OpenStreetMap' + (' · gebied: Wikidata' if geb else '') + (f" · prijs: {pr['u']}" + (f" ({pr['y']})" if pr.get('y') else '') if pr else '')
    r = dict.fromkeys(KOL, '')
    r.update({'Hut': h['n'], 'Land': LAND.get(land) or BUITEN[land], 'Provincie': prov, 'Gebied': geb,
              'Type': 'onbewaard' if h.get('k') == 'b' else 'bewaard', 'Open': op,
              'Richtprijs overnachting': nacht and mt + nacht, 'Richtprijs halfpension': half and mt + half,
              'Reserveren': ' · '.join(res), 'Foto': 'ja' if h.get('img') else 'nee', 'Bron': bron,
              'Opgehaald op': OSM_DATUM + (f' (prijs {PRIJS_DATUM})' if pr else ''), 'Opmerking': '; '.join(opm), 'Website': h.get('w', ''), 'Hoogte (m)': h['e'], 'Id': h['i']})
    r = {k: re.sub(r'\s+', ' ', str(v)).strip() for k, v in r.items()}
    per[f'{land}-{slug(prov)}' if land in LAND else 'buiten-de-vier-landen'].append(r)
for oud in HUTTEN.glob('*.csv'):       # bij --opnieuw geen bestanden laten staan van provincies die er niet meer zijn
    oud.unlink()
for f, rs in per.items():
    rs.sort(key=lambda r: (r['Type'], r['Hut'].lower(), r['Id']))
    schrijf(HUTTEN / f'{f}.csv', KOL, rs)
print(len(per), 'bestanden', sum(map(len, per.values())), 'hutten')
