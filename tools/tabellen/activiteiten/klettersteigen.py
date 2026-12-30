"""Klettersteigen uit onze eigen vectortegels (o/12): klettersteigen.py <map van de site>  ->  /tmp/w/act/vf.json"""
import glob,json,math,sys
import mapbox_vector_tile as mvt
from multiprocessing import Pool
def een(f):
    _,z,x,y=f.rsplit('/',3);z=int(z);x=int(x);y=int(y[:-4]);n=2**z;u=[]
    d=mvt.decode(open(f,'rb').read(),default_options={'y_coord_down':True}).get('path')
    for q in (d or {'features':[]})['features']:
        if q['properties'].get('c')!='ferrata':continue
        g=q['geometry'];L=[g['coordinates']] if g['type']=='LineString' else g['coordinates']
        for l in L:u.append((q['properties'].get('n',''),[(round((x+a/4096)/n*360-180,5),round(math.degrees(math.atan(math.sinh(math.pi*(1-2*(y+b/4096)/n)))),5)) for a,b in l],q['properties']))
    return u
if __name__=='__main__':
    with Pool(4) as p:R=[u for r in p.imap_unordered(een,glob.glob(sys.argv[1]+'/o/12/*/*.pbf'),50) for u in r]
    json.dump(R,open('/tmp/w/act/vf.json','w'));print(len(R),sum(1 for r in R if r[0]),R[:3])
