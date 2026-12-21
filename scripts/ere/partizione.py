"""Rifà le aree delle ere come una partizione unica: niente buchi né sovrapposizioni fra aree vicine,
confini comuni identici e lisci. Uso: python3 partizione.py eras.json out.json [sigma] [res]"""
import json,sys,numpy as np
from scipy import ndimage as ndi
from skimage import measure
from skimage.draw import polygon as rpoly
from shapely.geometry import Polygon,MultiPolygon,Point
from shapely.ops import unary_union
src,dst=sys.argv[1],sys.argv[2]
SIG=float(sys.argv[3]) if len(sys.argv)>3 else 2.0   # unità della mappa
RES=float(sys.argv[4]) if len(sys.argv)>4 else 0.4
CLOSE=4.0      # fessure più strette di 2*CLOSE fra aree vengono chiuse
MINA=4.0; CORE='holomap/data/core.json'       # pezzi più piccoli di così spariscono
D=json.load(open(src)); E=D['eras']
def raster(T):
    xs=[x for t in T for p in t['polys'] for r in p for x,y in r]; ys=[y for t in T for p in t['polys'] for r in p for x,y in r]
    pad=SIG*4+CLOSE*2+2; x0,y0=min(xs)-pad,min(ys)-pad; W=int((max(xs)+pad-x0)/RES)+1; H=int((max(ys)+pad-y0)/RES)+1
    return x0,y0,W,H
for ek in ['hr','cw','gcw','nr']:
    T=E[ek]['T']; x0,y0,W,H=raster(T); n=len(T)
    lab=np.zeros((H,W),np.int16)  # 0 = vuoto; in caso di sovrapposizione vince l'area più piccola (le grandi la contornano)
    order=sorted(range(n),key=lambda i:-sum(Polygon(p[0],p[1:]).buffer(0).area for p in T[i]['polys']))
    for i in order:
        m=np.zeros((H,W),bool)
        for p in T[i]['polys']:
            for j,r in enumerate(p):
                a=np.array(r); rr,cc=rpoly((a[:,1]-y0)/RES,(a[:,0]-x0)/RES,(H,W))
                if j==0: m[rr,cc]=~m[rr,cc] if False else True
                else: m[rr,cc]=False
        lab[m]=i+1
    occ=lab>0
    rad=int(round(CLOSE/RES)); st=ndi.generate_binary_structure(2,1)
    st=np.hypot(*np.mgrid[-rad:rad+1,-rad:rad+1])<=rad
    closed=ndi.binary_closing(np.pad(occ,rad),structure=st)[rad:-rad,rad:-rad]|occ
    # ogni pixel delle fessure prende l'area più vicina
    _,(iy,ix)=ndi.distance_transform_edt(~occ,return_indices=True)
    full=np.where(closed,lab[iy,ix],0)
    s=SIG/RES; F=np.empty((n+1,H,W),np.float32)
    for i in range(n+1): F[i]=ndi.gaussian_filter((full==i).astype(np.float32),s)
    # i sistemi restano nell'area in cui erano: piccolo rinforzo attorno a ciascuno
    G0=[unary_union([Polygon(p[0],p[1:]).buffer(0) for p in t['polys']]) for t in T]
    S=json.load(open(CORE))['systems']; rb=int(3/RES); g=np.exp(-(np.mgrid[-rb:rb+1,-rb:rb+1]**2).sum(0)*(RES**2)/(2*1.0**2)).astype(np.float32)
    for q in S:
        cx,cy=int(round((q['x']-x0)/RES)),int(round((q['y']-y0)/RES))
        if not(rb<=cx<W-rb and rb<=cy<H-rb): continue
        P=Point(q['x'],q['y']);inn=[i for i in range(n) if G0[i].contains(P)]
        L=min(inn,key=lambda i:G0[i].area)+1 if inn else 0
        F[L,cy-rb:cy+rb+1,cx-rb:cx+rb+1]+=g
    arg=F.argmax(0)
    newT=[]
    for i in range(1,n+1):
        other=np.delete(F,i,0).max(0); f=F[i]-other
        if not (arg==i).any(): print(ek,'sparita',T[i-1]['name']); newT.append(None); continue
        rings=[]
        for c in measure.find_contours(np.pad(f,1,constant_values=-1),0):
            c=c-1; pts=[(x0+cx*RES,y0+cy*RES) for cy,cx in c]
            if len(pts)>=4: rings.append(Polygon(pts))
        # anelli -> poligoni con buchi (pari/dispari per contenimento)
        rings=[r.buffer(0) for r in rings if r.area>0]
        rings.sort(key=lambda r:-r.area); polys=[]
        for r in rings:
            depth=sum(1 for q in rings if q is not r and q.area>r.area and q.contains(r.representative_point()))
            if depth%2==0: polys.append([r,[]])
            else:
                par=[P for P in polys if P[0].contains(r.representative_point())]
                if par: min(par,key=lambda P:P[0].area)[1].append(r)
        out=[]
        for outer,holes in polys:
            g=outer
            for h in holes: g=g.difference(h)
            for G in getattr(g,'geoms',[g]):
                if G.area<MINA: continue
                G=G.simplify(0.12,preserve_topology=True)
                ring=lambda R:[[round(x,2),round(y,2)] for x,y in list(R.coords)[:-1]]
                out.append([ring(G.exterior)]+[ring(h) for h in G.interiors if Polygon(h).area>=MINA])
        t=dict(T[i-1]); t['polys']=out; newT.append(t)
        a0=sum(Polygon(p[0],p[1:]).buffer(0).area for p in T[i-1]['polys']); a1=sum(Polygon(p[0],p[1:]).area for p in out)
        print(f"{ek:4} {T[i-1]['name'][:38]:38} area {a0:8.0f} -> {a1:8.0f}  pezzi {len(T[i-1]['polys'])}->{len(out)}  punti {sum(len(r) for p in out for r in p)}")
    E[ek]['T']=[t for t in newT if t]
json.dump(D,open(dst,'w'),ensure_ascii=False,separators=(',',':'))
