"""Woordenlijsten om uit een naam of beheerder af te leiden wat voor hut het is en of je er kunt slapen.
Gebruikt door ombouw.py, dat de oude kolommen verwacht (Hut, Id, Richtprijs overnachting, Opmerking)."""
import json, re
from gemeen import ROOT
ONLINE = re.compile(r'hut-reservation\.org/|alpsonline\.org/|huetten-holiday\.com/huts/')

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
