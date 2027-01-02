#!/usr/bin/env python3
"""Zet directe routes terug die door de oude snoeiregel waren weggevallen (zie snoeien.py).

Kijkt naar alle paren hutten met een gezamenlijke buurhut maar zonder directe route, waarbij die route er volgens de
oude regel geweest kan zijn en korter kan zijn dan de omweg. De routes zelf berekent reken_paren.js. Daarna gelden
dezelfde regels als in route2.py (lengte, wegen, niet langs een andere hut) en de nieuwe snoeiregel.
Bestaande routes veranderen niet; de nieuwe komen erachter.

Vanuit de hoofdmap:
  python3 tools/pipeline/routes_omweg.py paren   [map]   # schrijft paren_0..3.json met wat nog niet gerekend is
  node tools/pipeline/reken_paren.js <map>/paren_0.json <map>/res_0.jsonl       (en zo voor 1, 2 en 3, tegelijk)
  python3 tools/pipeline/routes_omweg.py schrijf [map]   # zet de nieuwe routes achter routes.json
Herhaal `paren` en het rekenen tot er geen paren meer bij komen: een teruggezette route kan zelf weer een buur zijn.
Tussenresultaten staan in /tmp/w/omweg.
"""
import collections, glob, heapq, json, math, os, sys
from shapely.geometry import LineString
from snoeien import snoei, FACTOR, MINUUR, MAXUUR

doe = sys.argv[1]; W = sys.argv[2] if len(sys.argv) > 2 else '/tmp/w/omweg'
os.makedirs(W, exist_ok=True)
H = {h['i']: h for h in json.load(open('huts.json', encoding='utf-8'))}
R = json.load(open('routes.json'))
K = math.cos(math.radians(46.5)); BUUR = 150; MAXKM = 15
def afst(la, lo, h): return math.hypot((h['la'] - la) * 111200, (h['lo'] - lo) * 111200 * K)
raster = collections.defaultdict(list)
for h in H.values(): raster[int(h['la'] * 100), int(h['lo'] * 100)].append(h)
def bij(la, lo, m):  # hutten binnen m meter (hoogstens 700)
    a, b = int(la * 100), int(lo * 100)
    return [h for x in (a - 1, a, a + 1) for y in (b - 1, b, b + 1) for h in raster.get((x, y), ()) if afst(la, lo, h) <= m]
def tijd(km, up, dn):
    h = km / 4; v = up / 300 + dn / 500
    return max(h, v) + min(h, v) / 2

X = {}
for f in glob.glob(os.path.join(W, 'res*.jsonl')):
    for l in open(f): x = json.loads(l); X[x['a'], x['b']] = x
waarom = collections.Counter(); goed = []
for x in X.values():
    if not x['ok']: waarom['geen pad'] += 1; continue
    if not .2 <= x['km'] <= 26: waarom['te kort of te lang'] += 1; continue
    if x['road'] > .5: waarom['meer dan de helft weg'] += 1; continue
    vrij = {h['i'] for i in (x['a'], x['b']) for h in bij(H[i]['la'], H[i]['lo'], BUUR)}
    if any(h['i'] not in vrij for la, lo in x['g'][1:-1] for h in bij(la, lo, 120)): waarom['langs een andere hut'] += 1; continue
    x['km'] = round(x['km'], 2); x['tab'] = round(tijd(x['km'], x['up'], x['dn']), 2); x['tba'] = round(tijd(x['km'], x['dn'], x['up']), 2)
    if min(x['tab'], x['tba']) > MAXUUR: waarom['langer dan 9 uur'] += 1; continue
    goed.append(x)

if doe == 'paren':
    buur = collections.defaultdict(dict)
    for r in R + goed:
        for a, b, t in ((r['a'], r['b'], r['tab']), (r['b'], r['a'], r['tba'])): buur[a][b] = min(t, buur[a].get(b, 99))
    net = collections.defaultdict(dict)  # het net zoals het op de kaart komt: daarover loopt de omweg
    for r in R + snoei(goed, R):
        for a, b, t in ((r['a'], r['b'], r['tab']), (r['b'], r['a'], r['tba'])): net[a][b] = min(t, net[a].get(b, 99))
    def vanaf(a):
        best = {a: 0}; rij = [(0, a)]
        while rij:
            d, u = heapq.heappop(rij)
            if d > best[u]: continue
            for v, t in net[u].items():
                if d + t < min(best.get(v, 99), 20): best[v] = d + t; heapq.heappush(rij, (d + t, v))
        return best
    ver = {}; gezien = set(); paren = set()
    for c in list(buur):
        L = sorted(buur[c])
        for n, a in enumerate(L):
            for b in L[n + 1:]:
                if b in buur[a] or (a, b) in X or (a, b) in gezien: continue
                gezien.add((a, b))
                s = afst(H[a]['la'], H[a]['lo'], H[b]) / 1000
                if s > MAXKM: continue
                lang = min(max(min(buur[a][d], buur[d][a]), min(buur[d][b], buur[b][d])) for d in buur[a].keys() & buur[b].keys())
                kort = max(s * 1.1 / 4, abs(H[a]['e'] - H[b]['e']) / 500, lang / .85)  # sneller kan de directe route niet zijn
                if kort > MAXUUR: continue
                if a not in ver: ver[a] = vanaf(a)
                if max(kort * FACTOR, kort + MINUUR) < ver[a].get(b, 99): paren.add((a, b))
    P = sorted(paren, key=lambda p: (int(H[p[0]]['lo'] * 5), int(H[p[0]]['la'] * 5), p))  # per gebied, dan hoeven er minder kaarttegels geladen te worden
    for k in range(4): json.dump(P[len(P) * k // 4:len(P) * (k + 1) // 4], open(os.path.join(W, f'paren_{k}.json'), 'w'))
    print(len(X), 'paren al gerekend,', len(P), 'nog te doen')
else:
    nieuw = snoei(goed, R); waarom['omweg is bijna even snel'] = len(goed) - len(nieuw)
    i0 = max(r['id'] for r in R) + 1
    def enc(x, i):
        g = []; pa = pb = 0
        for lo, la in LineString([(b, a) for a, b in x['g']]).simplify(.00012).coords:
            a = round(la * 1e5); b = round(lo * 1e5); g += [a - pa, b - pb]; pa, pb = a, b
        p = x['p']; n = len(p); p = [p[round(k * (n - 1) / 59)] for k in range(60)] if n > 60 else p
        e = []; q = 0
        for _, v in p: e.append(int(v) - q); q = int(v)
        return dict(id=i, **{k: x[k] for k in ('a', 'b', 'km', 'up', 'dn', 'tab', 'tba', 'T')}, unk=round(x['unk'], 2), gl=x['gl'], vf=x['vf'], g=g, e=e)
    RR = [enc(x, i0 + k) for k, x in enumerate(nieuw)]
    json.dump(R + RR, open('routes.json', 'w'), separators=(',', ':'))
    print(len(X), 'paren gerekend;', len(R), '+', len(RR), 'routes;', dict(waarom))
    print('per land (eerste hut):', dict(collections.Counter(H[r['a']]['c'] for r in RR)), '; hutten met een nieuwe route:', len({i for r in RR for i in (r['a'], r['b'])}))
