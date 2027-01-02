"""Leest openingsmaanden uit tekst (Duits, Italiaans, Frans, Engels, Sloveens).
vind(tekst) -> [(soort, begin, eind, zin)]: soort 'r' = periode (begin/eind = (maand, dag of 0)), 'h' = hele jaar.
Dit stelt alleen voor: lees de zin zelf en zet wat zeker is in een CSV voor zet.py."""
import re
W = {1: r'j[äa]n(?:ner|uar|vier|uary|uarja|uar)?|gennaio|genn?', 2: r'feb(?:ruar|er|braio|bruary|ruarja)?|febbraio|f[ée]vr(?:ier)?', 3: r'm[äa]rz|marzo|mars|march|marca|m[äa]r|marec',
     4: r'apr(?:il(?:e|a)?)?|avril|avr', 5: r'mai|maggio|magg?|may|maja?|mag', 6: r'juni?|giugno|giu|juin|june|junija?', 7: r'juli?|luglio|lug|juil(?:let)?|july|julija?',
     8: r'aug(?:ust)?|agosto|ago|ao[uû]t|avgusta?|avg', 9: r'sept?(?:ember|embre|embra|t)?|settembre|sett?', 10: r'o[kc]t(?:ober|obre|obra)?|ottobre|ott', 11: r'nov(?:ember|embre|embra)?', 12: r'de[zc](?:ember|embra)?|dicembre|dic|d[ée]c(?:embre)?|dezember'}
MW = '|'.join(f'(?:{v})' for v in W.values())
KW = r"(?:(?:von |ab |from |dal(?:la|l')? ?|da |du |de |d'|des |le |il |od |the |early |late |mid-?|(?:ca|circa|env)\.? |anfang |mitte |ende |beginn? |inizio |met[àa] |fine |prim[oai] |d[ée]but |mi-?|fin |fin de |la |l'|sredin[ae] |konc[ae]? |začetk[ae] |zadnj\w+ |ultim\w+ |(?:last|first|second|third) |week-?end |(?:of|di|de|in|im|v) |(?:mo|di|mi|do|fr|sa|so|lun|mar|mer|gio|ven|sab|dom|sam|dim|mon|tue|wed|thu|fri|sat|sun)[a-zìé]*[.,]? )*)"
DATUM = rf"{KW}(?:(\d{{1,2}})(?:\.|°|º|er|st|nd|rd|th)?\s?(?:of |di |de )?)?({MW})\b\.?,?(?:\s?(?:20[12]\d|'\d\d))?"
NUM = r"(?:von |vom |dal |du |from |le |il |od )?(\d{1,2})\s?[./]\s?(0?[1-9]|1[0-2])\b\.?(?:[./]?\s?(?:20)?\d\d\b)?"
TOT = r"\s*(?:,?\s*(?:bis(?: zum| einschließlich| inkl\.?| voraussichtlich)?|al(?:la|l')?|a|ad|au|à|aux|to|until|till?|through|do|e|et|fino a(?:l|lla|d)?|sino a(?:l|lla)?|jusqu'(?:au|à|en)|and|und|in|-|–|—|/|>|→)\s*)+(?:zum |il |le |the |around |circa |ca\.? |env\.? )?"
DD = rf"(\d{{1,2}})\.?(?:er)?{TOT}{DATUM}"
R1, R2, R3 = re.compile(DATUM + TOT + DATUM, re.I), re.compile(NUM + TOT + NUM, re.I), None
JAAR = re.compile(r"ganzj[äa]hrig|ganze[ns]? jahr|das ganze jahr|tutto l.anno|annuale\b|toute l.ann[ée]e|à l.ann[ée]e|all year|year.round|(?:vse|celo) leto|sempre aperto|12 mesi", re.I)
OPEN = re.compile(r"ge[öo]ffnet|[öo]ffnung|offen|bewart|bewirt|saison|apert|apri|ouver|ouvr|gard[ée]|gardienn|open|season|odprt|obrat|oskrb|stagion|periodo|calendario|d[ée]cembre à|service|funziona|sommer|estat|estiv|été|summer|winter|invern|hiver", re.I)
NIET = re.compile(r"geschlossen|chius[oiae]|ferm[ée]|closed|zaprt|betriebsurlaub|ferien|ferie|€|eur\b|chf|preis|prezz|tarif|prix|halbpension|mezza pensione|demi-pension|skigebiet|impianti|funivia|seilbahn|télé|bahn\b|bus\b|parkplatz|webcam|konzert|festival|corso|kurs\b|photo|foto|arbeit|lavori|gesucht|cercasi|personal", re.I)
WINTER = re.compile(r"winter|invern|hiver|ski|\bzim", re.I)


def mnd(s):
    s = s.lower().strip('.')
    for k, v in W.items():
        if re.fullmatch(v, s): return k
    return 0


def vind(t):
    t = re.sub(r'\s+', ' ', t.replace('\u00a0', ' ').replace('’', "'"))
    uit = []
    def voeg(soort, a, b, m):
        v, n = t[max(0, m.start() - 110):m.start()], t[m.end():m.end() + 70]
        if not OPEN.search(v + ' ' + m[0] + ' ' + n): return
        uit.append((soort, a, b, (v[-80:] + '«' + m[0] + '»' + n[:50]), bool(NIET.search(v[-45:] + n[:25]))))
    for m in R1.finditer(t):
        a, b = mnd(m[2]), mnd(m[4])
        if a and b: voeg('r', (a, int(m[1] or 0)), (b, int(m[3] or 0)), m)
    for m in R2.finditer(t):
        if int(m[1]) < 32 and int(m[3]) < 32: voeg('r', (int(m[2]), int(m[1])), (int(m[4]), int(m[3])), m)
    for m in JAAR.finditer(t): voeg('h', None, None, m)
    return uit


K = ['jan', 'feb', 'mrt', 'apr', 'mei', 'jun', 'jul', 'aug', 'sep', 'okt', 'nov', 'dec']


def stuk(a, b):
    """(6,20),(9,30) -> 'jun–sep'. Een randmaand met hoogstens 5 open dagen telt niet mee."""
    x, y = a[0], b[0]
    if a[1] >= 27 and x != y: x = x % 12 + 1
    if 0 < b[1] <= 5 and x != y: y = (y - 2) % 12 + 1
    return K[x - 1] if x == y else f'{K[x - 1]}–{K[y - 1]}'


if __name__ == '__main__':
    for z, v in {'Geöffnet von Mitte Juni bis Ende September': 'jun–sep', 'aperto dal 20 giugno al 20 settembre': 'jun–sep', 'Gardé du 15 juin au 15 septembre 2026': 'jun–sep', "Periodo di apertura Dal 28/03 al 19/04 e dal 30/05 al 13/09": 'apr–apr', 'open from early June to mid-October': 'jun–okt',
                 'bewartet: 01.07.2026 - 03.10.2026': 'jul–sep', 'apertura: da giugno a settembre': 'jun–sep', 'refuge gardé de mi-juin à fin septembre': 'jun–sep', 'Koča je odprta od začetka junija do konca septembra': 'jun–sep', 'Hütte offen Ende Juni – Mitte Oktober': 'jun–okt', "ouvert de début juin à la mi-septembre": 'jun–sep', 'apertura estiva: dal 15 giugno fino alla fine di settembre': 'jun–sep'}.items():
        print([(stuk(a, b) if s == 'r' else 'hele jaar') for s, a, b, *_ in vind(z)], v, z)
