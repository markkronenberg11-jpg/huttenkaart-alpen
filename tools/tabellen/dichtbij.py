"""Vult in de tabellen wat er dicht bij de hut te doen is: python3 tools/tabellen/dichtbij.py
Toppen: uit climbs.json (te voet vanaf de hut, enkele reis). Klettersteigen en andere activiteiten: hemelsbreed, uit /tmp/w/act
(eerst activiteiten/klettersteigen.py en, per regio, activiteiten/osm.py draaien). Overschrijft de drie kolommen van de hutten in
het gebied dat is ingelezen; zonder gegevens blijft een kolom zoals hij is."""
import collections, glob, json, math, os, re
from shapely import STRtree
from shapely.geometry import LineString, Point
from gemeen import HUTTEN, KOL, ROOT, lees, schrijf

TOP_UUR, VF_KM = 3, 3
STRAAL = {'klimgebied': 2, 'meer': 2, 'waterval': 2, 'rodelbaan': 1, 'grot': 2}
TEICH = re.compile(r'teich|weiher|speicher|becken|bagger|steinbruch|kläranlage|pool|bad\b|tümpel|lacke[nr]?\b.*\d', re.I)
KX, KY = 111.32, 111.2
xy = lambda lo, la: (lo * KX * math.cos(math.radians(46.8)), la * KY)      # km; binnen de Alpen hooguit 3% ernaast
vorm = lambda g: LineString([xy(*p) for p in g]) if len(g) > 1 else Point(xy(*g[0]))
km = lambda d: f'{d:.1f} km'.replace('.', ',')
uur = lambda t: f'{int(round(t * 60) // 60)}:{int(round(t * 60) % 60):02d} uur'

H = {h['i']: h for h in json.load(open(ROOT / 'huts.json', encoding='utf-8'))}
P = {p['i']: p for p in json.load(open(ROOT / 'peaks.json', encoding='utf-8'))}
top = collections.defaultdict(list)
for c in json.load(open(ROOT / 'climbs.json', encoding='utf-8')):
    if c['tab'] <= TOP_UUR:
        top[c['a']].append(c)
vf = [(n, vorm(g)) for n, g, _ in json.load(open('/tmp/w/act/vf.json')) if len(g) > 1] if os.path.exists('/tmp/w/act/vf.json') else []
A = [u for f in glob.glob('/tmp/w/act/*.json') if not f.endswith('vf.json') for u in json.load(open(f))]
niveau = [(n, s, vorm(g)) for _, soort, n, s, g in A if soort == 'klettersteig' and n and re.match(r'[0-6]', s)]
ander = [(s, n, vorm(g)) for _, s, n, _, g in A if s in STRAAL and not (s == 'meer' and TEICH.search(n))]
B1, B2, B3 = (STRtree([x[-1] for x in l]) for l in (vf, niveau, ander))
tel = collections.Counter()


def toppen(i):
    uit = {}
    for c in sorted(top[i], key=lambda c: c['tab']):
        p = P[c['b']]
        uit.setdefault(p['n'], f"{p['n']} {p['e']} m ({uur(c['tab'])}{', T' + str(c['T']) if c['T'] else ''}{', gletsjer' if c['gl'] else ''}{', klettersteig' if c['vf'] else ''})")
    return '; '.join(list(uit.values())[:3])


def steigen(q):
    d = {}
    for k in B1.query(q.buffer(VF_KM)):
        n, g = vf[k]; a = g.distance(q)
        if a <= VF_KM and a < d.get(n, 9): d[n] = a
    if any(d) and '' in d: del d['']      # stukken zonder naam zijn meestal deel van een route met naam
    uit = []
    for n, a in sorted(d.items(), key=lambda x: x[1])[:3]:
        s = [niveau[k][1] for k in B2.query(q.buffer(VF_KM)) if niveau[k][0] == n]
        uit.append(f"{n or 'klettersteig zonder naam'} ({km(a)}{', K' + max(s) if s else ''})")
    return '; '.join(uit)


def andere(q):
    d = {}
    for k in B3.query(q.buffer(2)):
        s, n, g = ander[k]; a = g.distance(q)
        if a <= STRAAL[s] and a < d.get(s, ('', 9))[1]: d[s] = (n, a)
    return '; '.join(f"{s}{' ' + n if n and s in ('meer', 'waterval', 'grot') else ''} ({km(a)})" for s, (n, a) in sorted(d.items(), key=lambda x: x[1][1]))


for pad in sorted(HUTTEN.glob('*.csv')):
    rs = lees(pad)
    for r in rs:
        q = Point(xy(H[r['ID']]['lo'], H[r['ID']]['la']))
        r['Toppen dichtbij'] = toppen(r['ID'])
        if vf: r['Klettersteigen dichtbij'] = steigen(q)
        if A and r['Land'] == 'Oostenrijk': r['Andere activiteiten'] = andere(q)
        for k in ('Toppen dichtbij', 'Klettersteigen dichtbij', 'Andere activiteiten'):
            tel[k] += bool(r[k]); tel[k + ' AT'] += bool(r[k]) and r['Land'] == 'Oostenrijk'
    schrijf(pad, KOL, rs)
print(dict(tel))
