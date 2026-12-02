// Pure calculations: no browser state or transport-filter dependencies.
const countryForPlace=Object.fromEntries(Object.entries(COUNTRY_PLACES).flatMap(([country,names])=>names.map(name=>[name,country])));
function photoCityName(name){const c=CITIES[name.trim().toLowerCase()];return c ? (CITY_PHOTO_NAMES[c.name]||c.name) : name}
function countryOf(name){return countryForPlace[CITIES[name.trim().toLowerCase()]?.name]||'Unknown country'}
function exactDay(date){return /^\d{4}-\d{2}-\d{2}$/.test(date)?Date.parse(date+'T00:00:00Z')/86400000:null}
function travelStatistics(source,year=''){
 const events=new Map(), rows=new Map();
 const row=country=>{if(!rows.has(country))rows.set(country,{country,visits:0,days:0,unknown:0,cities:new Set(),transit:new Set(),stays:[]});return rows.get(country)};
 const add=(name,t,direction)=>{const n=photoCityName(name);if(!events.has(n))events.set(n,[]);events.get(n).push({date:t.date,type:t.type,direction,country:countryOf(name)});};
 source.forEach(t=>{add(t.origin,t,'out');add(t.destination,t,'in')});
 const isTransit=(name,date)=>{if(exactDay(date)===null)return false;const same=(events.get(photoCityName(name))||[]).filter(e=>e.date===date);return same.some(e=>e.direction==='in'&&e.type==='flight')&&same.some(e=>e.direction==='out'&&e.type==='flight')&&same.every(e=>e.type==='flight')};
 events.forEach((list,name)=>list.filter(e=>!year||e.date.startsWith(year)).forEach(e=>{const r=row(e.country);(isTransit(name,e.date)?r.transit:r.cities).add(name)}));
 const countryTransit=(country,date)=>exactDay(date)!==null&&[...events.entries()].filter(([name,list])=>list.some(e=>e.country===country&&e.date===date)).every(([name])=>isTransit(name,date));
 // Country-border events are evaluated across the complete source before year filtering.
 const stayGroups=(window.STAY_GROUPS||[]).filter(g=>source.some(t=>t.date===g.arrival&&countryOf(t.origin)!==g.country&&countryOf(t.destination)===g.country&&photoCityName(t.destination)===g.city)&&source.some(t=>t.date===g.departure&&countryOf(t.origin)===g.country&&countryOf(t.destination)!==g.country));
 const borders=new Map();
 source.forEach((t,index)=>{const a=countryOf(t.origin),b=countryOf(t.destination);if(a===b)return;for(const [country,direction,name] of [[a,'out',t.origin],[b,'in',t.destination]]){if(!borders.has(country))borders.set(country,[]);borders.get(country).push({date:t.date,direction,name,origin:t.origin,index,transit:countryTransit(country,t.date)})}});
 borders.forEach((list,country)=>{
  const ins=list.filter(e=>e.direction==='in').sort((a,b)=>a.date.localeCompare(b.date)||a.index-b.index),outs=list.filter(e=>e.direction==='out').sort((a,b)=>a.date.localeCompare(b.date)||a.index-b.index),used=new Set();
  ins.forEach((entry,i)=>{
   if(entry.transit)return;
   const start=exactDay(entry.date),next=ins[i+1];
   const parent=stayGroups.find(g=>g.country===country&&g.arrival===entry.date&&g.city===photoCityName(entry.name));
   const covered=stayGroups.find(g=>g.country===country&&g.excursions.some(e=>e.date===entry.date&&e.city===photoCityName(entry.origin)));
   // Partial dates cannot establish a precise arrival/departure ordering.
   const candidates=outs.filter(e=>!used.has(e)&&(e.date>=entry.date||entry.date.startsWith(e.date))&&(!next||e.date<=next.date||e.date.startsWith(next.date)));
   const first=candidates[0];
   // An imprecise earlier departure must not be skipped in favour of a later exact one.
   let exit=start===null||!first||exactDay(first.date)===null?null:first;
   // A journey entirely elsewhere proves a missing border record; do not bridge that gap.
   if(exit&&source.some(t=>exactDay(t.date)!==null&&t.date>entry.date&&t.date<exit.date&&countryOf(t.origin)!==country&&countryOf(t.destination)!==country))exit=null;
   if(parent)exit=outs.find(e=>e.date===parent.departure);
   if(exit)used.add(exit);
   const end=exit?exactDay(exit.date):null;
   if(year&&!(entry.date.startsWith(year)||(end!==null&&start<=Date.parse(year+'-12-31T00:00:00Z')/86400000&&end>=Date.parse(year+'-01-01T00:00:00Z')/86400000)))return;
   const r=row(country);r.visits++;
   // A confirmed same-day outing includes departure and return to the base country.
   // Its return creates a visit, but no extra calendar days beyond the parent interval.
   if(covered){r.stays.push({arrival:entry.date,departure:null,coveredByParent:true,parentArrival:covered.arrival,parentDeparture:covered.departure});return}
   const correction=(window.STAY_CORRECTIONS||[]).find(c=>c.country===country&&c.arrival===entry.date&&c.city===photoCityName(entry.name));
   if(correction&&(start===null||end===null)){r.days+=correction.days;r.stays.push({arrival:entry.date,departure:null,confirmedDays:correction.days,period:correction.period});return}
   if(start===null||end===null){r.unknown++;r.stays.push({arrival:entry.date,departure:null});return}
   const low=year?Math.max(start,Date.parse(year+'-01-01T00:00:00Z')/86400000):start,high=year?Math.min(end,Date.parse(year+'-12-31T00:00:00Z')/86400000):end;
   r.stays.push({arrival:entry.date,departure:exit.date,start:low,end:high});
  });
 });
 rows.forEach(r=>{
  // Union of calendar days prevents double counting a date on repeated border crossings.
  const intervals=r.stays.filter(s=>s.start!==undefined).sort((a,b)=>a.start-b.start);let low=null,high=null;
  intervals.forEach(s=>{if(low===null){low=s.start;high=s.end}else if(s.start<=high+1)high=Math.max(high,s.end);else{r.days+=high-low+1;low=s.start;high=s.end}});if(low!==null)r.days+=high-low+1;
  // A country with only origin/domestic records has evidence of presence, but no counted arrival.
  r.unbounded=r.cities.size>0&&r.visits===0;
  r.cities=[...r.cities].sort();r.transit=[...r.transit].filter(n=>!r.cities.includes(n)).sort();
 });
 return [...rows.values()].filter(r=>r.country!=='Lithuania'&&(r.cities.length||r.transit.length||r.visits)).sort((a,b)=>b.visits-a.visits||a.country.localeCompare(b.country));
}
