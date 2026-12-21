import json,sys
from shapely.geometry import Polygon
from shapely.ops import unary_union
f=sys.argv[1];D=json.load(open(f));E=D['eras']['hr']
oz=[Polygon(p[0],p[1:]) for t in E['T'] if t.get('oz') for p in t['polys']]
U=unary_union([g.buffer(0.3) for g in oz]).buffer(-0.3).simplify(0.12)
ring=lambda R:[[round(x,2),round(y,2)] for x,y in list(R.coords)[:-1]]
W=[]
for G in getattr(U,'geoms',[U]):
    if G.area<4: continue
    W.append([ring(G.exterior)]+[ring(h) for h in G.interiors if Polygon(h).area>=4])
print('pezzi',len(W),[len(r) for p in W for r in p])
E['oz']['walls']=[W,W,W]
json.dump(D,open(f,'w'),ensure_ascii=False,separators=(',',':'))
