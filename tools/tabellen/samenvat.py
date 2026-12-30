"""Korte samenvatting per hut uit /tmp/w/web om te lezen bij het invullen: O openingstijd, P prijzen, R contact, A lijst van de Alpenverein.
  python3 tools/tabellen/samenvat.py provincie.csv van tot"""
import csv, json, os, re, sys
MND = r'jänner|januar|februar|märz|april|\bmai\b|juni|juli|august|sept|oktober|november|dezember|ostern|weihnacht|allerheil|\d\d?\. ?(?:0?[1-9]|1[0-2])\.(?!\d{3}\d)'
OP = re.compile(r'öffnungsz|geöffnet|bewirtschaftet|saison|ganzjährig|betriebszeit|offen|geschlossen|ruhetag', re.I)
WEG = re.compile(r'cookie|pistengaudi|speicher|datenschutz|geschäftsstelle|kletter(halle|zentrum)|bücherei|1[89]\d\d|jahreshaupt|vortrag|newsletter|skigebiet', re.I)
BED = re.compile(r'(€|EUR|Euro)\s?\d|\d\s?(,-+|,–)?\s?(€|EUR\b|Euro\b)|\d,-', re.I)
WEL = re.compile(r'erwachs|mitglied|lager|nächtig|übernacht|halbpension|\bHP\b|zimmer|pro person|frühstück|p\. ?p\.|bett', re.I)
NEE = re.compile(r'jugend|kind(?!er im)|junior|hund|storno|dusch|schlafsack|transport|kaution|anzahlung|verein(?!s)|schnitzel|suppe|tee\b|bier|wein\b', re.I)
av = json.load(open('/tmp/w/av/seizoen.json')) if os.path.exists('/tmp/w/av/seizoen.json') else {}
kaal = lambda s: re.sub(r'hütte|haus|alte |neue |[^a-zäöüß]', '', s.lower())
avk = {kaal(k): (k, v) for k, v in av.items()}


def kort(i, naam, hoogte):
    p = f'/tmp/w/web/{i}.json'
    d = json.load(open(p)) if os.path.exists(p) else {'pag': {}, 'fout': [], 'reserveren': []}
    o, pr, em, tel, gz = [], [], [], [], set()
    d['pag'] = {u: t for u, t in d['pag'].items() if not re.search('k5|kletter|bergbahn|skipass|geschaeftsst|mitgliedsch|verleih|kurs', u, re.I)}
    for u, t in sorted(d['pag'].items(), key=lambda x: not re.search('preis|tarif|öffn|oeffn|zimmer|nächt|naecht|uebern|übern', x[0], re.I)):
        ls = [re.sub(r'\s+', ' ', l).strip() for l in t.split('\n')]
        eerst = True
        for j, l in enumerate(ls):
            if OP.search(' '.join(ls[max(0, j - 2):j + 1])) and re.search(MND, l, re.I) and not WEG.search(l) and l not in gz and len(o) < 6:
                gz.add(l)
                m = re.search(MND, l, re.I).start()
                o.append(l[max(0, m - 70):m + 130])
            w = ' '.join(ls[max(0, j - 3):j + 1])
            if BED.search(l) and WEL.search(w) and not NEE.search(' '.join(ls[max(0, j - 1):j + 1])) and (l, ls[j - 1]) not in gz and len(pr) < 13:
                gz.add((l, ls[j - 1]))
                if eerst:
                    pr.append(f'[{u[-60:]}]')
                    eerst = False
                pr.append((ls[j - 1][-60:] + ' > ' if len(l) < 45 and j else '') + l[:170])
        em += [e for e in re.findall(r'[\w.+-]+@[\w-]+\.[\w.-]*\w', t) if e not in em and not re.search('datenschutz|webmaster|wko', e)]
        tel += [e for e in re.findall(r'(?:\+|00)43[\d ()/.-]{7,18}\d', t) if e not in tel]
    a = avk.get(kaal(naam))
    if a and abs(a[1]['hoogte'] - int(hoogte or 0)) > 120:
        a = None
    r = [f'### {i} {naam}' + (f" !{d['fout'][0][1][:40]}" if not d['pag'] and d['fout'] else '')]
    if o: r.append('O: ' + ' ¦ '.join(o)[:700])
    if pr: r.append('P: ' + ' ¦ '.join(pr)[:800])
    rr = d.get('reserveren', [])[:2] + em[:2] + tel[:2]
    if rr: r.append('R: ' + ' ¦ '.join(rr))
    if a: r.append(f"A: {a[1].get('Sommer', '')[:110]} || {a[1].get('Winter', '')[:90]}")
    return '\n'.join(r) if len(r) > 1 else ''


if __name__ == '__main__':
    rs = [r for r in csv.DictReader(open(sys.argv[1], encoding='utf-8')) if r['Type'] != 'onbemand' and not r['Nagekeken op']]
    x = [t for t in (kort(r['ID'], r['Naam'], r['Hoogtemeters']) for r in rs) if t]
    print(len(rs), len(x), sum(map(len, x)))
    print('\n'.join(x[int(sys.argv[2]):int(sys.argv[3])]))
