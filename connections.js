// Physical places are separate from logical cities, so airport routing never moves a city's center.
for(const place of [...JOURNEY_CONTEXT.locations,...AIRPORT_TRANSFERS.locations]){
 CITIES[place.name.toLowerCase()]={...place};
 const parent=CITIES[place.parent.toLowerCase()];
 const logical=CITY_PHOTO_NAMES[place.parent]||place.parent;
 CITY_PHOTO_NAMES[place.name]=logical;
 countryForPlace[place.name]=place.country||countryForPlace[parent?.name||place.parent];
}
function contextTripKey(t){return [t.type,t.date,photoCityName(t.origin),photoCityName(t.destination)].join('|')}
function flightEndpoint(t,side){
 const from=city(t.origin).name,to=city(t.destination).name,name=side==='origin'?from:to;
 const specific=JOURNEY_CONTEXT.flightRules.find(r=>r.date===t.date&&r.origin===from&&r.destination===to);
 if(specific?.[side+'Location'])return specific[side+'Location'];
 const start=t.date.length===4?t.date+'-01-01':t.date.length===7?t.date+'-01':t.date;
 const end=t.date.length===4?t.date+'-12-31':t.date.length===7?t.date+'-'+String(new Date(Date.UTC(Number(t.date.slice(0,4)),Number(t.date.slice(5,7)),0)).getUTCDate()).padStart(2,'0'):t.date;
 const dated=JOURNEY_CONTEXT.datedAirports.find(r=>r.city===name&&start>=r.since&&(!r.until||end<=r.until));
 return dated?.location||JOURNEY_CONTEXT.airportDefaults[name]||name;
}
function mappedJourney(t){if(t.type!=='flight')return t;const notes=JOURNEY_CONTEXT.legs.filter(leg=>leg.draw===false&&leg.date===t.date&&leg.anchor&&leg.anchor.type===t.type&&leg.anchor.origin===city(t.origin).name&&leg.anchor.destination===city(t.destination).name).map(leg=>leg.locationNote);return {...t,origin:flightEndpoint(t,'origin'),destination:flightEndpoint(t,'destination'),sourceOrigin:t.origin,sourceDestination:t.destination,connectionNotes:notes}}
function connectionJourneys(source=trips){
 const result=[];
 for(const leg of JOURNEY_CONTEXT.legs){
  if(!source.some(t=>t.date===leg.date&&(!leg.anchor||(t.type===leg.anchor.type&&city(t.origin).name===leg.anchor.origin&&city(t.destination).name===leg.anchor.destination))))continue;
  result.push({...leg,datePrecision:leg.date.length===10?'day':leg.date.length===7?'month':'year',connection:true,connectionId:'fixed|'+[leg.date,leg.type,leg.origin,leg.destination].join('|')});
 }
 for(const base of JOURNEY_CONTEXT.bases){
  for(const t of source){
   if(!t.date.startsWith(base.year))continue;
   const from=city(t.origin).name,to=city(t.destination).name;
   const chain=(reverse)=>{
    const nodes=reverse?[base.gateway,base.via,base.base]:[base.base,base.via,base.gateway];
    const types=reverse?[base.gatewayType,base.baseType]:[base.baseType,base.gatewayType];
    nodes.slice(0,-1).forEach((n,i)=>result.push({origin:n,destination:nodes[i+1],type:types[i],mode:types[i]===base.baseType?base.baseMode:undefined,date:t.date,datePrecision:t.datePrecision,connection:true,connectionId:'base|'+contextTripKey(t)+'|'+(reverse?'return':'out')+'|'+i,relatedJourney:from+' → '+to}));
   };
   if(from===base.gateway)chain(false);
   if(to===base.gateway)chain(true);
  }
 }
 return [...result,...defaultAirportJourneys(source,result)];
}
function defaultAirportJourneys(source,explicit){
 const result=[];
 for(const t of source){
  if(t.type!=='flight')continue;
  for(const side of ['origin','destination']){
   const airport=flightEndpoint(t,side),logical=photoCityName(t[side]);
   if(city(airport)?.kind!=='airport')continue;
   if(explicit.some(r=>r.date===t.date&&(side==='origin'?r.destination===airport:r.origin===airport)))continue;
   const rule=AIRPORT_TRANSFERS.rules.find(r=>r.airport===airport);
   const surface=source.find(r=>r.type!=='flight'&&r.date===t.date&&(side==='origin'?city(r.destination)?.name===airport:city(r.origin)?.name===airport));
   if(surface&&!(surface.type==='train'&&rule?.accessSteps))continue;
   const local=source.filter(r=>r.date===t.date&&[r.origin,r.destination].some(n=>photoCityName(n)===logical));
   if(t.date.length===10&&local.every(r=>r.type==='flight')&&local.some(r=>photoCityName(r.origin)===logical)&&local.some(r=>photoCityName(r.destination)===logical)){
    const endpoints=new Set(local.flatMap(r=>['origin','destination'].filter(s=>photoCityName(r[s])===logical).map(s=>flightEndpoint(r,s))));
    if(endpoints.size===1)continue;
   }
   if(!rule)continue;
   const start=t.date.length===4?t.date+'-01-01':t.date.length===7?t.date+'-01':t.date;
   let steps=(rule.since&&start<rule.since?rule.beforeSteps:rule.steps)||rule.steps;
   if(surface&&rule.accessSteps)steps=rule.accessSteps;
   steps=side==='origin'?[...steps].reverse().map(r=>({...r,origin:r.destination,destination:r.origin})):steps;
   steps.forEach((step,i)=>result.push({...step,date:t.date,datePrecision:t.datePrecision,connection:true,inferred:true,excludeFromAudit:true,source:rule.source,connectionId:'default-airport|'+contextTripKey(t)+'|'+side+'|'+i,relatedJourney:photoCityName(t.origin)+' → '+photoCityName(t.destination),locationNote:'Jungtis pridėta pagal jūsų taisyklę: oro uostas ↔ pagrindinė miesto stotis; traukinys / metro, kur yra jungtis, kitur autobusas. Tai bendroji prielaida, o ne atskirai patvirtintas šios kelionės pervežimas.'}));
  }
 }
 return result;
}
function mapJourneys(){const types=[...$('types').querySelectorAll('input:checked')].map(e=>e.value);return [...visible().map(mappedJourney),...connectionJourneys().filter(t=>t.draw!==false&&types.includes(t.type)&&(!$('year').value||t.date.startsWith($('year').value)))]}
function visitJourneys(){return [...trips,...connectionJourneys().filter(t=>!t.inferred)]}
function unresolvedAirports(){
 return trips.filter(t=>t.type==='flight'&&(!$('year').value||t.date.startsWith($('year').value))).flatMap(t=>['origin','destination'].filter(side=>city(flightEndpoint(t,side)).kind!=='airport').map(side=>({date:t.date,city:city(t[side]).name,route:photoCityName(t.origin)+' → '+photoCityName(t.destination)}))).filter((t,i,all)=>all.findIndex(x=>x.date===t.date&&x.city===t.city)===i);
}
function unresolvedTransfers(){
 const result=[],connections=connectionJourneys();
 for(const t of trips){
  if(t.type!=='flight'||($('year').value&&!t.date.startsWith($('year').value)))continue;
  for(const side of ['origin','destination']){
   const airport=flightEndpoint(t,side),location=city(airport),logical=photoCityName(t[side]);
   if(location.kind!=='airport'||countryOf(t[side])==='Lithuania')continue;
   const local=trips.filter(r=>r.date===t.date&&[r.origin,r.destination].some(n=>photoCityName(n)===logical));
   const incoming=local.some(r=>photoCityName(r.destination)===logical),outgoing=local.some(r=>photoCityName(r.origin)===logical);
   if(incoming&&outgoing&&local.every(r=>r.type==='flight')){const endpoints=new Set(local.flatMap(r=>['origin','destination'].filter(s=>photoCityName(r[s])===logical).map(s=>flightEndpoint(r,s))));if(endpoints.size===1)continue;}
   if(trips.some(r=>r.type!=='flight'&&r.date===t.date&&(side==='origin'?city(r.destination)?.name===airport:city(r.origin)?.name===airport)))continue;
   if(connections.some(r=>r.date===t.date&&(side==='origin'?r.destination===airport:r.origin===airport)))continue;
   const id=side+'|'+airport+'|'+t.date;if(result.some(r=>r.id===id))continue;
   result.push({id,date:t.date,airport,city:logical,side});
  }
 }
 return result;
}
function connectionAudit(){
 const airports=unresolvedAirports(),transfers=unresolvedTransfers(),localStops=connectionJourneys().filter(t=>t.locationNote&&!t.excludeFromAudit&&(!$('year').value||t.date.startsWith($('year').value)));
 $('connectionAuditSummary').textContent='Oro uostai ir jungtys: nepatikslinti oro uostai – '+airports.length+' · trūkstamos jungtys – '+transfers.length+' · vietų tikslumo pastabos – '+localStops.length;
 $('connectionAuditBody').innerHTML='<p>Oro uostų jungtys papildytos pagal jūsų taisyklę: į pagrindinę stotį ir iš jos atgal, traukiniu arba metro, o kur tokios jungties nėra — autobusu. Ankstesni konkretūs patikslinimai turi pirmenybę. Bendrąja taisykle pridėtos jungtys pažymėtos linijų aprašymuose; vien tik persėdimams tame pačiame oro uoste kelionė į miestą nepridedama. Pastabos dėl vietų tikslumo nereiškia trūkstamos jungties.</p>'+airports.map(t=>`<div class="trip"><strong>${esc(t.date)} · ${esc(t.city)}</strong><span>${esc(t.route)} · oro uostas nepatikslintas</span></div>`).join('')+localStops.map(t=>`<div class="trip"><strong>${esc(t.date)} · ${esc(t.origin)} → ${esc(t.destination)}</strong><span>${esc(t.locationNote)}</span></div>`).join('')+'<h3>Patikslintini pervežimai</h3>'+transfers.map(t=>`<div class="trip"><strong>${esc(t.date)} · ${esc(t.airport)}</strong><span>${t.side==='destination'?'Iš oro uosto į tolimesnę kelionės vietą':'Iš viešnagės vietos į oro uostą'} · transportas ir tarpinės stotelės nepatikslinti</span></div>`).join('');
}

function contextStatistics(rows,year){
 for(const t of connectionJourneys()){
  if(t.inferred||(year&&!t.date.startsWith(year)))continue;
  for(const name of [t.origin,t.destination]){
   if(city(name).kind==='airport')continue;
   const logical=photoCityName(name),r=rows.find(r=>r.country===countryOf(name));if(!r)continue;
   if(!r.cities.includes(logical))r.cities.push(logical);
   r.cities.sort();r.transit=r.transit.filter(n=>n!==logical);
  }
 }
 return rows;
}
