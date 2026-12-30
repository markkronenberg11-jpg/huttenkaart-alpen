"""Toont per hut de regels met openingstijd, prijs en contact uit /tmp/w/web, om te lezen bij het invullen.
  python3 tools/tabellen/kijk.py id [id ...]      of  --max 2500 voor de lengte per hut"""
import json, re, sys
K = re.compile(r'€|\bEUR\b|\d,-|geöffnet|öffnungs|geschlossen|saison|sommer|winter|\b20(26|27)\b|nächtig|übernacht|lager|mitglied|halbpension|\bHP\b|@|\+43|\+49|reserv|'
               r'(anfang|mitte|ende) (mai|juni|juli|sept|okt)|erwachs', re.I)
RUIS = re.compile(r'cookie|newsletter|kursprogramm|datenschutz|copyright|©|speisekarte', re.I)
a = sys.argv[1:]
mx = int(a.pop(a.index('--max') + 1)) if '--max' in a else 2500
for i in [x for x in a if x != '--max']:
    d = json.load(open(f'/tmp/w/web/{i}.json'))
    print(f"\n######## {i} {d['hut']} {d['fout'][:2] if not d['pag'] else ''}")
    gezien, n = set(), 0
    pp = sorted(d['pag'].items(), key=lambda p: not re.search('preis|tarif|öffn|oeffn|reserv', p[0], re.I))
    for u, t in pp:
        ls, uit = t.split('\n'), []
        for j, l in enumerate(ls):
            l = re.sub(r'\s+', ' ', l).strip()
            if len(l) > 2 and l not in gezien and not RUIS.search(l) and any(K.search(x) for x in ls[max(0, j - 1):j + 2]):
                gezien.add(l)
                uit.append(l[:230])
        s = ' ¦ '.join(uit)[:max(0, mx - n)]
        n += len(s)
        if s:
            print(f'[{u}] {s}')
