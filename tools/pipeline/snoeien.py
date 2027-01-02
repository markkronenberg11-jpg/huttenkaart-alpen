"""Snoeien van hutroutes: één regel voor alle scripts die routes.json maken of aanvullen.

Een directe route blijft weg als je via andere hutten bijna even snel bent. Wat telt is de hele omweg: de som van de
deelstukken. De oude regel keek alleen naar het langste deelstuk. Zo viel Essener-Rostocker Hütte - Johannishütte
(4:10 uur, bovenlangs) weg, omdat Essener-Rostocker Hütte - Islitzeralm (2:45) en Islitzeralm - Johannishütte (4:05,
terug 3:20) elk kort genoeg waren, terwijl die omweg door het dal samen 6:50 uur duurt.
"""
import collections, heapq

FACTOR = 1.25   # een directe route blijft als de omweg in een van de richtingen minstens een kwart langer duurt ...
MINUUR = .5     # ... en minstens een half uur
MAXUUR = 9      # langer dan dit is geen dagtocht


def snoei(nieuw, bestaand=()):
    """Geeft de routes uit `nieuw` die blijven. Elke route is een dict met a, b, tab en tba (uren).
    `bestaand` zijn routes die er al zijn: die blijven altijd en tellen mee als omweg.
    De kortste routes gaan voor; daardoor is de omweg altijd opgebouwd uit routes die echt op de kaart staan."""
    buur = collections.defaultdict(dict)

    def erbij(r):
        for a, b, t in ((r['a'], r['b'], r['tab']), (r['b'], r['a'], r['tba'])):
            buur[a][b] = min(t, buur[a].get(b, 99))

    def omweg(a, b, grens):
        """is er een weg van a naar b over bestaande routes die korter dan `grens` uur duurt?"""
        best = {a: 0}; rij = [(0, a)]
        while rij:
            d, u = heapq.heappop(rij)
            if u == b: return True
            if d > best[u]: continue
            for v, t in buur[u].items():
                if d + t < grens and d + t < best.get(v, 99): best[v] = d + t; heapq.heappush(rij, (d + t, v))
        return False

    for r in bestaand: erbij(r)
    grens = lambda t: max(t * FACTOR, t + MINUUR)
    houd = set()
    for i in sorted(range(len(nieuw)), key=lambda i: nieuw[i]['tab'] + nieuw[i]['tba']):
        r = nieuw[i]
        if r['b'] in buur[r['a']] or min(r['tab'], r['tba']) > MAXUUR: continue
        if omweg(r['a'], r['b'], grens(r['tab'])) and omweg(r['b'], r['a'], grens(r['tba'])): continue
        houd.add(i); erbij(r)
    return [r for i, r in enumerate(nieuw) if i in houd]
