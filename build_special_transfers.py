"""Bundle PisaMover's real funicular guideway, unsupported by the rail router."""
import argparse,json,math,heapq,urllib.request,xml.etree.ElementTree as ET
from pathlib import Path
ROOT=Path(__file__).resolve().parent
URL='https://www.openstreetmap.org/api/0.6/map?bbox=10.389,43.697,10.401,43.710'
def main():
 parser=argparse.ArgumentParser();parser.add_argument('--osm-map');args=parser.parse_args()
 raw=Path(args.osm_map).read_bytes() if args.osm_map else urllib.request.urlopen(urllib.request.Request(URL,headers={'User-Agent':'TripsAtlas/1.0 (+https://github.com/audrkaba/trips)'}),timeout=60).read()
 root=ET.fromstring(raw);nodes={n.attrib['id']:(float(n.attrib['lat']),float(n.attrib['lon'])) for n in root.findall('node')};graph={}
 def distance(a,b):return 111.195*math.hypot(a[0]-b[0],(a[1]-b[1])*math.cos(math.radians((a[0]+b[0])/2)))
 for w in root.findall('way'):
  tags={x.attrib['k']:x.attrib['v'] for x in w.findall('tag')}
  if tags.get('railway')!='funicular' or tags.get('name')!='Pisa Mover':continue
  refs=[x.attrib['ref'] for x in w.findall('nd')]
  for a,b in zip(refs,refs[1:]):graph.setdefault(a,{})[b]=distance(nodes[a],nodes[b]);graph.setdefault(b,{})[a]=distance(nodes[a],nodes[b])
 start=min(graph,key=lambda n:distance(nodes[n],(43.69867,10.39756)));end=min(graph,key=lambda n:distance(nodes[n],(43.707695,10.396366)))
 queue=[(0,start)];best={start:0};prev={}
 while queue:
  cost,a=heapq.heappop(queue)
  if a==end:break
  if cost>best[a]:continue
  for b,w in graph[a].items():
   if cost+w<best.get(b,float('inf')):best[b]=cost+w;prev[b]=a;heapq.heappush(queue,(cost+w,b))
 assert end in best and 1<best[end]<3
 ids=[end]
 while ids[-1]!=start:ids.append(prev[ids[-1]])
 points=[nodes[n] for n in reversed(ids)]
 p=ROOT/'routes.js';routes=json.loads(p.read_text(encoding='utf-8').split('window.ROUTES = ')[1].strip().rstrip(';'));names=['Pisa Airport (PSA)','Pisa Centrale']
 for reverse in [False,True]:
  ns=names[::-1] if reverse else names;key='train|'+'|'.join(ns);routes[key]={'points':points[::-1] if reverse else points,'distanceKm':best[end],'profile':'all_tracks','source':'OpenStreetMap / PisaMover funicular guideway','sourceUrl':URL,'itinerary':ns,'connection':True,'inferred':True,'pathId':key,'method':'Shortest path restricted to mapped Pisa Mover funicular ways'}
 p.write_text('window.ROUTES = '+json.dumps(routes,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
 p=ROOT/'airport_transfers.js';config=json.loads(p.read_text(encoding='utf-8').split('window.AIRPORT_TRANSFERS = ')[1].strip().rstrip(';'))
 for n in config['locations']:
  if n['name']==names[0]:n['lat'],n['lon']=points[0]
  if n['name']==names[1]:n['lat'],n['lon']=points[-1]
 p.write_text('window.AIRPORT_TRANSFERS = '+json.dumps(config,ensure_ascii=False,indent=2)+';\n',encoding='utf-8')
 print('PisaMover actual guideway:',round(best[end],2),'km;',len(points),'points')
if __name__=='__main__':main()
