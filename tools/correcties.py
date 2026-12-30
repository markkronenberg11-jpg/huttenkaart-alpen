"""Herstelt bekende fouten in huts.json en prices.json aan de hand van tools/correcties.json (#17).

  python3 tools/correcties.py [map met huts.json en prices.json; standaard de repo]

build_data3.py en prices_extract.py roepen dit zelf aan, zodat de fouten niet terugkomen als de data opnieuw gemaakt wordt.
Draai na een wijziging in de prijzen of regio's ook region_est.py (est.json).
"""
import json, pathlib, sys

HIER = pathlib.Path(__file__).resolve().parent
MAP = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else HIER.parent
C = json.load(open(HIER / 'correcties.json', encoding='utf-8'))


def bewaar(pad, d):
    pad.write_text(json.dumps(d, ensure_ascii=False, separators=(',', ':')), encoding='utf-8')


pad = MAP / 'huts.json'
if pad.exists():
    plaats = {**C['land'], **C['regio']}
    huts, n = json.load(open(pad, encoding='utf-8')), 0
    for h in huts:
        goed = plaats.get(h['i'])
        if goed and [h['c'], h['r']] != goed[:2]:
            h['c'], h['r'] = goed[:2]
            n += 1
    bewaar(pad, huts)
    print(n, 'hutten naar het juiste land of de juiste regio')

pad = MAP / 'prices.json'
if pad.exists():
    prijs, n = json.load(open(pad, encoding='utf-8')), 0
    for i, (_, bron) in C['geen_prijslijst'].items():
        if i in prijs and prijs[i]['u'] == bron:    # een latere, goede prijslijst blijft staan
            del prijs[i]
            n += 1
    bewaar(pad, prijs)
    print(n, 'verkeerde prijslijsten weg')
