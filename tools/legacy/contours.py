import numpy as np, math, pickle, contourpy
from scipy.ndimage import median_filter, gaussian_filter
from shapely.geometry import LineString
A=np.load('/tmp/w/dem/dem12.npy'); z,x0,y0=map(int,open('/tmp/w/dem/dem12.txt').read().split())
A=gaussian_filter(median_filter(np.clip(A,0,4200),3),1.2)
gen=contourpy.contour_generator(z=A,name='serial',line_type='Separate')
out=[]
def tolonlat(c):
    px=c[:,0]/256+x0; py=c[:,1]/256+y0; n=2**z
    lon=px/n*360-180; lat=np.degrees(np.arctan(np.sinh(np.pi*(1-2*py/n))))
    return np.c_[lon,lat]
for lev in range(400,4000,20):
    for c in gen.lines(lev):
        if len(c)<6: continue
        g=LineString(tolonlat(c)).simplify(0.00005)
        k=3 if lev%500==0 else 2 if lev%100==0 else 1
        out.append((g,dict(ele=lev,k=k)))
print(len(out))
pickle.dump(out,open('/tmp/w/data/contours_alps.pkl','wb'))
