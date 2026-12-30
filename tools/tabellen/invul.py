"""Zet nagekeken gegevens in de tabellen: python3 tools/tabellen/invul.py aanvulling.csv [datum]
Kolommen: ID, Bron, en verder de kolommen die je wilt invullen. Lege cellen laten de tabel zoals hij is, 'leeg' maakt leeg.
Een streepje is een waarde: 'niet van toepassing'. Boekingslink en Opmerking mogen ook; die gaan naar kaart-extra.csv voor de kaart.
Zet je Slapen of Halfpension op false, dan komt het streepje bij de prijs er vanzelf. Daarna bijwerken.py draaien.
(De bestanden in ingevuld/ van voor 30 december 2026 hebben nog de oude kolommen en zijn alleen om terug te kijken.)"""
import csv, datetime, sys
from gemeen import EXTRA, HUTTEN, KOL, lees, schrijf

nieuw = {r['ID']: r for r in csv.DictReader(open(sys.argv[1], encoding='utf-8'))}
dag = sys.argv[2] if len(sys.argv) > 2 else str(datetime.date.today())
extra = {r['ID']: r for r in lees(EXTRA)}
GEEN = ('ID', 'Naam', 'Gebied', 'Type', 'Bron', 'Foto', 'Boekingslink', 'Opmerking')      # alleen dit invullen is geen controle van de hut
klaar = set()
for n in nieuw.values():
    if set(n) - set(KOL) - {'Boekingslink', 'Opmerking'}:
        sys.exit(f"onbekende kolom {set(n) - set(KOL) - {'Boekingslink', 'Opmerking'}}")
for pad in HUTTEN.glob('*.csv'):
    rs = lees(pad)
    if not any(r['ID'] in nieuw for r in rs):
        continue
    for r in rs:
        n = nieuw.get(r['ID'])
        if not n:
            continue
        klaar.add(r['ID'])
        for k, v in n.items():
            if k in ('ID', 'Naam', 'Bron') or not v:
                continue
            doel = r if k in KOL else extra.setdefault(r['ID'], {'ID': r['ID'], 'Naam': r['Naam'], 'Boekingslink': '', 'Opmerking': ''})
            doel[k] = '' if v == 'leeg' else v
        if n.get('Slapen') == 'false':
            r['Halfpension'] = 'false'
        for k, p in (('Slapen', 'Richtprijs overnachting'), ('Halfpension', 'Richtprijs halfpension')):
            if r[k] == 'false':
                r[p] = '-'
            elif r[p] == '-':
                r[p] = ''
        if n.get('Bron'):
            r['Bron'] = n['Bron']
        if any(v for k, v in n.items() if k not in GEEN):
            r['Nagekeken op'] = dag
    schrijf(pad, KOL, rs)
schrijf(EXTRA, ['ID', 'Naam', 'Boekingslink', 'Opmerking'], [r for r in extra.values() if r['Boekingslink'] or r['Opmerking']])
print(len(klaar), 'hutten ingevuld', 'niet gevonden:' if set(nieuw) - klaar else '', *(set(nieuw) - klaar))
