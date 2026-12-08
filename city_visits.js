// Visit IDs use the arrival record, never the position of a row in the spreadsheet.
function cityVisitFingerprint(t){return [t.date,t.type,photoCityName(t.origin)+'>'+photoCityName(t.destination)].join('|')+(t.connectionId?'|'+t.connectionId:'')}
function cityVisits(source,name,year=''){
 const canonical=photoCityName(name),home=countryOf(canonical)==='Lithuania',belongs=n=>photoCityName(n)===canonical;
 const arrivals=source.filter(t=>belongs(t.destination)&&!belongs(t.origin)).sort((a,b)=>a.date.localeCompare(b.date)||cityVisitFingerprint(a).localeCompare(cityVisitFingerprint(b)));
 const departures=source.filter(t=>belongs(t.origin)&&!belongs(t.destination)).sort((a,b)=>a.date.localeCompare(b.date)||cityVisitFingerprint(a).localeCompare(cityVisitFingerprint(b)));
 const used=new Set(),duplicates=new Map(),visits=[];
 const transit=date=>exactDay(date)!==null&&source.filter(t=>t.date===date&&(belongs(t.origin)||belongs(t.destination))).every(t=>t.type==='flight')&&arrivals.some(t=>t.date===date)&&departures.some(t=>t.date===date);
 arrivals.forEach((arrival,index)=>{
  const fingerprint=canonical+'|'+cityVisitFingerprint(arrival),number=(duplicates.get(fingerprint)||0)+1;duplicates.set(fingerprint,number);
  const id=fingerprint+(number>1?'|duplicate-'+number:'');
  const next=arrivals[index+1];let departure=null;
  if(exactDay(arrival.date)!==null){
   departure=departures.find(t=>!used.has(t)&&exactDay(t.date)!==null&&t.date>=arrival.date&&(!next||next.date.length!==10||t.date<=next.date));
   if(departure&&source.some(t=>exactDay(t.date)!==null&&t.date>arrival.date&&t.date<departure.date&&!belongs(t.origin)&&!belongs(t.destination)))departure=null;
  }else{
   // Pair a partial date only when that period contains one arrival and one departure.
   const incoming=arrivals.filter(t=>t.date===arrival.date),outgoing=departures.filter(t=>t.date===arrival.date);
   if(incoming.length===1&&outgoing.length===1&&!used.has(outgoing[0]))departure=outgoing[0];
  }
  if(departure)used.add(departure);
  const correction=(window.STAY_CORRECTIONS||[]).find(c=>c.city===canonical&&c.arrival===arrival.date);
  const days=correction?.days||(departure&&exactDay(arrival.date)!==null&&exactDay(departure.date)!==null?exactDay(departure.date)-exactDay(arrival.date)+1:null);
  visits.push({id,city:canonical,arrival,departure,records:[arrival,...(departure?[departure]:[])],transit:transit(arrival.date),days,period:correction?.period||null,partial:arrival.date.length!==10||!departure||departure.date.length!==10});
 });
 // Keep an initial stay visible when the list begins with a departure from this city.
 const initial=departures.filter(t=>!used.has(t)&&(!arrivals.length||t.date<arrivals[0].date));
 if(initial.length){const departure=initial[0];visits.push({id:canonical+'|departure|'+cityVisitFingerprint(departure),city:canonical,arrival:null,departure,records:[departure],transit:false,days:null,period:null,partial:true})}
 return visits.map(v=>home?{...v,home:true,days:null,partial:false,transit:false}:v).filter(v=>!year||v.arrival?.date.startsWith(year)||v.departure?.date.startsWith(year)||(!v.home&&v.arrival?.date.length===10&&v.departure?.date.length===10&&v.arrival.date<=year+'-12-31'&&v.departure.date>=year+'-01-01')).sort((a,b)=>(b.arrival?.date||b.departure.date).localeCompare(a.arrival?.date||a.departure.date)||a.id.localeCompare(b.id));
}
function cityVisitLabel(v){
 if(v.home)return (v.arrival?v.arrival.date+' · Grįžimas iš '+photoCityName(v.arrival.origin):v.departure.date+' · Išvykimas į '+photoCityName(v.departure.destination));
 const first=v.arrival?.date,last=v.departure?.date;
 const period=v.period||(first?(first===last?first:first+(last?' → '+last:' · išvykimas nežinomas')):'Atvykimas nežinomas → '+last);
 return period+' · '+(v.transit?'persėdimas':v.days?v.days+' d.':'apsilankymas')+(v.arrival?' · iš '+photoCityName(v.arrival.origin):'');
}
