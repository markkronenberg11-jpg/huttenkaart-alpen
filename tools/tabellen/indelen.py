"""Eerste indeling in categorieën voor hutten die nog geen categorie hebben: python3 tools/tabellen/indelen.py
Gebruikt alleen wat al in de tabellen, huts.json en prices.json staat. Een naam als 'rifugio' bewijst niet dat je er kunt slapen:
zonder bed, prijs, boekingssite, winterruimte, alpenvereniging of gebergte blijft een hut 'slapen onbekend'.
Een categorie die al is ingevuld, blijft staan. Daarna bijwerken.py draaien."""
import collections, json, re
from gemeen import HUTTEN, KOL, ONLINE, ROOT, lees, schrijf

H = {h['i']: h for h in json.load(open(ROOT / 'huts.json', encoding='utf-8'))}
P = json.load(open(ROOT / 'prices.json', encoding='utf-8'))
VER = re.compile(r'\b(SAC|CAS|CAI|C\.A\.I|C\.A\.F|CAF|FFCAM|SAT|UTOE|AACZ|AVS|DAV|ÖAV|OeAV|ÖTK|TVN)\b|alpenverein|alpen-?club|club alpin|alpinisti|touristenklub|touristenverein|'
                 r'naturfreunde|amis de la nature|sektion|section|sezione|touristes du dauphin|secziun', re.I)
# gasthof, hotel, restaurant, vakantiehuis: geen berghut en geen alm
AND = re.compile(r'\b(alpen)?gasth(of|aus)|\bhotel|\bhôtel|\balbergo|\bgarni\b|\bristorante|\brestaurant|bergrestaurant|\btrattoria|\blocanda|\bosteria|\bagritur|\bagroturismo|b&b|\bostello|\bhostel|'
                 r'\bauberge|\bg[iîÎ]tes?\b|\bpension\b|\bferien(dorf|haus|wohnung)|\bappartement|\bapartment|\bcamping|\bbuvette|\bschneebar|\bcaf[eé]\b|\bbar\b|\bscout', re.I)
ALM = re.compile(r'alm(e|en)?\b|\balm|alp(e|en|age|wirtschaft)?\b|\bmalg[ah]|\bcaser[ae]\b|\balpeggio|schwaig|stafel\b|\bpra alpage|\bütia de |\bjausenstation|\bsenn(erei|hütte)', re.I)
# een alm die zich hut, rifugio of refuge noemt, volgt de naam
HUT = re.compile(r'\brif(ugio|\.)|\brefuge|\bcapanna|\bcabane|\bc(h)?amon?na|\bchamanna|\bschutzh|\bbivacco|hütte\b|haus\b|\bhospi[zc]', re.I)


def slaapt(r):
    """Waaruit blijkt dat je er kunt slapen; leeg als we dat niet weten."""
    h = H.get(r['Id'], {})
    if r['Richtprijs overnachting'] or r['Richtprijs halfpension']:
        return 'prijs'
    if re.match(r'[1-9]', str(h.get('beds', ''))):
        return 'bedden'
    if ONLINE.search(r['Reserveren']):
        return 'boekingssite'
    if h.get('wr') and str(h['wr']).lower() != 'no' or 'winterruimte' in r['Opmerking']:
        return 'winterruimte'
    if 'andere hut' not in r['Opmerking'] and any(P.get(r['Id'], {}).get('c', {}).get(k) for k in ('lager', 'kamer', 'hp')):
        return 'prijslijst'
    if re.search(r'slapen kan|slaapplaatsen (in|voor)', r['Opmerking']):
        return 'opmerking'
    return ''


def indeling(r):
    if r['Type'] == 'onbemand':
        return 'onbemand', 'type'
    if r['Type'] == 'geen slaapplaats':
        return 'alm zonder slaapplaats', 'type'
    s, n = slaapt(r), r['Hut']
    ver = bool(VER.search(H.get(r['Id'], {}).get('op', '') + ' ' + n))
    if AND.search(n) and not ver and not re.search(r'\brif(ugio|\.)|\brefuge|\bcapanna|\bcabane|\bberggasthaus', n, re.I):
        return 'anders', 'naam'
    if ver:
        return 'berghut', 'vereniging'
    if ALM.search(n) and not HUT.search(n):
        s = '' if s == 'prijslijst' else s      # bij almen gaat zo'n lijst soms over eten of een kabelbaan
        return ('alm met slaapplaats', s) if s else ('slapen onbekend', '')
    if s or r['Gebied']:
        return 'berghut', s or 'gebied'
    return 'slapen onbekend', ''


if __name__ == '__main__':
    import sys
    tel, uit = collections.Counter(), []
    for pad in sorted(HUTTEN.glob('*.csv')):
        rs = lees(pad)
        for r in rs:
            if not r['Categorie']:
                r['Categorie'], waarom = indeling(r)
                tel[r['Categorie'], waarom] += 1
                uit.append((r['Categorie'], waarom, r['Hut'], pad.stem, r['Opmerking']))
        if '--proef' not in sys.argv:
            schrijf(pad, KOL, rs)
    for k, v in sorted(tel.items()):
        print(v, *k)
    if '--proef' in sys.argv:
        for u in sorted(uit):
            print(' | '.join(u), file=sys.stderr)
