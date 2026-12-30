import urllib.request,urllib.parse,json
q='''SELECT ?h ?hLabel ?c ?e ?site WHERE { ?h wdt:P31/wdt:P279* wd:Q182676; wdt:P17 wd:Q40; wdt:P625 ?c. OPTIONAL{?h wdt:P2044 ?e} OPTIONAL{?h wdt:P856 ?site} SERVICE wikibase:label { bd:serviceParam wikibase:language "de,en". } }'''
r=urllib.request.Request('https://query.wikidata.org/sparql?'+urllib.parse.urlencode(dict(query=q,format='json')),headers={'User-Agent':'hut-map-builder/0.1 (personal project)'})
b=json.load(urllib.request.urlopen(r,timeout=60))['results']['bindings'];o={}
for x in b:
    lo,la=map(float,x['c']['value'][6:-1].split());o[x['h']['value'].split('/')[-1]]=dict(n=x['hLabel']['value'],la=la,lo=lo,e=x.get('e',{}).get('value'),w=x.get('site',{}).get('value'))
json.dump(o,open('wd.json','w'),ensure_ascii=False);print(len(o))
