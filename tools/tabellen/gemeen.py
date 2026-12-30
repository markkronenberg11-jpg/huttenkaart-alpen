"""Gedeeld door maak.py en bijwerken.py: kolommen, bestandsnamen, lezen en schrijven."""
import csv, io, pathlib, re, unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[2]
TAB = ROOT / 'tabellen'
HUTTEN = TAB / 'hutten'
EXTRA = ROOT / 'tools/tabellen/kaart-extra.csv'      # boekingslinks en opmerkingen: niet in de tabellen, wel nodig voor de kaart
KOL = ['ID', 'Naam', 'Hoogtemeters', 'Land', 'Provincie', 'Gebied', 'Type', 'Slapen', 'Eten', 'Halfpension', 'Open',
       'Richtprijs overnachting', 'Richtprijs halfpension', 'Reserveren via', 'Telefoon', 'Mail', 'Foto',
       'Toppen dichtbij', 'Klettersteigen dichtbij', 'Andere activiteiten', 'Website',
       'Opgehaald op', 'Nagekeken op', 'Status', 'Bron']
LAND = {'AT': 'Oostenrijk', 'CH': 'Zwitserland', 'FR': 'Frankrijk', 'IT': 'Italië'}
SOORT = {'AT': 'deelstaat', 'CH': 'kanton', 'FR': 'departement', 'IT': 'provincie'}


def slug(s):
    s = unicodedata.normalize('NFKD', s.replace('ß', 'ss')).encode('ascii', 'ignore').decode()
    return re.sub(r'[^A-Za-z0-9]+', '-', s).strip('-')


def lees(pad):
    """Leest ook een CSV die Excel met puntkomma's of een BOM heeft bewaard."""
    ruw = pad.read_bytes()
    try:
        t = ruw.decode('utf-8-sig')
    except UnicodeDecodeError:
        t = ruw.decode('cp1252')
    kop = t.split('\n', 1)[0]
    return list(csv.DictReader(io.StringIO(t, newline=''), delimiter=';' if kop.count(';') > kop.count(',') else ','))


def schrijf(pad, kol, rijen):
    pad.parent.mkdir(parents=True, exist_ok=True)
    with open(pad, 'w', encoding='utf-8', newline='') as f:
        w = csv.DictWriter(f, kol, lineterminator='\n')
        w.writeheader()
        w.writerows(rijen)


# leeg = we weten het nog niet. Onbemande hutten staan wel in de tabel, maar tellen niet mee
TYPES = ('berghut', 'alm', 'onbemand', 'anders', '')
JANEE = ('true', 'false', '')
VIA = ('online boeken', 'aanvraagformulier', 'website', 'e-mail of telefoon', 'e-mail', 'telefoon', 'niet nodig', '')
# de vier dingen die bekend moeten zijn voor 'compleet'
NODIG = ('open', 'prijs', 'contact', 'foto')


def mist(r):
    """Wat er nog ontbreekt voor 'compleet'. Een streepje bij de prijs telt mee: dan is bevestigd dat je er niet kunt slapen."""
    ok = {'open': r['Open'], 'prijs': r['Richtprijs overnachting'] and r['Slapen'], 'contact': r['Telefoon'] or r['Mail'] or r['Website'], 'foto': r['Foto'] == 'ja'}
    return [k for k in NODIG if not ok[k]]


def status(r):
    m = mist(r)
    r['Status'] = 'telt niet mee' if r['Type'] == 'onbemand' else 'compleet' if not m else 'leeg' if len(m) == len(NODIG) else 'deels'


def rij_fout(r):
    """Waarden die elkaar tegenspreken of niet mogen, anders klopt de telling niet."""
    for k, mag in (('Type', TYPES), ('Slapen', JANEE), ('Eten', JANEE), ('Halfpension', JANEE), ('Foto', ('ja', 'nee')), ('Reserveren via', VIA)):
        if r[k] not in mag:
            return f"{k} is '{r[k]}', moet een van deze zijn: {', '.join(x or '(leeg)' for x in mag)}"
    for k, p in (('Slapen', 'Richtprijs overnachting'), ('Halfpension', 'Richtprijs halfpension')):
        if (r[k] == 'false') != (r[p] == '-'):
            return f"{k} is '{r[k]}' en {p} is '{r[p]}': een streepje hoort precies bij false"
        if r[p] and r[p] != '-' and r[k] != 'true':
            return f"er staat een prijs bij {p}, maar {k} is niet true"
    if r['Slapen'] == 'false' and r['Halfpension'] != 'false':
        return 'zonder slaapplaats kan er geen halfpension zijn'
    return ''


def via(r):
    """Vult Reserveren via in als het leeg is en we alleen een mailadres of telefoonnummer hebben."""
    if not r['Reserveren via'] and r['Slapen'] != 'false':
        r['Reserveren via'] = 'e-mail of telefoon' if r['Mail'] and r['Telefoon'] else 'e-mail' if r['Mail'] else 'telefoon' if r['Telefoon'] else ''


def recht(r):
    """Excel maakt van true en false hoofdletters, en van een streepje soms een langer streepje."""
    for k in ('Slapen', 'Eten', 'Halfpension'):
        r[k] = {'waar': 'true', 'onwaar': 'false'}.get(r[k].strip().lower(), r[k].strip().lower())
    for k in ('Richtprijs overnachting', 'Richtprijs halfpension'):
        r[k] = '-' if r[k].strip() in ('-', '–', '—') else r[k].strip()
