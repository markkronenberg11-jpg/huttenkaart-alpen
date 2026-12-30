"""Gedeeld door maak.py en bijwerken.py: kolommen, bestandsnamen, lezen en schrijven."""
import csv, io, pathlib, re, unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[2]
TAB = ROOT / 'tabellen'
HUTTEN = TAB / 'hutten'
KOL = ['Hut', 'Land', 'Provincie', 'Gebied', 'Type', 'Categorie', 'Open', 'Richtprijs overnachting', 'Richtprijs halfpension',
       'Reserveren', 'Reserveren via', 'Foto', 'Foto goed genoeg', 'Bron', 'Opgehaald op', 'Nagekeken op', 'Status', 'Ontbreekt',
       'Opmerking', 'Website', 'Hoogte (m)', 'Id']
# kolommen die gevuld moeten zijn voor 'compleet'; halfpension telt niet mee, want niet elke hut heeft het
NODIG = [('Open', 'open'), ('Richtprijs overnachting', 'prijs'), ('Reserveren', 'reserveren'), ('Foto', 'foto')]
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


# alleen 'bewaard' telt mee; de andere staan wel in de tabel, maar hoeven niet te worden aangevuld
TYPES = ('bewaard', 'onbemand', 'geen slaapplaats')

# leeg = nog niet ingedeeld; de eerste vier zijn de indeling, de laatste twee zijn voor wat daar (nog) niet in past
CATEGORIEEN = ('berghut', 'alm met slaapplaats', 'alm zonder slaapplaats', 'onbemand', 'slapen onbekend', 'anders')


def categorie_fout(r):
    """Categorie en Type moeten bij elkaar passen, anders klopt de telling niet."""
    c = r['Categorie']
    if not c:
        return ''
    if c not in CATEGORIEEN:
        return f"categorie '{c}' moet een van deze zijn: {', '.join(CATEGORIEEN)}"
    mag = {'onbemand': ('onbemand',), 'geen slaapplaats': ('alm zonder slaapplaats', 'anders')}.get(
        r['Type'], ('berghut', 'alm met slaapplaats', 'slapen onbekend', 'anders'))
    return '' if c in mag else f"categorie '{c}' past niet bij type '{r['Type']}'"


def status(r):
    if r['Type'] in TYPES[1:]:
        r['Ontbreekt'], r['Status'] = '', 'telt niet mee'
        return
    mist = [n for k, n in NODIG if not r[k].strip() or (k == 'Foto' and r[k].strip().lower() == 'nee')]
    r['Ontbreekt'] = ', '.join(mist)
    r['Status'] = 'compleet' if not mist else 'leeg' if len(mist) == len(NODIG) else 'deels'


ONLINE = re.compile(r'hut-reservation\.org/|alpsonline\.org/|huetten-holiday\.com/huts/')


def via(r):
    """Hoe je reserveert. Boekingssites herkent dit zelf; bij een andere link blijft staan wat iemand invulde
    ('online boeken' of 'aanvraagformulier'), want dat is aan het adres niet te zien."""
    c = r['Reserveren'].strip()
    if not c or c == 'niet nodig':
        v = c
    elif ONLINE.search(c):
        v = 'online boeken'
    elif 'http' in c:
        v = r.get('Reserveren via') if r.get('Reserveren via') in ('online boeken', 'aanvraagformulier') else 'website'
    else:
        v = 'e-mail of telefoon' if '@' in c and re.search(r'\+?\d{5}|\+\d', c) else 'e-mail' if '@' in c else 'telefoon'
    r['Reserveren via'] = v
