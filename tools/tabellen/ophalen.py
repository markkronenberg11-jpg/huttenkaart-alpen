"""Haalt van huttenwebsites de pagina's op over openingstijd, prijs en reserveren, als platte tekst in /tmp/w/web/<id>.json.
Het invullen gebeurt daarna door de tekst te lezen, niet automatisch.

  python3 tools/tabellen/ophalen.py lijst.csv      kolommen Id, Hut, Website (extra pagina's gescheiden door een spatie)
Houdt zich aan robots.txt en slaat reserveringssites over (zie CLAUDE.md).
"""
import concurrent.futures as F, csv, json, pathlib, re, subprocess, sys, tempfile, time, urllib.request, urllib.robotparser
from urllib.parse import quote, urljoin, urlsplit, urlunsplit
from bs4 import BeautifulSoup

UA = 'hut-map-builder/0.1 (personal project)'
UIT = pathlib.Path('/tmp/w/web')
WEL = re.compile(r'preis|tarif|öffnung|oeffnung|geöffnet|saison|reserv|buch|anfrage|kontakt|zimmer|nächtig|naechtig|übernacht|uebernacht|schlaf|unterkunft|'
                 r'h[üu]e?tteninfo|info|prezzi|apertur|pernott|prenot|contatt|h[üu]tte\b', re.I)
NIET = re.compile(r'alpsonline|hut-reservation|booking\.com|facebook|instagram|datenschutz|impressum|agb\b|\.(jpe?g|png|gif|zip|gpx|mp4)$|mailto:|tel:|/en/|/it/|/fr/|/nl/', re.I)

# alleen de link bewaren, niet ophalen
BOEK = re.compile(r'hut-reservation\.org/reservation|alpsonline\.org/reservation|huetten-holiday|huettenholiday|booking-?system|bookingsouthtyrol|easybooking|feratel|deskline', re.I)


def net(u):
    s = urlsplit(u.strip())
    return urlunsplit((s.scheme, s.netloc.encode('idna').decode(), quote(s.path, safe='/%:@+,;=~()'), quote(s.query, safe='=&%+/?:,;'), ''))


def haal(u):
    r = urllib.request.urlopen(urllib.request.Request(net(u), headers={'User-Agent': UA, 'Accept-Language': 'de'}), timeout=12)
    return r.geturl(), r.headers.get('Content-Type', ''), r.read(12_000_000)


def tekst(u, soort, b):
    if 'pdf' in soort or b[:4] == b'%PDF':
        with tempfile.NamedTemporaryFile(suffix='.pdf') as f:
            f.write(b)
            f.flush()
            return subprocess.run(['pdftotext', '-layout', f.name, '-'], capture_output=True, text=True, timeout=20).stdout, []
    s = BeautifulSoup(b, 'html.parser')
    links = [(urljoin(u, a['href']).split('#')[0], a.get_text(' ', strip=True)) for a in s.find_all('a', href=True)]
    for x in s(['script', 'style', 'noscript', 'svg']):
        x.decompose()
    for tr in s.find_all('tr'):
        tr.replace_with(' | '.join(c.get_text(' ', strip=True) for c in tr.find_all(['td', 'th'])) + '\n')
    return s.get_text('\n', strip=True), links


def hut(r):
    pag, fout, gezien, rob, res = {}, [], set(), {}, []
    start = r['Website'].split()
    rij = [(0, u) for u in start]
    while rij and len(pag) < 9:
        rij.sort(key=lambda x: x[0])
        _, u = rij.pop(0)
        if u in gezien or NIET.search(u) and u not in start:
            continue
        gezien.add(u)
        host = urlsplit(u).netloc
        try:
            if host not in rob:
                p = urllib.robotparser.RobotFileParser()
                try:
                    p.parse(haal(f'{urlsplit(u).scheme}://{host}/robots.txt')[2].decode('utf-8', 'ignore').splitlines())
                except Exception:
                    p.allow_all = True
                rob[host] = p
            if not rob[host].can_fetch(UA, net(u)):
                fout.append([u, 'robots.txt'])
                continue
            v, soort, b = haal(u)
            t, links = tekst(v, soort, b)
        except Exception as e:
            fout.append([u, str(e)[:120]])
            continue
        pag[v] = re.sub(r'\n{2,}', '\n', t)
        diep = u in start
        for l, a in links:
            if BOEK.search(l) and l not in res:
                res.append(l)
            if urlsplit(l).netloc.removeprefix('www.') != urlsplit(v).netloc.removeprefix('www.') or l in gezien:
                continue
            m = WEL.search(a) or WEL.search(urlsplit(l).path)
            if m and (diep or re.search(r'preis|tarif', a + l, re.I)):
                rij.append((1 if re.search(r'preis|tarif|prezzi', a + l, re.I) else 2 if re.search('öffnung|oeffnung|reserv|zimmer|nächt|saison|übernacht', a + l, re.I) else 3, l))
        time.sleep(.4)
    json.dump({'hut': r['Naam'], 'pag': pag, 'fout': fout, 'reserveren': res[:6]}, open(UIT / f"{r['ID']}.json", 'w'), ensure_ascii=False)
    return f"{r['Naam']}: {len(pag)} pagina's, {sum(map(len, pag.values()))} tekens {fout[:2] if not pag else ''}"


if __name__ == '__main__':
    UIT.mkdir(parents=True, exist_ok=True)
    rs = [r for r in csv.DictReader(open(sys.argv[1], encoding='utf-8')) if r['Website'] and not (UIT / f"{r['ID']}.json").exists()]
    with F.ThreadPoolExecutor(12) as ex:
        for t in F.as_completed([ex.submit(hut, r) for r in rs]):
            print(t.result(), flush=True)
