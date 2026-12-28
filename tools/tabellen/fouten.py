"""Maakt tabellen/fouten-op-de-site.csv: verschillen tussen huts.json/prices.json en de tabellen, voor het herstel (#17)."""
import csv, json
from gemeen import HUTTEN, LAND, ROOT, TAB, lees, schrijf
huts = {h['i']: h for h in json.load(open(ROOT / 'huts.json'))}
prijs = json.load(open(ROOT / 'prices.json'))
uit = []
for pad in sorted(HUTTEN.glob('*.csv')):
    for r in lees(pad):
        h = huts[r['Id']]
        b = {'Id': r['Id'], 'Hut': r['Hut']}
        if LAND.get(h['c'], h['c']) != r['Land']:
            uit.append({**b, 'Fout': 'verkeerd land', 'Nu op de site': f"{LAND.get(h['c'], h['c'])} / {h['r']}", 'Moet zijn': f"{r['Land']} / {r['Provincie']}"})
        if 'hoort bij een andere hut' in r['Opmerking'] and r['Id'] in prijs:
            uit.append({**b, 'Fout': 'prijslijst van een andere hut', 'Nu op de site': prijs[r['Id']]['u'], 'Moet zijn': 'geen prijslijst'})
uit.sort(key=lambda r: (r['Fout'], r['Moet zijn'], r['Hut']))
schrijf(TAB / 'fouten-op-de-site.csv', ['Id', 'Hut', 'Fout', 'Nu op de site', 'Moet zijn'], uit)
print(len(uit), 'fouten')
