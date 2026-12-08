"""Bundle user-confirmed and rule-based supplemental road/rail connections."""
import argparse,json,time,urllib.request,urllib.parse
from pathlib import Path
from datetime import datetime,timezone
from concurrent.futures import ThreadPoolExecutor,as_completed
from build_routes import decode
ROOT=Path(__file__).resolve().parent
AGENT='TripsAtlas/1.0 (+https://github.com/audrkaba/trips)'
def read(name,prefix):return json.loads((ROOT/name).read_text(encoding='utf-8-sig').split(prefix,1)[1].strip().rstrip(';'))
def route_pair(key,t,locations):
 names=[t['origin'],t['destination']];kind=t['type']
 if kind=='train':
  params=[('profile',t.get('profile','non_tgv')),('points_encoded','false'),('instructions','false')]+[('point',str(locations[n].get('railLat',locations[n]['lat']))+','+str(locations[n].get('railLon',locations[n]['lon']))) for n in names]
  url='https://routing.openrailrouting.org/route?'+urllib.parse.urlencode(params)
 else:
  profile='auto' if kind=='car' else 'bus';req={'locations':[{'lat':locations[n]['lat'],'lon':locations[n]['lon']} for n in names],'costing':profile,'costing_options':{profile:{'shortest':True,'disable_hierarchy_pruning':True,'exclude_ferries':True}},'units':'kilometers'}
  url='https://valhalla1.openstreetmap.de/route?json='+urllib.parse.quote(json.dumps(req,separators=(',',':')))
 data=json.load(urllib.request.urlopen(urllib.request.Request(url,headers={'User-Agent':AGENT}),timeout=75))
 if kind=='train':
  path=data['paths'][0];route={'points':[[lat,lon] for lon,lat,*rest in path['points']['coordinates']],'distanceKm':path['distance']/1000,'profile':t.get('profile','non_tgv'),'source':'OpenRailRouting / OpenStreetMap','pathId':key}
 else:
  trip=data['trip'];assert trip.get('status')==0 and not trip['summary']['has_ferry'];points=[]
  for leg in trip['legs']:
   decoded=decode(leg['shape']);points.extend(decoded if not points else decoded[1:])
  route={'points':points,'distanceKm':trip['summary']['length'],'source':'Valhalla / OpenStreetMap','method':profile+' shortest=true, exclude_ferries=true'}
 assert len(route['points'])>2
 route.update(itinerary=names,connection=True,inferred=t.get('inferred',False),updatedAt=datetime.now(timezone.utc).isoformat())
 return route

def main():
 parser=argparse.ArgumentParser();parser.add_argument('--journeys');parser.add_argument('--workers',type=int,default=1);args=parser.parse_args()
 assert 1<=args.workers<=4,'At most four concurrent requests'
 config=read('journey_context.js','window.JOURNEY_CONTEXT = ');routes=read('routes.js','window.ROUTES = ')
 text=(ROOT/'cities.js').read_text(encoding='utf-8-sig');places=json.loads(text.split('const places = ',1)[1].split(';',1)[0]);locations={r[0]:{'lat':r[1],'lon':r[2]} for r in places};locations.update({r['name']:r for r in config['locations']})
 transfer=read('airport_transfers.js','window.AIRPORT_TRANSFERS = ');locations.update({r['name']:r for r in transfer['locations']})
 legs=[t for t in config['legs'] if t.get('draw') is not False]
 if args.journeys:legs.extend(json.loads(Path(args.journeys).read_text(encoding='utf-8')))
 for b in config['bases']:
  for a,z,kind in [(b['base'],b['via'],b['baseType']),(b['via'],b['gateway'],b['gatewayType'])]:legs.extend([{'origin':a,'destination':z,'type':kind},{'origin':z,'destination':a,'type':kind}])
 pairs={t['type']+'|'+t['origin']+'|'+t['destination']:t for t in legs}
 for key in list(routes):
  if routes[key].get('connection') and key not in pairs and (args.journeys or not routes[key].get('inferred')):del routes[key]
 def save():(ROOT/'routes.js').write_text('window.ROUTES = '+json.dumps(routes,ensure_ascii=False,separators=(',',':'))+';\n',encoding='utf-8')
 save();pending={key:t for key,t in pairs.items() if routes.get(key,{}).get('itinerary')!=[t['origin'],t['destination']]};errors=[]
 with ThreadPoolExecutor(max_workers=args.workers) as pool:
  tasks={pool.submit(route_pair,key,t,locations):key for key,t in pending.items()}
  for future in as_completed(tasks):
   key=tasks[future]
   try:
    routes[key]=future.result();save();print(key+': '+str(round(routes[key]['distanceKm'],2))+' km',flush=True)
   except Exception as e:errors.append(key);print('FAILED '+key+': '+str(e),flush=True)
 print('Bundled '+str(len(pairs)-len(errors))+'/'+str(len(pairs))+' supplemental directed routes.',flush=True)
 if errors:raise SystemExit(1)
if __name__=='__main__':main()
