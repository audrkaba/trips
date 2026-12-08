"""Bundle the confirmed Paris metro connection from official line 11 geometry."""
import json,urllib.request,urllib.parse,math,heapq
from pathlib import Path
ROOT=Path(__file__).resolve().parent
URL='https://data.iledefrance-mobilites.fr/api/explore/v2.1/catalog/datasets/traces-du-reseau-ferre-idf/records?'+urllib.parse.urlencode({'where':"res_com='METRO 11'",'limit':100})
def distance(a,b):return 6371*2*math.asin(min(1,math.sqrt(math.sin(math.radians(a[0]-b[0])/2)**2+math.cos(math.radians(a[0]))*math.cos(math.radians(b[0]))*math.sin(math.radians(a[1]-b[1])/2)**2)))
def main():
 data=json.load(urllib.request.urlopen(URL,timeout=60));graph={}
 def edge(a,b):
  graph.setdefault(a,{})[b]=distance(a,b);graph.setdefault(b,{})[a]=distance(a,b)
 for r in data['results']:
  if (r.get('date_mes') or '')[:4]>'2007':continue
  g=r['geo_shape']['geometry'];lines=[g['coordinates']] if g['type']=='LineString' else g['coordinates']
  for line in lines:
   points=[(round(lat,6),round(lon,6)) for lon,lat,*_ in line]
   for a,b in zip(points,points[1:]):edge(a,b)
 # Merge small coordinate discrepancies at segment joins only.
 ends=[n for n in graph if len(graph[n])==1]
 for i,a in enumerate(ends):
  for b in ends[i+1:]:
   if distance(a,b)<0.02:edge(a,b)
 start=min(graph,key=lambda n:distance(n,(48.8585,2.347)));end=min(graph,key=lambda n:distance(n,(48.8675,2.3641)))
 queue=[(0,start)];best={start:0};prev={}
 while queue:
  cost,a=heapq.heappop(queue)
  if a==end:break
  if cost>best[a]:continue
  for b,w in graph[a].items():
   if cost+w<best.get(b,float('inf')):best[b]=cost+w;prev[b]=a;heapq.heappush(queue,(cost+w,b))
 assert end in best,'Official line geometry is disconnected'
 points=[end]
 while points[-1]!=start:points.append(prev[points[-1]])
 points.reverse();assert 1<best[end]<4,(best[end],start,end)
 p=ROOT/'routes.js';routes=json.loads(p.read_text(encoding='utf-8').split('window.ROUTES = ')[1].strip().rstrip(';'))
 names=['Paris - Chatelet (Metro)','Paris - Republique']
 for reverse in [False,True]:
  ns=names[::-1] if reverse else names;key='train|'+'|'.join(ns)
  routes[key]={'points':points[::-1] if reverse else points,'distanceKm':best[end],'profile':'all_tracks','source':'Ile-de-France Mobilites / traces du reseau ferre (Licence Ouverte)','sourceUrl':URL,'itinerary':ns,'connection':True,'pathId':key,'method':'Metro 11 official geometry, sections opened by 2007'}
 p.write_text('window.ROUTES = '+json.dumps(routes,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
 print('Official Metro 11:',round(best[end],2),'km;',len(points),'points')
if __name__=='__main__':main()

