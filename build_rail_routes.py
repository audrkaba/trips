"""Bundle railway paths; mirror outward itinerary unless return is overridden."""
import json,time,urllib.request,urllib.parse
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parent
AGENT='TripsAtlas/1.0 (+https://github.com/audrkaba/trips)'
ENDPOINT='https://routing.openrailrouting.org/route'
def read_js(name,prefix):return json.loads((ROOT/name).read_text(encoding='utf-8-sig').split(prefix,1)[1].strip().rstrip(';'))
def itinerary(config,a,b):
 for r in config['overrides']:
  if (r['from'],r['to'])==(a,b):return r.get('via',[]),r.get('transfers',[])
 for r in config['overrides']:
  if (r['from'],r['to'])==(b,a):return r.get('via',[])[::-1],r.get('transfers',[])[::-1]
 return [],[]
def station_point(config,a,b,name):
 for rule in config.get('endpointOverrides',[]):
  if {rule['from'],rule['to']}=={a,b} and name in rule['stations']:return rule['stations'][name]
 return config['stations'][name]

def main():
 s=(ROOT/'cities.js').read_text(encoding='utf-8-sig');places=json.loads(s.split('const places = ',1)[1].split(';',1)[0]);cities={alias.strip().lower():r[0] for r in places for alias in [r[0],*r[3:]]}
 config=read_js('rail_config.js','window.RAIL_CONFIG = ');trips=read_js('data.js','window.TRIPS = ');routes=read_js('routes.js','window.ROUTES = ')
 def save():(ROOT/'routes.js').write_text('window.ROUTES = '+json.dumps(routes,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
 pairs=sorted({tuple(sorted([cities[t['origin'].lower()],cities[t['destination'].lower()]])) for t in trips if t['type']=='train'})
 def ensure(a,b):
  via,transfers=itinerary(config,a,b);names=[a,*via,b];id='train|'+a+'|'+b
  profile=next((r['profile'] for r in config.get('profileOverrides',[]) if {r['from'],r['to']}=={a,b}),'non_tgv')
  if id in routes and routes[id].get('itinerary')==names and routes[id].get('profile')==profile:return routes[id]
  params=[('profile',profile),('points_encoded','false'),('instructions','false')]+[('point',','.join(map(str,station_point(config,a,b,n)))) for n in names]
  url=ENDPOINT+'?'+urllib.parse.urlencode(params)
  try:result=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':AGENT}),timeout=60))
  except urllib.error.HTTPError as error:raise RuntimeError(f'{id}: {error.read().decode()}') from error
  path=result['paths'][0]
  points=[[lat,lon] for lon,lat,*rest in path['points']['coordinates']]
  assert len(points)>2,id
  snapped=[[lat,lon] for lon,lat,*rest in path['snapped_waypoints']['coordinates']]
  routes[id]={'points':points,'distanceKm':path['distance']/1000,'source':'OpenRailRouting / OpenStreetMap','profile':profile,'itinerary':names,'transfers':transfers,'snappedWaypoints':snapped,'pathId':id,'updatedAt':datetime.now(timezone.utc).isoformat()}
  save();print(f'{id}: {len(points)} vertices, {path["distance"]/1000:.1f} km via {via}',flush=True);time.sleep(2)
  return routes[id]
 for a,b in pairs:
  if any({a,b}==set(pair) for pair in config.get('pendingConnections',[])):
   print(f'Pending transport confirmation: {a} / {b}',flush=True);continue
  forward=ensure(a,b);reverse_id='train|'+b+'|'+a
  reverse_via,reverse_transfers=itinerary(config,b,a);reverse_names=[b,*reverse_via,a]
  if reverse_names==forward['itinerary'][::-1]:
   mirrored={**forward,'points':forward['points'][::-1],'itinerary':reverse_names,'transfers':reverse_transfers,'snappedWaypoints':forward['snappedWaypoints'][::-1],'mirroredFrom':'train|'+a+'|'+b}
   if routes.get(reverse_id)!=mirrored:
    routes[reverse_id]=mirrored;save()
  else:ensure(b,a)
 print(f'Bundled {len(pairs)} railway connections in both directions.',flush=True)
if __name__=='__main__':main()
