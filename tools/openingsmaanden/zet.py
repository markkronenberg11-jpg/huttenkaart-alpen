"""Zet gevonden openingsmaanden in de tabellen: python3 tools/openingsmaanden/zet.py aanvulling.csv
Kolommen: ID, Naam, Open, Bron, Opmerking. Alleen Open en de bron van de maanden veranderen ("open: <link>" achteraan in Bron);
'Nagekeken op' blijft leeg, want prijs, contact en de rest van de hut zijn hiermee niet nagekeken.
Hutten die niet in tabellen/hutten staan (Duitsland, Slovenië, Liechtenstein) komen in tabellen/openingsmaanden-overig.csv.
Voor Oostenrijk: gebruik tools/tabellen/invul.py. Daarna bijwerken.py en naar_kaart.py draaien."""
import csv, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / 'tabellen'))
from gemeen import EXTRA, HUTTEN, KOL, TAB, lees, schrijf

OVERIG, K2 = TAB / 'openingsmaanden-overig.csv', ['ID', 'Naam', 'Open', 'Bron', 'Opmerking']
nieuw = {r['ID']: r for r in lees(pathlib.Path(sys.argv[1]))}
extra = {r['ID']: r for r in lees(EXTRA)}
klaar = set()
for pad in sorted(HUTTEN.glob('*.csv')):
    rs = lees(pad)
    hier = [r for r in rs if r['ID'] in nieuw]
    for r in hier:
        n = nieuw[r['ID']]
        klaar.add(r['ID'])
        r['Open'] = n['Open']
        r['Bron'] = ' · '.join([x for x in r['Bron'].split(' · ') if x and not x.startswith('open: ')] + ['open: ' + n['Bron']])
        if n['Opmerking']:
            e = extra.setdefault(r['ID'], {'ID': r['ID'], 'Naam': r['Naam'], 'Boekingslink': '', 'Opmerking': ''})
            if n['Opmerking'] not in e['Opmerking']:
                e['Opmerking'] = '; '.join(x for x in (e['Opmerking'], n['Opmerking']) if x)
    if hier:
        schrijf(pad, KOL, rs)
over = {r['ID']: r for r in lees(OVERIG)} if OVERIG.exists() else {}
over.update({i: n for i, n in nieuw.items() if i not in klaar})
schrijf(OVERIG, K2, sorted(over.values(), key=lambda r: r['Naam']))
schrijf(EXTRA, ['ID', 'Naam', 'Boekingslink', 'Opmerking'], list(extra.values()))
print(len(klaar), 'hutten in de tabellen,', len(nieuw) - len(klaar), 'in', OVERIG.name)
