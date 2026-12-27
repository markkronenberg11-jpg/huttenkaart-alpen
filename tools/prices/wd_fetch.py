# Haal berghutten (Q182676) met website en beheerder uit Wikidata, in 10 vakken over de Alpen.
# Uitvoer: /tmp/w/wd/all.json (lijst SPARQL-bindings). Daarna: wd_match.py
import subprocess,json,time,os
os.makedirs('/tmp/w/wd',exist_ok=True)
T='''SELECT ?h ?hLabel ?coord ?web ?opLabel ?ownLabel WHERE {
  SERVICE wikibase:box { ?h wdt:P625 ?coord . bd:serviceParam wikibase:cornerSouthWest "Point(%s %s)"^^geo:wktLiteral . bd:serviceParam wikibase:cornerNorthEast "Point(%s %s)"^^geo:wktLiteral . }
  ?h wdt:P31 wd:Q182676 .
  OPTIONAL { ?h wdt:P856 ?web }
  OPTIONAL { ?h wdt:P137 ?op }
  OPTIONAL { ?h wdt:P127 ?own }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "de,it,fr,en". }
}'''
out=[]
xs=[4.9,7.3,9.7,12.1,14.4,16.6]; ys=[43.6,46.0,48.4]
for i in range(5):
  for j in range(2):
    q=T%(xs[i],ys[j],xs[i+1],ys[j+1]); open('/tmp/w/wd/q1.rq','w').write(q)
    d=None
    for a in range(3):
      subprocess.run(['curl','-s','-m','120','-G','https://query.wikidata.org/sparql','--data-urlencode','query@/tmp/w/wd/q1.rq','-H','Accept: application/sparql-results+json','-A','hut-map-builder/0.1 (personal project)','-o','/tmp/w/wd/r1.json'])
      try: d=json.loads(open('/tmp/w/wd/r1.json').read())['results']['bindings']; break
      except Exception: d=None; time.sleep(5)
    print(i,j,None if d is None else len(d),flush=True)
    if d: out+=d
json.dump(out,open('/tmp/w/wd/all.json','w'))
print(len(out))
