# Beleefde client voor de Wikimedia-API's: één verzoek tegelijk, hoogstens 9 per minuut
# (limiet zonder contactgegevens is 10 per minuut, per IP-adres), en Retry-After wordt gevolgd.
import json,time,urllib.request,urllib.parse,urllib.error
UA={'User-Agent':'hut-map-builder/0.1 (personal project)'}
gedaan=[]
def get(host,**p):
    p.update(format='json',formatversion='2'); data=urllib.parse.urlencode(p).encode()
    for a in range(60):
        nu=time.time(); gedaan[:]=[t for t in gedaan if nu-t<60]
        if len(gedaan)>=9: time.sleep(60-(nu-gedaan[0])+.2)
        elif gedaan: time.sleep(max(0,gedaan[-1]+1-nu))
        gedaan.append(time.time())
        try: return json.load(urllib.request.urlopen(urllib.request.Request('https://'+host+'/w/api.php',data=data,headers=UA),timeout=60))
        except urllib.error.HTTPError as e:
            if e.code not in(429,503): raise
            r=int(e.headers.get('retry-after') or 15); print(e.code,'wacht',r,flush=True); time.sleep(r+.5)
    raise SystemExit('blijft geweigerd')
