"""Zet nagekeken gegevens in de tabellen: python3 tools/tabellen/invul.py aanvulling.csv [datum]
Kolommen: Id, Bron, en verder de kolommen die je wilt invullen. Lege cellen laten de tabel zoals hij is, '-' maakt leeg.
Reserveren wordt vóór het bestaande contact gezet; Opmerking vervangt de automatische opmerking. Daarna bijwerken.py draaien."""
import csv, datetime, sys
from gemeen import HUTTEN, KOL, lees, schrijf

nieuw = {r['Id']: r for r in csv.DictReader(open(sys.argv[1], encoding='utf-8'))}
dag = sys.argv[2] if len(sys.argv) > 2 else str(datetime.date.today())
klaar = set()
for pad in HUTTEN.glob('*.csv'):
    rs = lees(pad)
    if not any(r['Id'] in nieuw for r in rs):
        continue
    for r in rs:
        n = nieuw.get(r['Id'])
        if not n:
            continue
        klaar.add(r['Id'])
        for k, v in n.items():
            if k in ('Id', 'Hut', 'Bron') or not v:
                continue
            if k not in KOL:
                sys.exit(f'onbekende kolom {k}')
            if k == 'Reserveren' and v != '-':
                soort = lambda x: 'mail' if '@' in x else 'link' if x.startswith('http') else 'tel'
                heeft = {soort(x) for x in v.split(' · ')}      # nieuw nummer of adres vervangt het oude
                oud = [x for x in r[k].split(' · ') if x and soort(x) not in heeft]
                v = ' · '.join([v] + oud)
            r[k] = '' if v == '-' else v
        if not n.get('Opmerking'):          # de automatische opmerkingen zijn nu achterhaald, behalve deze
            r['Opmerking'] = '; '.join(o for o in r['Opmerking'].split('; ') if o in ('heeft een winterruimte', 'staat mogelijk dubbel'))
        r['Bron'] = n['Bron']
        if any(v for k, v in n.items() if k not in ('Id', 'Hut', 'Gebied', 'Categorie', 'Bron', 'Foto', 'Opmerking')):   # alleen een foto, gebied of categorie is geen controle
            r['Nagekeken op'] = dag
    schrijf(pad, KOL, rs)
print(len(klaar), 'hutten ingevuld', 'niet gevonden:' if set(nieuw) - klaar else '', *(set(nieuw) - klaar))
