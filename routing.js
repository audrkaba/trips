// Existing journeys use bundled geometry; new bus pairs are calculated once on demand.
const routeFailures=new Map(),routePending=new Set();let routeQueue=Promise.resolve();
const routeId=t=>[t.type,city(t.origin).name,city(t.destination).name].join('|');
function decodeRouteShape(shape){let i=0,lat=0,lon=0;const points=[];while(i<shape.length){const delta=[];for(let axis=0;axis<2;axis++){let value=0,shift=0,b;do{b=shape.charCodeAt(i++)-63;value|=(b&31)<<shift;shift+=5}while(b>=32);delta.push(value&1?~(value>>1):value>>1)}lat+=delta[0];lon+=delta[1];points.push([lat/1e6,lon/1e6])}return points}
function routeStatus(){
 const messages=[],current=visible();
 if(routePending.size)messages.push(`Skaičiuojama trasų: ${routePending.size}`);
 const unknown=[...new Set(current.flatMap(t=>[t.origin,t.destination]).filter(n=>!city(n)))];
 if(unknown.length)messages.push('Patikslintinos vietovės: '+unknown.join(', '));
 const blocked=[...new Set(current.filter(t=>t.type==='train'&&city(t.origin)&&city(t.destination)&&railBlocked(t)).map(t=>[city(t.origin).name,city(t.destination).name].sort().join(' ↔ ')))];
 if(blocked.length)messages.push('Patikslintinas transportas: '+blocked.join('; '));
 if([...routeFailures.values()].some(reason=>reason!=='Transport type needs confirmation'))messages.push('Kai kurių trasų nepavyko atkurti. Bandykite atnaujinti puslapį.');
 $('routingStatus').textContent=messages.join(' · ');
}
function loadBusRoute(t){const id=routeId(t);if(routePending.has(id)||routeFailures.has(id))return;const itinerary=roadItinerary(t),cacheKey='trips-road-v2|'+t.type+'|'+itinerary.names.join('|');try{const cached=JSON.parse(localStorage.getItem(cacheKey));if(roadRouteMatches(cached,t)&&cached.points?.length>2){window.ROUTES[id]=cached;return}}catch{}routePending.add(id);routeStatus();routeQueue=routeQueue.then(async()=>{try{const profile=t.type==='car'?'auto':'bus';const request={locations:itinerary.names.map(name=>{const c=city(name);return {lat:c.lat,lon:c.lon}}),costing:profile,costing_options:{[profile]:{shortest:true,disable_hierarchy_pruning:true,exclude_ferries:true}},units:'kilometers'};const response=await fetch('https://valhalla1.openstreetmap.de/route?json='+encodeURIComponent(JSON.stringify(request)),{signal:AbortSignal.timeout(60000)});if(!response.ok)throw Error('Routing unavailable');const data=await response.json();if(data.trip?.status!==0||data.trip.summary.has_ferry)throw Error('Road route unavailable');const points=data.trip.legs.flatMap((leg,i)=>{const p=decodeRouteShape(leg.shape);return i?p.slice(1):p});if(points.length<3)throw Error('Route geometry missing');const route={points,distanceKm:data.trip.summary.length,source:'Valhalla / OpenStreetMap',itinerary:itinerary.names};window.ROUTES[id]=route;try{localStorage.setItem(cacheKey,JSON.stringify(route))}catch{}}catch(error){routeFailures.set(id,error.message)}finally{routePending.delete(id);routeStatus();draw()}})}
function routePaths(items){
 const t=items[0];
 if(t.type==='flight'){
  const [a,b]=[city(t.origin),city(t.destination)].sort((a,b)=>a.name.localeCompare(b.name));
  return [curve(a,b,t.type)];
 }
 const unique=new Map(items.map(item=>[routeId(item),item]));
 const paths=[],railPaths=new Set();
 for(const [id,item] of unique){
  if(['bus','car'].includes(item.type)&&!roadRouteMatches(window.ROUTES[id],item)){delete window.ROUTES[id];loadBusRoute(item);}
  if(item.type==='train'&&railBlocked(item)){routeFailures.set(id,'Transport type needs confirmation');routeStatus();continue}
  if(item.type==='train'&&!railRouteMatches(window.ROUTES[id],item)){
   delete window.ROUTES[id];loadRailRoute(item);
  }
  const route=window.ROUTES[id];
  if(route){
   if(item.type!=='train'||!railPaths.has(route.pathId)){
    paths.push(route.points);
    if(item.type==='train')railPaths.add(route.pathId);
   }
  }else if(item.type==='ferry'){
   routeFailures.set(id,'Ferry path missing');routeStatus();
  }
 }
 return paths;
}
function routeDescription(type){if(type==='bus'||type==='car')return 'Trumpiausias maršrutas kelių tinklu. Trasa atkurta pagal žemėlapio duomenis, ne pagal kelionės GPS įrašą.';if(type==='train')return 'Trasa eina egzistuojančiais geležinkelio bėgiais. Nurodyti tarpiniai miestai ir persėdimai išsaugoti; kitais atvejais trasa atkurta pagal geležinkelių tinklą.';if(type==='ferry')return 'Žemėlapyje pažymėta jūrinė trasa tarp uostų. Konkretaus reiso GPS takas neišsaugotas.';return ''}
