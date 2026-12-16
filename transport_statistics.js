// Explicit model assumptions, editable in the page; these are not historical timetables.
const TRANSPORT_TIME_DEFAULTS={flight:800,train:75,bus:60,ferry:30,car:70,flightExtraMinutes:20};
const transportDistanceCache=new WeakMap();
function geodesicKm(a,b){
 const rad=Math.PI/180,dlat=(b[0]-a[0])*rad,dlon=(b[1]-a[1])*rad;
 const h=Math.sin(dlat/2)**2+Math.cos(a[0]*rad)*Math.cos(b[0]*rad)*Math.sin(dlon/2)**2;
 return 6371.0088*2*Math.atan2(Math.sqrt(Math.min(1,h)),Math.sqrt(Math.max(0,1-h)));
}
function transportDistance(t){
 if(t.type==='flight'){
  const a=city(t.origin),b=city(t.destination);if(!a||!b)return null;
  return geodesicKm([a.lat,a.lon],[b.lat,b.lon]);
 }
 const route=window.ROUTES[routeId(t)];
 if(!route||!route.points?.length||(t.type==='train'&&!railRouteMatches(route,t))||(['bus','car'].includes(t.type)&&!roadRouteMatches(route,t)))return null;
 if(Number.isFinite(route.distanceKm)&&route.distanceKm>=0)return route.distanceKm;
 if(!transportDistanceCache.has(route))transportDistanceCache.set(route,route.points.slice(1).reduce((sum,p,i)=>sum+geodesicKm(route.points[i],p),0));
 return transportDistanceCache.get(route);
}
function transportStatistics(journeys,settings=TRANSPORT_TIME_DEFAULTS){
 const rows=new Map();
 for(const t of journeys){
  if(!['flight','train','bus','ferry','car'].includes(t.type))continue;
  if(!rows.has(t.type))rows.set(t.type,{type:t.type,count:0,inferred:0,distanceKm:0,hours:0,missing:0});
  const r=rows.get(t.type);r.count++;if(t.inferred)r.inferred++;
  const distance=transportDistance(t);if(distance===null){r.missing++;continue;}
  r.distanceKm+=distance;r.hours+=distance/settings[t.type]+(t.type==='flight'?settings.flightExtraMinutes/60:0);
 }
 return ['flight','train','bus','ferry','car'].filter(k=>rows.has(k)).map(k=>rows.get(k));
}
function transportSettings(){
 const settings={...TRANSPORT_TIME_DEFAULTS};
 document.querySelectorAll('[data-transport-speed]').forEach(input=>{const value=Number(input.value);if(Number.isFinite(value)&&value>=1&&value<=1500)settings[input.dataset.transportSpeed]=value;});
 const extra=Number(document.getElementById('flightExtraMinutes').value);if(Number.isFinite(extra)&&extra>=0&&extra<=180)settings.flightExtraMinutes=extra;
 return settings;
}
function transportHours(hours){
 const fmt=new Intl.NumberFormat('lt-LT',{maximumFractionDigits:0});
 if(hours>=10)return '~ '+fmt.format(hours)+' val.';
 const minutes=Math.round(hours*60/5)*5;return '~ '+Math.floor(minutes/60)+' val. '+(minutes%60)+' min.';
}
function renderTransportStatistics(){
 const include=document.getElementById('includeInferredTransfers').checked;
 const rows=transportStatistics(mapJourneys().filter(t=>include||!t.inferred),transportSettings());
 const fmt=new Intl.NumberFormat('lt-LT',{maximumFractionDigits:0});
 document.getElementById('transportPeriod').textContent=document.getElementById('year').value||'Visi metai';
 document.getElementById('transportBody').innerHTML=rows.map(r=>`<tr><th scope="row"><i class="swatch" style="background:${kinds[r.type][1]}"></i> ${esc(kinds[r.type][0])}</th><td>${fmt.format(r.count)}${r.inferred?`<small>${fmt.format(r.inferred)} pagal bendrą taisyklę</small>`:''}</td><td>~ ${fmt.format(r.distanceKm)} km${r.missing?`<small>${r.missing} atkarpų atstumas dar nežinomas</small>`:''}</td><td>${transportHours(r.hours)}${r.missing?'<small>Tik žinomo atstumo atkarpos</small>':''}</td></tr>`).join('')||'<tr><td colspan="4">Pagal pasirinktus filtrus kelionių nėra.</td></tr>';
 const count=rows.reduce((n,r)=>n+r.count,0),missing=rows.reduce((n,r)=>n+r.missing,0);
 document.getElementById('transportSummary').textContent=fmt.format(count)+' atkarpos · ~ '+fmt.format(rows.reduce((n,r)=>n+r.distanceKm,0))+' km · '+transportHours(rows.reduce((n,r)=>n+r.hours,0))+(missing?' · dalies atkarpų duomenų trūksta':'');
}
document.getElementById('includeInferredTransfers').addEventListener('change',renderTransportStatistics);
document.getElementById('transportModel').addEventListener('input',renderTransportStatistics);
