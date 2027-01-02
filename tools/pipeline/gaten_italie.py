"""Officiële paden van Italiaanse regio's als lijnen.json voor gaten_officieel.py.  python3 -I gaten_italie.py <zuid-tirol.json|*.shp> <uit.json>
Zuid-Tirol: WFS https://geoservices1.civis.bz.it/geoserver/ows, laag p_bz-TransportNetwork:Routes-HikingTrails, srsName=EPSG:25832, outputFormat=application/json
  (in EPSG:4326 rondt die dienst af op 10 m, dus niet gebruiken).
Piemonte: https://www.datigeo-piem-download.it/direct/Geoportale/RegionePiemonte/PPR/rete_sentieristica.zip (CC BY 4.0).
Trentino: https://sentieri.sat.tn.it/download/sentierisat.shp.zip (SAT, ODbL). Het coördinatenstelsel komt uit het .prj-bestand."""
import json,sys
from pyproj import CRS,Transformer
f=sys.argv[1];L=[]
if f.endswith('.shp'):
    import shapefile
    T=Transformer.from_crs(CRS.from_wkt(open(f[:-3]+'prj').read()),4326,always_xy=True)
    for s in shapefile.Reader(f).iterShapes():
        d=[*s.parts,len(s.points)]
        L+=[s.points[a:b] for a,b in zip(d,d[1:])]
else:
    T=Transformer.from_crs(25832,4326,always_xy=True)
    for g in json.load(open(f))['features']:
        c=g['geometry'] and g['geometry']['coordinates']
        if c: L+=[c] if g['geometry']['type']=='LineString' else c
U=[[[round(x,6),round(y,6)] for x,y in zip(*T.transform([p[0] for p in l],[p[1] for p in l]))] for l in L if len(l)>1]
json.dump(U,open(sys.argv[2],'w'));print(len(U),'lijnen',U[0][:2])
