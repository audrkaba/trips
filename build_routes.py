"""Cache shortest road geometries. Existing successful routes are reused."""
import json,time,urllib.request,urllib.parse
from pathlib import Path
from datetime import datetime,timezone
ROOT=Path(__file__).resolve().parent
AGENT='TripsAtlas/1.0 (+https://github.com/audrkaba/trips)'
ENDPOINT='https://valhalla1.openstreetmap.de/route'
def read_js(path,prefix):
 return json.loads(path.read_text(encoding='utf-8-sig').split(prefix,1)[1].strip().rstrip(';'))
def decode(shape):
 result=[];i=0;lat=lon=0
 while i<len(shape):
  delta=[]
  for axis in range(2):
   value=shift=0
   while True:
    b=ord(shape[i])-63;i+=1;value|=(b&31)<<shift;shift+=5
    if b<32:break
   delta.append(~(value>>1) if value&1 else value>>1)
  lat+=delta[0];lon+=delta[1];result.append([round(lat/1e6,6),round(lon/1e6,6)])
 return result

def main():
 s=(ROOT/'cities.js').read_text(encoding='utf-8-sig');places=json.loads(s.split('const places = ',1)[1].split(';',1)[0])
 cities={alias.strip().lower():dict(name=r[0],lat=r[1],lon=r[2]) for r in places for alias in [r[0],*r[3:]]}
 trips=read_js(ROOT/'data.js','window.TRIPS = ')
 config=read_js(ROOT/'road_config.js','window.ROAD_CONFIG = ')
 out=ROOT/'routes.js'
 routes=read_js(out,'window.ROUTES = ') if out.exists() else {}
 def save():out.write_text('window.ROUTES = '+json.dumps(routes,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
 pairs={}
 for t in trips:
  if t['type'] not in ('bus','car'):continue
  a,b=cities.get(t['origin'].lower()),cities.get(t['destination'].lower())
  if not a or not b:
   print(f'Unresolved place: {t["origin"]} / {t["destination"]}',flush=True);continue
  pairs[t['type']+'|'+a['name']+'|'+b['name']]=(a,b,t['type'])
 for key,(a,b,kind) in sorted(pairs.items()):
  direct=next((r for r in config['overrides'] if (r['type'],r['from'],r['to'])==(kind,a['name'],b['name'])),None)
  reverse=next((r for r in config['overrides'] if (r['type'],r['from'],r['to'])==(kind,b['name'],a['name'])),None)
  via=direct.get('via',[]) if direct else reverse.get('via',[])[::-1] if reverse else []
  names=[a['name'],*via,b['name']]
  cached=routes.get(key)
  if cached and (cached.get('itinerary')==names or not cached.get('itinerary') and len(names)==2):continue
  profile='auto' if kind=='car' else 'bus'
  req={'locations':[{'lat':cities[name.lower()]['lat'],'lon':cities[name.lower()]['lon']} for name in names],'costing':profile,'costing_options':{profile:{'shortest':True,'disable_hierarchy_pruning':True,'exclude_ferries':True}},'units':'kilometers'}
  url=ENDPOINT+'?json='+urllib.parse.quote(json.dumps(req,separators=(',',':')))
  data=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':AGENT}),timeout=90))
  trip=data['trip'];assert trip.get('status')==0,data
  assert not trip['summary']['has_ferry'],key
  points=[]
  for leg in trip['legs']:
   decoded=decode(leg['shape']);points.extend(decoded if not points else decoded[1:])
  assert len(points)>2,key
  routes[key]={'points':points,'distanceKm':trip['summary']['length'],'source':'Valhalla / OpenStreetMap','itinerary':names,'method':profile+' shortest=true, disable_hierarchy_pruning=true, exclude_ferries=true','updatedAt':datetime.now(timezone.utc).isoformat(),'warnings':data.get('warnings',[])}
  save();print(f'{key}: {len(points)} vertices, {trip["summary"]["length"]} km',flush=True)
  time.sleep(2)
 ferries=json.loads((ROOT/'ferry_routes.json').read_text(encoding='utf-8'));routes.update(ferries)
 save()
 print(f'Cached {len(pairs)} directed road routes and {len(ferries)} directed ferry routes',flush=True)
if __name__=='__main__':main()
