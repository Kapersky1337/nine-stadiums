"""Separate OpenStreetMap footprint check. Geometry data © OpenStreetMap contributors, ODbL."""
from pathlib import Path
import json, csv
from math import cos, radians, hypot

ROOT=Path(__file__).resolve().parent
ways={o['id']:o for o in json.loads((ROOT/'fields.json').read_text())['elements']}
expected={'Seville':(22742138,22742144),'Sydney':(4385777,119388916)}
points={}
with (ROOT/'coordinates.csv').open(encoding='utf-8',newline='') as f:
    for r in csv.DictReader(f):
        pts=points.setdefault(r['points_to'],set())
        pts.add((float(r['link_lat']),float(r['link_lon'])))

def test(ring,lat,lon):
    """Even-odd ray cast. A local planar approximation estimates clearance to nearest edge."""
    if ring[0]!=ring[-1]:raise ValueError('Open ring')
    vertices=[((p['lon']-lon)*cos(radians(lat))*111195,(p['lat']-lat)*111195) for p in ring]
    crossings=0
    clearance=float('inf')
    for (x,y),(x2,y2) in zip(vertices,vertices[1:]):
        dx,dy=x2-x,y2-y
        if dx*dx+dy*dy==0:continue
        if (y>0)!=(y2>0) and x-y*dx/dy>0:crossings+=1
        t=min(1,max(0,-(x*dx+y*dy)/(dx*dx+dy*dy)))
        clearance=min(clearance,hypot(x+t*dx,y+t*dy))
    return crossings%2==1,clearance

for city,ids in expected.items():
    point,=points[city]
    for id in ids:
        shape=ways[id]
        inside,margin=test(shape['geometry'],*point)
        print(city,shape['tags']['leisure'],id,inside,'approx. clearance',round(margin,1),'m')
        if not inside:raise ValueError('Point outside expected site')
