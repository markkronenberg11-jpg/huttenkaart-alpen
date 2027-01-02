"""Haalt van huttenwebsites de startpagina en de pagina's over openingstijden op (Duits, Italiaans, Frans, Engels, Sloveens) naar /tmp/w/web2/<id>.json.
  python3 tools/openingsmaanden/haal.py lijst.csv [deel aantal]      kolommen ID, Naam, Website
Houdt zich aan robots.txt, hoogstens 5 pagina's per hut en één verzoek tegelijk per hut. Hervatbaar."""
import concurrent.futures as F, csv, json, pathlib, re, sys, threading, time, urllib.robotparser
from urllib.parse import urlsplit
sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / 'tabellen'))
from ophalen import UA, haal, net, tekst
UIT = pathlib.Path('/tmp/w/web2')
TOP = re.compile(r'öffnung|oeffnung|geöffnet|bewart|saison|apertur|periodo|calendario|ouvertur|gardienn|période|opening|season|orari|horaire|odprt|obratovan|delovni', re.I)
OOK = re.compile(r'info|preis|tarif|prezz|prix|rifugio|refuge|h[üu]e?tte|cabane|capanna|contatt|kontakt|contact|dove|reserv|réserv|prenot|koča|dom\b', re.I)
NIET = re.compile(r'alpsonline|hut-reservation|booking\.com|facebook|instagram|youtube|twitter|whatsapp|tripadvisor|privacy|cookie|datenschutz|impressum|agb\b|\.(jpe?g|png|gif|zip|gpx|mp4|kml|webp)$|mailto:|tel:', re.I)
ROB, SLOT = {}, {}


def mag(u):
    s = urlsplit(u); h = s.netloc
    if h not in ROB:
        p = urllib.robotparser.RobotFileParser()
        try: p.parse(haal(f'{s.scheme}://{h}/robots.txt')[2].decode('utf-8', 'ignore').splitlines())
        except Exception: p.allow_all = True
        ROB[h] = p
    return ROB[h].can_fetch(UA, net(u))


def hut(r):
    pag, fout, rij, gezien = {}, [], [(0, r['Website'].split()[0])], set()
    if NIET.search(rij[0][1]): return
    while rij and len(pag) < 5 and len(gezien) < 8:
        rij.sort(key=lambda x: x[0]); k, u = rij.pop(0)
        if u in gezien: continue
        gezien.add(u); h = urlsplit(u).netloc
        try:
            with SLOT.setdefault(h, threading.Lock()):
                if not mag(u): fout.append([u, 'robots.txt']); continue
                v, s, b = haal(u); time.sleep(.3)
            t, links = tekst(v, s, b)
        except Exception as e:
            fout.append([u, str(e)[:100]]); continue
        pag[v] = re.sub(r'\s*\n\s*', '\n', t)[:60000]
        if k: continue
        for l, a in links:
            if urlsplit(l).netloc.removeprefix('www.') == urlsplit(v).netloc.removeprefix('www.') and l not in gezien and not NIET.search(l):
                x = a + ' ' + urlsplit(l).path
                if TOP.search(x): rij.append((1, l))
                elif OOK.search(x): rij.append((2, l))
    json.dump({'hut': r['Naam'], 'pag': pag, 'fout': fout}, open(UIT / f"{r['ID']}.json", 'w'), ensure_ascii=False)


if __name__ == '__main__':
    UIT.mkdir(parents=True, exist_ok=True)
    rs = [r for r in csv.DictReader(open(sys.argv[1], encoding='utf-8')) if r['Website'] and not (UIT / f"{r['ID']}.json").exists()]
    if len(sys.argv) > 3: rs = rs[int(sys.argv[2])::int(sys.argv[3])]
    with F.ThreadPoolExecutor(6) as ex: list(ex.map(hut, rs))
    print('klaar', len(rs))
