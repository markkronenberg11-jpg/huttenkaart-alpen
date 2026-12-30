"""Zet het type van de Oostenrijkse hutten volgens de regel van Victor (30 december 2026), in deze volgorde:
  1. staat de hut op alpenverein.at (in de Hüttenfinder, als hut)          -> berghut
     of is de beheerder een sectie van de Alpenverein (ÖAV, DAV, AVS)      -> berghut
  2. staat 'alm' in de naam                                                -> alm
  3. anders                                                                -> anders
Onbemande hutten blijven onbemand. Uitzonderingen staan in UITZONDERING, met wie ze besloot. Als hut telt: Kategorie I–III, '-' (hutten van anderen in de Hüttenfinder),
Jugendherberge, sektionseigene en außeralpine hutten, en 'sonstige' als het geen partnerbedrijf is. Partnerbedrijven
(hotels, pensions, camping) en gasthöfe zonder soort tellen niet als hut.

  python3 tools/tabellen/type_regel.py                   laat zien wat er zou veranderen
  python3 tools/tabellen/type_regel.py --lijst           ... met per hut de reden
  python3 tools/tabellen/type_regel.py --schrijf         past de tabellen aan (daarna bijwerken.py)

'Op alpenverein.at' komt uit /tmp/w/av/av-hutten.csv (maak die eerst met av_lijst.py; andere map: --av pad). Een hut hoort bij een pagina als
  - de website of bron van de hut een hutsite of hutpagina (/huetten/<nummer>.php) op alpenverein.at is, of
  - de naam gelijk is (na het weglaten van leestekens en umlauten), of
  - de naam erop lijkt (of de woorden van de ene naam allemaal in de andere staan) en de hoogte hooguit 60 m verschilt."""
import collections, csv, difflib, json, re, sys
from gemeen import HUTTEN, KOL, ROOT, lees, schrijf, slug

AV = sys.argv[sys.argv.index('--av') + 1] if '--av' in sys.argv else '/tmp/w/av/av-hutten.csv'
OOSTENRIJK = {'Tirol', 'Vorarlberg', 'Salzburg', 'Kärnten', 'Steiermark', 'Oberösterreich', 'Niederösterreich', 'Wien', 'Burgenland'}


def is_hut(p):
    """Op alpenverein.at, maar geen hut: partnerbedrijven (hotels, pensions, camping; soort 'sonstige' met
    'Partnerbetrieb' op de pagina) en gasthöfe zonder soort. 'sonstige' zonder partnerbedrijf is wel een hut,
    zoals de Gmünder Hütte en het Hollhaus."""
    return p['Soort'] not in ('', 'sonstige') or (p['Soort'] == 'sonstige' and p.get('Partner') == 'nee')

ALGEMEEN = r'\b(hütte|huette|hutte|haus|schutzhaus|schutzhütte|hüttl|neue|alte|und|am|an|auf|der|die|das|beim|zur|zum)\b'


def norm(s):
    s = s.lower().replace('ü', 'ue').replace('ö', 'oe').replace('ä', 'ae').replace('ß', 'ss')
    return slug(s).replace('-', '').replace('huette', 'hutte')


def kern(s):
    """De naam zonder 'Hütte', 'Haus', 'Neue' en dergelijke, voor het vergelijken van namen die op elkaar lijken."""
    s = re.sub(r'\(.*?\)', ' ', s.lower()).replace('-', ' ')
    return norm(re.sub(ALGEMEEN, ' ', s))


def woorden(s):
    s = re.sub(r'\(.*?\)', ' ', s.lower()).replace('-', ' ').replace('/', ' ')
    return {norm(w) for w in re.sub(ALGEMEEN, ' ', s).split() if len(norm(w)) >= 4}


def varianten(naam):
    """'Regensburger Hütte (Neue)' ook als 'Neue Regensburger Hütte'; 'Essener und Rostocker' ook als 'Essener-Rostocker'."""
    v = {naam, re.sub(r'\s*\(.*?\)', '', naam)}
    m = re.match(r'(.+?)\s*\((Neue|Alte|Untere|Obere|Innere|Äußere)\)$', naam)
    if m:
        v.add(f'{m.group(2)} {m.group(1)}')
    v |= {x.replace(' und ', '-') for x in v}
    return {norm(x) for x in v}


av = [x for x in csv.DictReader(open(AV, encoding='utf-8')) if x['Land'] in OOSTENRIJK or not x['Land']]
op_naam = collections.defaultdict(list)
for x in av:
    for k in varianten(x['Naam']):
        op_naam[k].append(x)
op_pad = {x['Pad']: x for x in av if x['Pad']}
op_nr = {x['Nr']: x for x in av}


def zoek(r):
    """Geeft (pagina, hoe) of (None, '')."""
    for u in re.findall(r'alpenverein\.at/([\w-]+)(?:/(\d{4})\.php)?', r['Website'] + ' ' + r['Bron']):
        if u[0] == 'huetten' and u[1] in op_nr:
            return op_nr[u[1]], 'link'
        if u[0].lower() in op_pad:
            return op_pad[u[0].lower()], 'link'
    h = int(r['Hoogtemeters']) if r['Hoogtemeters'].isdigit() else None
    for k in varianten(r['Naam']):
        kand = op_naam.get(k, [])
        if len(kand) > 1 and h:
            kand = sorted(kand, key=lambda x: abs(int(x['Hoogte'] or 0) - h))
        if kand:
            return kand[0], 'naam'
    if h:
        beste = None
        for x in av:
            if x['Hoogte'] and abs(int(x['Hoogte']) - h) <= 60 and kern(x['Naam']) and kern(r['Naam']):
                a, b = kern(x['Naam']), kern(r['Naam'])
                s = difflib.SequenceMatcher(None, a, b).ratio()
                wa, wb = woorden(x['Naam']), woorden(r['Naam'])
                if wa and wb and (wa <= wb or wb <= wa):      # 'Klinke-Hütte' en 'Oberst Klinke Hütte', niet 'Ischler' en 'Tischleralm'
                    s = max(s, .9)
                if s >= .85 and (not beste or s > beste[0]):
                    beste = (s, x)
        if beste:
            return beste[1], f'lijkt erop ({beste[0]:.2f}), hoogte {beste[1]["Hoogte"]} m'
    return None, ''


BEHEER = {h['i']: h.get('op', '') for h in json.load(open(ROOT / 'huts.json', encoding='utf-8'))}
AV_BEHEER = re.compile(r'alpenverein|\bD?ÖAV\b|\bOeAV\b|\bDAV\b|\bAVS\b|^Sektion\b|\bSektion .* des (DAV|ÖAV)', re.I)
NIET_AV = re.compile(r'Naturfreunde|Touristenklub|\bÖTK\b|\bTK\b|kein AV', re.I)


def av_beheer(r):
    """De beheerder is een sectie van de Alpenverein (ÖAV, DAV, AVS), volgens OpenStreetMap of de website van de hut."""
    op = BEHEER.get(r['ID'], '')
    if NIET_AV.search(op):
        return ''
    if AV_BEHEER.search(op):
        return f'beheerder {op}'
    m = re.search(r'https?://(?:www\.)?((?:alpenverein|dav)[\w.-]*\.(?:de|at|it))/', r['Website'])
    if m and not NIET_AV.search(r['Website']):
        return f'website {m.group(1)}'
    return ''


# hutten waar de regel niet voor geldt, met wie het besloot
UITZONDERING = {
    'w70732810': ('anders', 'uitzondering (Victor, 30-12-2026): Höllensteinhütte is een privéhut met kamers en arrangementen, '
                            'ook al staat hij in de Hüttenfinder'),
}


def regel(r):
    if r['Type'] == 'onbemand':
        return 'onbemand', '', None
    if r['ID'] in UITZONDERING:
        return *UITZONDERING[r['ID']], None
    p, hoe = zoek(r)
    if p and is_hut(p):
        return 'berghut', f"op alpenverein.at als '{p['Naam']}' ({hoe})", p
    b = av_beheer(r)
    if b:
        return 'berghut', f'hut van de Alpenverein, niet op alpenverein.at ({b})', p
    w = f"op alpenverein.at als partnerbedrijf '{p['Naam']}'; " if p else ''
    if 'alm' in r['Naam'].lower():
        return 'alm', w + "'alm' in de naam", p
    return 'anders', w + 'niet op alpenverein.at, geen alm in de naam', p


if __name__ == '__main__':
    schrijven = '--schrijf' in sys.argv
    overgang, lijst = collections.Counter(), []
    for pad in sorted(HUTTEN.glob('AT-*.csv')):
        rs = lees(pad)
        for r in rs:
            nieuw, waarom, p = regel(r)
            if nieuw != r['Type']:
                overgang[(r['Type'] or '(leeg)', nieuw)] += 1
                lijst.append((pad.stem[3:], r['Naam'], r['Hoogtemeters'], r['Type'] or '(leeg)', nieuw, waarom))
                r['Type'] = nieuw
        if schrijven:
            schrijf(pad, KOL, rs)
    for (a, b), n in sorted(overgang.items(), key=lambda x: -x[1]):
        print(f'{a:>9} -> {b:<8} {n}')
    print(len(lijst), 'hutten krijgen een ander type', '(geschreven)' if schrijven else '(nog niets geschreven, gebruik --schrijf)')
    if '--lijst' in sys.argv:
        for x in lijst:
            print(' | '.join(x))
