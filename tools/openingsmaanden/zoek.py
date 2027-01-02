"""Zoekt in de opgehaalde pagina's (/tmp/w/web/<id>.json, van tools/tabellen/ophalen.py) de zinnen over het seizoen.
Dit wijst alleen aan waar het staat; de maanden vul je zelf in na het lezen, zodat een gok nooit in de tabel komt.
  python3 tools/openingsmaanden/zoek.py id [id ...]      (zonder id's: alle bestanden)"""
import json, pathlib, re, sys
W = pathlib.Path('/tmp/w/web')
MND = r'j[äa]n(?:ner|uar)?|feb(?:ruar|er)?|m[äa]rz|apr(?:il)?|mai|jun[i]?|jul[i]?|aug(?:ust)?|sept?(?:ember)?|okt(?:ober)?|nov(?:ember)?|dez(?:ember)?'
TIJD = re.compile(rf'\b(?:{MND})\b|\d\d?\.\s?(?:0?[1-9]|1[0-2])\.(?!\d*:)|ganzj[äa]hrig|sommersaison|wintersaison|sommer|winter|pfingsten|ostern|weihnacht|almabtrieb', re.I)
OPEN = re.compile(r'ge[öo]ffnet|[öo]ffnung|offen|saison|betriebs(?:zeit|urlaub|ferien)|geschlossen|ruhetag|bewirtschaftet|bewartet|ganzj[äa]hrig|ge[öo]ffnete|f[üu]r (?:euch|sie) da|sommerbetrieb|winterbetrieb', re.I)


def zinnen(t):
    L = [x.strip() for x in t.split('\n') if x.strip()]
    uit = []
    for i, x in enumerate(L):
        if OPEN.search(x):
            blok = ' / '.join(L[i:i + 4]) if len(x) < 90 else x
            if TIJD.search(blok):
                m = OPEN.search(blok).start()
                uit.append(blok[max(0, m - 160):m + 260])
    return list(dict.fromkeys(uit))


if __name__ == '__main__':
    for i in sys.argv[1:] or sorted(p.stem for p in W.glob('*.json')):
        d = json.load(open(W / f'{i}.json', encoding='utf-8'))
        print(f"\n## {i} {d['hut']}")
        gezien = set()
        for u, t in d['pag'].items():
            for z in zinnen(t):
                if z not in gezien and len(gezien) < 9:
                    gezien.add(z)
                    print(f'  [{u[:90]}] {z}')
