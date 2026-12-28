"""Gedeeld door maak.py en bijwerken.py: kolommen, bestandsnamen, lezen en schrijven."""
import csv, io, pathlib, re, unicodedata

ROOT = pathlib.Path(__file__).resolve().parents[2]
TAB = ROOT / 'tabellen'
HUTTEN = TAB / 'hutten'
KOL = ['Hut', 'Land', 'Provincie', 'Gebied', 'Type', 'Open', 'Richtprijs overnachting', 'Richtprijs halfpension',
       'Reserveren', 'Foto', 'Foto goed genoeg', 'Bron', 'Opgehaald op', 'Nagekeken op', 'Status', 'Ontbreekt',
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


def status(r):
    mist = [n for k, n in NODIG if not r[k].strip() or (k == 'Foto' and r[k].strip().lower() == 'nee')]
    r['Ontbreekt'] = ', '.join(mist)
    r['Status'] = 'compleet' if not mist else 'leeg' if len(mist) == len(NODIG) else 'deels'
