"""Haalt losse pagina's op (zonder door te klikken) en toont de zinnen over het seizoen.
  python3 tools/openingsmaanden/haal_los.py lijst.tsv      regels: hutnaam<tab>url. Houdt zich aan robots.txt."""
import concurrent.futures as F, pathlib, re, sys, urllib.robotparser
from urllib.parse import urlsplit
sys.path.insert(0, str(pathlib.Path(__file__).parents[1] / 'tabellen')); sys.path.insert(0, str(pathlib.Path(__file__).parent))
from ophalen import UA, haal, net, tekst
from zoek import zinnen
UIT = pathlib.Path('/tmp/w/los'); UIT.mkdir(parents=True, exist_ok=True)
EN = re.compile(r'(open|season|closed)[^\n]{0,80}?(jan|feb|mar|apr|may|jun|jul|aug|sep|oct|nov|dec|year|summer|winter)', re.I)


def een(r):
    n, u = r
    try:
        s = urlsplit(u); p = urllib.robotparser.RobotFileParser()
        try: p.parse(haal(f'{s.scheme}://{s.netloc}/robots.txt')[2].decode('utf-8', 'ignore').splitlines())
        except Exception: p.allow_all = True
        if not p.can_fetch(UA, net(u)): return n, u, ['ROBOTS']
        v, soort, b = haal(u); t, _ = tekst(v, soort, b)
        (UIT / (re.sub(r'\W+', '_', u)[-120:] + '.txt')).write_text(t)
        z = zinnen(t) + [t[max(0, m.start() - 60):m.end() + 140].replace('\n', ' / ') for m in EN.finditer(t)]
        return n, u, list(dict.fromkeys(z))[:6] or ['niets over het seizoen']
    except Exception as e: return n, u, ['FOUT ' + str(e)[:80]]


if __name__ == '__main__':
    with F.ThreadPoolExecutor(12) as ex:
        for n, u, z in ex.map(een, [x.split('\t') for x in open(sys.argv[1]).read().split('\n') if x]):
            print(f'\n## {n}  {u}'); [print('   ', x[:400]) for x in z]
