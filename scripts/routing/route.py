import sys, json, math
sys.path.insert(0,'pylib')
import networkx as nx
F=json.load(open('seg.geojson'))['features']
ASPH={'primary','secondary','tertiary','residential','unclassified','living_street'}
G=nx.Graph()
def d(a,b):
    return math.hypot((a[0]-b[0])*math.cos(math.radians(42.6))*111320,(a[1]-b[1])*111320)
for f in F:
    g=f['geometry']; c=f['properties']['class']
    ls=[g['coordinates']] if g['type']=='LineString' else g['coordinates'] if g['type']=='MultiLineString' else []
    pen=1.0 if c in ('path','footway','track','steps') else 1.3 if c=='service' else 2.0
    for l in ls:
        l=[(round(x,6),round(y,6)) for x,y,*_ in l]
        for a,b in zip(l,l[1:]):
            if a!=b: G.add_edge(a,b,w=d(a,b)*pen,len=d(a,b),cls=c)
nodes=list(G.nodes)
def near(lat,lon): return min(nodes,key=lambda n:d(n,(lon,lat)))
def route(pts):
    out=[]
    for (a,b) in zip(pts,pts[1:]):
        p=nx.shortest_path(G,near(*a),near(*b),weight='w')
        out+= p if not out else p[1:]
    L=sum(G[a][b]['len'] for a,b in zip(out,out[1:])); asf=sum(G[a][b]['len'] for a,b in zip(out,out[1:]) if G[a][b]['cls'] in ASPH)
    return out,L,asf
if __name__=='__main__':
    for nm,pts in json.loads(sys.argv[1]).items():
        p,L,a=route(pts); print(nm,round(L),'m asfalt',round(a), 'snap',[round(d(near(*x),(x[1],x[0]))) for x in pts])
        json.dump([[y,x] for x,y in p],open(f'r_{nm}.json','w'))
