# Hutten, bergen en passen in de Alpen met foto (P18) uit Wikidata, in vakken. Uitvoer: /tmp/w/foto/wd.json
import json,subprocess,sys,time
T='''SELECT ?h ?hLabel ?coord ?img ?cat ?osm ?ele WHERE {
  SERVICE wikibase:box { ?h wdt:P625 ?coord . bd:serviceParam wikibase:cornerSouthWest "Point(%s %s)"^^geo:wktLiteral . bd:serviceParam wikibase:cornerNorthEast "Point(%s %s)"^^geo:wktLiteral . }
  ?h wdt:P18 ?img .
  VALUES ?k { %s } ?h wdt:P31 ?k .
  OPTIONAL { ?h wdt:P373 ?cat } OPTIONAL { ?h wdt:P11693 ?osm } OPTIONAL { ?h wdt:P2044 ?ele }
  SERVICE wikibase:label { bd:serviceParam wikibase:language "de,it,fr,sl,en". }
}'''
K='wd:Q182676 wd:Q8502 wd:Q207326 wd:Q1286517 wd:Q879641 wd:Q2624046 wd:Q133056 wd:Q46831 wd:Q8072 wd:Q875538 wd:Q27686 wd:Q41176 wd:Q3947 wd:Q22698 wd:Q3104518 wd:Q3777462'
out=[]
xs=[4.9,6.5,7.3,8.2,9.0,9.8,10.6,11.4,12.2,13.0,14.0,15.2,16.8];ys=[43.4,45.4,46.4,48.6]
for i in range(len(xs)-1):
  for j in range(3):
    for a in range(4):
      r=subprocess.run(['curl','-s','-m','90','-G','https://query.wikidata.org/sparql','--data-urlencode','query='+T%(xs[i],ys[j],xs[i+1],ys[j+1],K),'-H','Accept: application/sparql-results+json','-A','hut-map-builder/0.1 (personal project)'],capture_output=True).stdout
      try: d=json.loads(r)['results']['bindings'];break
      except Exception: d=None;print('retry',r[:120],flush=True);time.sleep(20)
    print(i,j,None if d is None else len(d),flush=True)
    out+=d or []
    json.dump(out,open('/tmp/w/foto/wd.json','w'))
print('KLAAR',len(out))
