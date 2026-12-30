"""Zet nieuwe hutten in de tabellen. De csv heeft dezelfde kolommen als tabellen/hutten; hutten die er al staan, worden overgeslagen.
  python3 tools/tabellen/toevoegen.py tools/tabellen/ingevuld/<bestand>.csv      Draai daarna bijwerken.py"""
import pathlib, sys
from gemeen import HUTTEN, KOL, LAND, lees, schrijf, slug
code = {l: c for c, l in LAND.items()}
for r in lees(pathlib.Path(sys.argv[1])):
    pad = HUTTEN / f"{code[r['Land']]}-{slug(r['Provincie'])}.csv"
    rs = lees(pad)
    if any(x['ID'] == r['ID'] for x in rs):
        print('staat er al:', r['Naam']); continue
    s = slug(r['Naam']).lower()
    rs.insert(next((n for n, x in enumerate(rs) if slug(x['Naam']).lower() > s), len(rs)), r)    # de rest blijft staan zoals het stond
    schrijf(pad, KOL, rs)
    print(pad.name, r['Naam'])
