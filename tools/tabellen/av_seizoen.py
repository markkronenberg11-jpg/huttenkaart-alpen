"""Leest de openingstijden van alle Alpenverein-hutten (ÖAV en DAV) uit de pdf's van de ÖAV naar /tmp/w/av/seizoen.json: {hut: {zomer, winter}}."""
import json, os, re, subprocess, urllib.request
os.makedirs('/tmp/w/av', exist_ok=True)
uit = {}
for s in ('Sommer', 'Winter'):
    pad = f'/tmp/w/av/{s}.pdf'
    if not os.path.exists(pad):
        r = urllib.request.Request(f'https://eportal.alpenverein.at/skripts/AVOnlineHuettenbuch{s}.php', headers={'User-Agent': 'hut-map-builder/0.1 (personal project)'})
        open(pad, 'wb').write(urllib.request.urlopen(r, timeout=40).read())
    for blz in range(1, 40):
        for x in (0, 297):                  # twee kolommen
            t = subprocess.run(['pdftotext', '-layout', '-f', str(blz), '-l', str(blz), '-x', str(x), '-y', '0', '-W', '297', '-H', '842', pad, '-'], capture_output=True, text=True).stdout
            nu = None
            for l in t.split('\n'):
                l = l.strip()
                m = re.match(r'(.+), (\d{3,4})m$', l)
                if m:
                    nu = uit.setdefault(m[1], {'hoogte': int(m[2])})
                elif nu is not None and l and not re.match(r'(ÖAV|DAV|AV|AVS|Seite)\b', l):
                    nu[s] = (nu.get(s, '') + ' ' + l).strip()
json.dump(uit, open('/tmp/w/av/seizoen.json', 'w'), ensure_ascii=False, indent=0)
print(len(uit), 'hutten')
