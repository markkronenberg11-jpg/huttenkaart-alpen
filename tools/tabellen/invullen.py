"""Invul-app: hut voor hut aanvullen wat Claude niet vond, en meteen opslaan in de tabellen.

  python3 tools/tabellen/invullen.py            en open http://localhost:8766/
  python3 tools/tabellen/invullen.py 8770       op een andere poort

Alleen Python 3, geen extra pakketten. Wat je opslaat gaat direct in tabellen/hutten/*.csv (en kaart-extra.csv
voor boekingslink en opmerking); een foto van Wikimedia Commons komt in tabellen/fotos/. Daarna: commit, en
draai bijwerken.py (dat kan ook met de knop in de app) voor de tellingen in het overzicht.
De server luistert alleen op deze computer (127.0.0.1)."""
import datetime, json, math, pathlib, re, subprocess, sys, threading, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from gemeen import EXTRA, HUTTEN, KOL, ROOT, TAB, lees, recht, rij_fout, schrijf, status, via

POORT = int(sys.argv[1]) if len(sys.argv) > 1 else 8766
HTML = pathlib.Path(__file__).with_name('invullen.html')
FKOL = ['ID', 'Naam', 'Foto', 'Maker', 'Licentie', 'Licentie-link', 'Breedte (px)', 'Afstand tot de hut (m)', 'Gevonden op', 'Opmerking']
EKOL = ['ID', 'Naam', 'Boekingslink', 'Opmerking']
# deze kolommen past de app niet aan: vast, berekend, of door de server bijgehouden
VAST = {'ID', 'Naam', 'Hoogtemeters', 'Land', 'Provincie', 'Toppen dichtbij', 'Klettersteigen dichtbij', 'Andere activiteiten',
        'Opgehaald op', 'Nagekeken op', 'Status', 'Bron'}
# alleen deze invullen is geen controle van de hut (zelfde regel als invul.py)
GEEN = {'Gebied', 'Type', 'Foto'}
SLOT = threading.Lock()
LIGGING = {h['i']: (h['la'], h['lo']) for h in json.load(open(ROOT / 'huts.json', encoding='utf-8'))}


def vandaag():
    return str(datetime.date.today())


def bestanden():
    return sorted(p for p in HUTTEN.glob('*.csv'))


def extra():
    return {r['ID']: r for r in lees(EXTRA)}


def zoek(hid):
    for pad in bestanden():
        rs = lees(pad)
        for r in rs:
            if r['ID'] == hid:
                return pad, rs, r
    raise KeyError(f'hut {hid} niet gevonden')


def met_bron(oud, url, wat):
    """Voegt een bron toe zoals de tabellen dat doen: 'eerste-url · open: url · prijs: url'."""
    url = url.strip()
    if not url or url in oud:
        return oud
    deel = f"{', '.join(wat)}: {url}" if wat and oud else url
    return f'{oud} · {deel}' if oud else deel


def rij_uit(pad, r, e):
    la, lo = LIGGING.get(r['ID'], (None, None))
    img = next((f'/img/{r["ID"]}.{x}' for x in ('webp', 'jpg') if (ROOT / 'img' / f'{r["ID"]}.{x}').exists()), '')
    return {**r, '_bestand': pad.name, '_la': la, '_lo': lo, '_img': img,
            'Boekingslink': e.get('Boekingslink', ''), 'Opmerking': e.get('Opmerking', '')}


def alles():
    e = extra()
    uit = []
    for pad in bestanden():
        uit += [rij_uit(pad, r, e.get(r['ID'], {})) for r in lees(pad)]
    return {'hutten': uit, 'vandaag': vandaag(),
            'gebieden': sorted({r['Gebied'] for r in uit if r['Gebied']}),
            'wie': subprocess.run(['git', 'config', 'user.name'], cwd=ROOT, capture_output=True, text=True).stdout.strip()}


def zet_extra(hid, naam, **velden):
    e = extra()
    x = e.setdefault(hid, {'ID': hid, 'Naam': naam, 'Boekingslink': '', 'Opmerking': ''})
    x.update(velden)
    schrijf(EXTRA, EKOL, [r for r in e.values() if r['Boekingslink'] or r['Opmerking']])
    return x


def opslaan(d):
    """d = {ID, velden: {kolom: waarde}, bron: url of tekst, wat: ['open', 'prijs', ...]}"""
    pad, rs, r = zoek(d['ID'])
    oud = dict(r)
    v = {k: str(x).strip() for k, x in d.get('velden', {}).items()}
    for k in v:
        if k not in KOL + ['Boekingslink', 'Opmerking'] or k in VAST:
            return {'fout': f'kolom {k} kan hier niet worden aangepast'}
    for k, x in v.items():
        if k in KOL:
            r[k] = x
    # zelfde regels als invul.py: geen slaapplaats = geen halfpension, en een streepje hoort precies bij false
    if v.get('Slapen') == 'false':
        r['Halfpension'] = 'false'
    for k, p in (('Slapen', 'Richtprijs overnachting'), ('Halfpension', 'Richtprijs halfpension')):
        if r[k] == 'false':
            r[p] = '-'
        elif r[p] == '-':
            r[p] = ''
    recht(r)
    fout = rij_fout(r)
    if fout:
        return {'fout': fout}
    veranderd = [k for k in KOL if r[k] != oud[k]]
    if veranderd and not d.get('bron', '').strip() and set(veranderd) - GEEN:
        return {'fout': 'Zet bij Bron waar je het gevonden hebt.'}
    r['Bron'] = met_bron(r['Bron'], d.get('bron', ''), d.get('wat', []))
    if set(veranderd) - GEEN:
        r['Nagekeken op'] = vandaag()
    via(r)
    status(r)
    schrijf(pad, KOL, rs)
    e = extra().get(r['ID'], {})
    if 'Boekingslink' in v or 'Opmerking' in v:
        e = zet_extra(r['ID'], r['Naam'], **{k: v[k] for k in ('Boekingslink', 'Opmerking') if k in v})
    return {'rij': rij_uit(pad, r, e), 'veranderd': veranderd}


def niet_gevonden(d):
    """Schrijft in de opmerking wat iemand gezocht en niet gevonden heeft, zodat de ander het niet opnieuw zoekt.
    'niet gevonden' staat in INTERN van naar_kaart.py, dus bezoekers van de kaart zien dit niet."""
    pad, rs, r = zoek(d['ID'])
    e = extra().get(r['ID'], {})
    notitie = f"{', '.join(d['wat'])} niet gevonden ({vandaag()}, {d.get('wie') or 'onbekend'})"
    oud = [x.strip() for x in e.get('Opmerking', '').split(';') if x.strip()]
    e = zet_extra(r['ID'], r['Naam'], Opmerking='; '.join(oud + [notitie]))
    return {'rij': rij_uit(pad, r, e)}


def afstand(a, b):
    p = math.pi / 180
    x = (b[1] - a[1]) * p * math.cos((a[0] + b[0]) / 2 * p)
    return round(6371000 * math.hypot(x, (b[0] - a[0]) * p))


def foto(d):
    """Een vrije foto van Wikimedia Commons: maker en licentie ophalen, in tabellen/fotos/ zetten, Foto = ja."""
    sys.path.insert(0, str(ROOT / 'tools/fotos'))
    from wm_api import get
    m = re.search(r'(File:[^?#]+)', urllib.parse.unquote(d['url']))
    if not m:
        return {'fout': 'Geef de link naar de bestandspagina op Commons (met File: erin).'}
    titel = m.group(1).replace('_', ' ')
    pad, rs, r = zoek(d['ID'])
    q = get('commons.wikimedia.org', action='query', titles=titel, prop='imageinfo|coordinates', iiprop='extmetadata|size')['query']['pages'][0]
    if 'imageinfo' not in q:
        return {'fout': f'{titel} staat niet op Commons.'}
    ii = q['imageinfo'][0]
    md = {k: re.sub(r'<[^>]+>', '', str(x.get('value', ''))).strip() for k, x in ii.get('extmetadata', {}).items()}
    lic = md.get('LicenseShortName', '')
    if not re.search(r'CC0|CC BY|Public domain|PD|GFDL|Attribution', lic, re.I) or 'NC' in lic or 'ND' in lic:
        return {'fout': f"De licentie is '{lic or 'onbekend'}'. Alleen vrije licenties (CC0, CC BY, CC BY-SA, publiek domein)."}
    km = ''
    if q.get('coordinates') and r['ID'] in LIGGING:
        km = afstand(LIGGING[r['ID']], (q['coordinates'][0]['lat'], q['coordinates'][0]['lon']))
    fpad = TAB / 'fotos' / pad.name
    fr = lees(fpad) if fpad.exists() else []
    fr = [x for x in fr if x['ID'] != r['ID']]
    fr.append({'ID': r['ID'], 'Naam': r['Naam'], 'Foto': 'https://commons.wikimedia.org/wiki/' + urllib.parse.quote(titel.replace(' ', '_'), safe=':_(),.-'),
               'Maker': md.get('Artist', ''), 'Licentie': lic, 'Licentie-link': md.get('LicenseUrl', ''), 'Breedte (px)': ii.get('width', ''),
               'Afstand tot de hut (m)': km, 'Gevonden op': vandaag(), 'Opmerking': f"toegevoegd met de invul-app door {d.get('wie') or 'onbekend'}"})
    schrijf(fpad, FKOL, fr)
    uit = opslaan({'ID': r['ID'], 'velden': {'Foto': 'ja'}, 'bron': '', 'wat': []})
    uit['foto'] = f"{md.get('Artist', '?')} · {lic}" + (f' · {km} m van de hut' if km != '' else '')
    return uit


def bijwerken():
    p = subprocess.run([sys.executable, 'tools/tabellen/bijwerken.py'], cwd=ROOT, capture_output=True, text=True)
    return {'uit': (p.stdout + p.stderr).strip(), 'ok': p.returncode == 0}


class App(BaseHTTPRequestHandler):
    def stuur(self, code, body, soort='application/json; charset=utf-8'):
        b = body if isinstance(body, bytes) else json.dumps(body, ensure_ascii=False).encode()
        self.send_response(code)
        self.send_header('Content-Type', soort)
        self.send_header('Content-Length', str(len(b)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(b)

    def do_GET(self):
        u = urllib.parse.urlparse(self.path).path
        if u == '/':
            return self.stuur(200, HTML.read_bytes(), 'text/html; charset=utf-8')
        if u == '/api/data':
            with SLOT:
                return self.stuur(200, alles())
        m = re.fullmatch(r'/img/([\w.-]+\.(webp|jpg))', u)
        if m and (ROOT / 'img' / m.group(1)).exists():
            return self.stuur(200, (ROOT / 'img' / m.group(1)).read_bytes(), 'image/' + ('jpeg' if m.group(2) == 'jpg' else 'webp'))
        self.stuur(404, {'fout': 'niet gevonden'})

    def do_POST(self):
        # alleen verzoeken van de app zelf, niet van een andere site in dezelfde browser
        if self.headers.get('Origin') not in (None, f'http://localhost:{POORT}', f'http://127.0.0.1:{POORT}'):
            return self.stuur(403, {'fout': 'verkeerde herkomst'})
        doe = {'/api/opslaan': opslaan, '/api/nietgevonden': niet_gevonden, '/api/foto': foto, '/api/bijwerken': lambda d: bijwerken()}.get(self.path)
        if not doe:
            return self.stuur(404, {'fout': 'niet gevonden'})
        try:
            d = json.loads(self.rfile.read(int(self.headers.get('Content-Length') or 0)) or b'{}')
            with SLOT:
                return self.stuur(200, doe(d))
        except Exception as e:
            return self.stuur(500, {'fout': f'{type(e).__name__}: {e}'})

    def log_message(self, *a):
        pass


if __name__ == '__main__':
    print(f'Invul-app op http://localhost:{POORT}/  (stoppen met Ctrl+C)', flush=True)
    ThreadingHTTPServer(('127.0.0.1', POORT), App).serve_forever()
