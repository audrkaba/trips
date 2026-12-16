import functools, http.server, threading, json
from pathlib import Path
from playwright.sync_api import sync_playwright
root=Path(__file__).resolve().parent
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(http.server.SimpleHTTPRequestHandler,directory=str(root)))
threading.Thread(target=server.serve_forever,daemon=True).start()
try:
 with sync_playwright() as p:
  browser=p.chromium.launch(headless=True, channel="msedge")
  page=browser.new_page(viewport={'width':1440,'height':1000})
  errors=[]
  page.on('pageerror',lambda e: errors.append(str(e)))
  page.goto(f'http://127.0.0.1:{server.server_port}',wait_until='networkidle')
  page.wait_for_function('typeof map !== "undefined" && markers.getLayers().length > 0')
  page.wait_for_function("document.querySelectorAll('img.leaflet-tile-loaded').length > 0")
  assert page.evaluate("[...document.querySelectorAll('img.leaflet-tile')].every(i => i.src.startsWith('https://tile.openstreetmap.org/'))")
  page.screenshot(path=str(root.parent/'temp'/'trips-map-qa.png'))
  result=page.evaluate('''() => ({trips:trips.length, unknown:trips.filter(t=>!city(t.origin)||!city(t.destination)), cities:markers.getLayers().length})''')
  assert not result['unknown'],result
  page.evaluate("() => {lines.getLayers()[1].fire('click')}")
  assert page.locator('#details .trip').count()>0
  assert page.locator('#galleryControls').is_hidden()
  assert len(page.evaluate('TRIPS'))==356
  assert page.evaluate("TRIPS.filter(t=>t.date==='2005-05-10'&&city(t.origin).name==='Orte'&&city(t.destination).name==='Rome'&&t.type==='train').length===1"),'Existing May 10 train must not be duplicated'
  assert page.evaluate("['Sirmione','Vasanello','Vignanello','Viterbo'].every(n=>countryOf(n)==='Italy')")
  assert page.evaluate("TRIPS.filter(t=>t.date==='2005-05-08').filter(t=>t.type==='train').length===2&&TRIPS.filter(t=>t.date==='2005-05-08').filter(t=>t.type==='bus').length===2")
  assert page.evaluate("cityVisits(visitJourneys(),'Sirmione').some(v=>v.arrival.date==='2005-05-06'&&v.departure.date==='2005-05-06'&&v.days===1)")
  print('Checking transport distance and time totals',flush=True)
  assert page.locator('#transportBody tr').count()==5
  totals=page.evaluate("transportStatistics(mapJourneys(),transportSettings())")
  assert all(r['missing']==0 and r['distanceKm']>0 and r['hours']>0 for r in totals),totals
  assert next(r for r in totals if r['type']=='flight')['count']==161
  assert page.evaluate("Math.abs(geodesicKm([0,0],[0,90])-10007.557)<0.01")
  assert page.evaluate("(()=>{const t=mapJourneys().find(t=>t.type==='bus'),one=transportStatistics([t])[0],two=transportStatistics([t,t])[0];return two.count===2&&Math.abs(two.distanceKm-2*one.distanceKm)<1e-8})()"),'Repeated journeys must be counted individually'
  assert page.evaluate("transportStatistics([{type:'bus',origin:'Vilnius',destination:'Baku'}])[0].missing===1"),'Missing surface geometry must not be estimated by a straight line'
  page.locator('#includeInferredTransfers').uncheck()
  without=page.evaluate("transportStatistics(mapJourneys().filter(t=>!t.inferred),transportSettings())")
  assert next(r for r in without if r['type']=='bus')['distanceKm']<next(r for r in totals if r['type']=='bus')['distanceKm']
  assert next(r for r in without if r['type']=='flight')['distanceKm']==next(r for r in totals if r['type']=='flight')['distanceKm']
  page.locator('#includeInferredTransfers').check()
  page.locator('#transportModel summary').click()
  page.locator('[data-transport-speed=bus]').fill('120')
  faster=page.evaluate("transportStatistics(mapJourneys(),transportSettings()).find(r=>r.type==='bus')")
  before=next(r for r in totals if r['type']=='bus')
  assert abs(faster['hours']*2-before['hours'])<1e-7 and faster['distanceKm']==before['distanceKm']
  page.locator('[data-transport-speed=bus]').fill('60')
  page.locator('#transportModel summary').click()
  page.locator('#transportStatistics').screenshot(path=str(root.parent/'temp'/'trips-transport-statistics-qa.png'))
  print('Checking country statistics and city galleries',flush=True)
  assert page.locator('#statisticsBody tr').count()>20
  assert page.evaluate("!travelStatistics(TRIPS).some(r=>r.country==='Lithuania')")
  assert page.evaluate("travelStatistics(TRIPS).every(r=>r.unknown===0)")
  assert page.evaluate("travelStatistics(TRIPS,'2023').find(r=>r.country==='Poland').days===7 && travelStatistics(TRIPS,'2023').find(r=>r.country==='Poland').cities.join('|')==='Wroclaw'")
  assert page.evaluate("TRIPS.some(t=>t.origin==='Warsaw'&&t.destination==='Vilnius'&&t.date==='2023-07-01') && !TRIPS.some(t=>t.origin==='Warsaw'&&t.destination==='Vilnius'&&t.date==='2023-06-01')")

  assert page.evaluate("travelStatistics(TRIPS,'2010').find(r=>r.country==='Germany').days===32 && travelStatistics(TRIPS,'2010').find(r=>r.country==='Germany').unknown===0")
  assert page.evaluate("travelStatistics(TRIPS,'2010').find(r=>r.country==='Italy').days===29 && travelStatistics(TRIPS,'2010').find(r=>r.country==='Italy').unknown===0")
  assert page.evaluate("travelStatistics(TRIPS,'2010').find(r=>r.country==='Germany').visits===3 && travelStatistics(TRIPS,'2010').find(r=>r.country==='Italy').visits===2")
  assert page.evaluate("TRIPS.filter(t=>t.date==='2010'&&['San Marino','Strasbourg','Basel'].includes(photoCityName(t.origin))).length===3"),'Unknown excursion dates must remain unchanged'

  assert page.evaluate("Object.values(CITIES).every(c=>countryForPlace[c.name])"),'Every mapped place needs a country'
  page.evaluate("() => {markers.getLayers().find(l=>l.getTooltip()?.getContent()==='Rome').fire('click')}")
  assert page.locator('#galleryControls').is_visible()
  assert page.locator('#routeTitle').inner_text()=='Rome'
  assert page.evaluate("selectedCity==='Rome' && selected===null && photoCityName('Roma F')==='Rome'")
  page.evaluate("() => {window.VISIT_PHOTOS[selectedVisit]=[{src:'data:image/svg+xml,<svg xmlns=\"http://www.w3.org/2000/svg\"/>',caption:'Rome city photo'}];selectCity('Rome - Fiumicino')}")
  assert page.locator('#gallery figcaption').inner_text()=='Rome city photo'
  page.evaluate("() => {selectCity('Milan')}")
  assert page.locator('#gallery img').count()==0
  page.evaluate("() => {selectCity('Rome')}")
  assert page.locator('#gallery img').count()==1
  for home_city in ['Kaunas','Vilnius','Vilnius Airport (VNO)','Kaunas Airport (KUN)']:
   assert page.evaluate("name=>cityVisits(visitJourneys(),name).every(v=>v.home&&v.days===null&&!v.partial&&!/nežinomas|apsilankymas|[0-9]+ d\\./.test(cityVisitLabel(v)))",home_city),'Home cities must not have stay durations or unknown-departure warnings'
   page.evaluate("name=>{selectCity(name)}",home_city)
   assert 'neskaičiuojami' in page.locator('#hint').inner_text()
   assert 'išvykimas nežinomas' not in page.locator('#details').inner_text()
   assert 'Pasirinkite kelionės įrašą' in page.locator('#details').inner_text()
  page.evaluate("()=>{selectCity('Rome')}")
  print('Checking separate visit galleries',flush=True)
  assert page.locator('#visitSelect option').count()>1
  first_visit=page.evaluate('selectedVisit')
  second_visit=page.evaluate("cityVisits(trips,'Rome').find(v=>v.id!==selectedVisit).id")
  import base64
  pixel=base64.b64decode('iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+jRZkAAAAASUVORK5CYII=')
  page.locator('#photos').set_input_files({'name':'first-visit.png','mimeType':'image/png','buffer':pixel})
  assert page.locator('#gallery img').count()==2
  page.locator('#visitSelect').select_option(second_visit)
  assert page.locator('#gallery img').count()==0,'Another visit to the same city must have a separate gallery'
  page.locator('#photos').set_input_files({'name':'second-visit.png','mimeType':'image/png','buffer':pixel})
  assert page.locator('#gallery figcaption').inner_text()=='second-visit.png'
  page.locator('#visitSelect').select_option(first_visit)
  assert page.locator('#gallery img').count()==2
  assert 'second-visit.png' not in page.locator('#gallery').inner_text()
  page.evaluate("() => {selectCity('Rome - Fiumicino')}")
  assert page.evaluate('selectedVisit')==first_visit
  assert page.evaluate("""() => {
   const t=(origin,destination,date,type='flight')=>({origin,destination,date,type});
   const data=[t('Vilnius','Rome','2025-01-10'),t('Rome','Vilnius','2025-01-12'),t('Vilnius','Rome','2025-02-01'),t('Rome','Vilnius','2025-02-03')];
   const original=cityVisits(data,'Rome');
   const expanded=cityVisits([t('Vilnius','Rome','2000-01-01'),...data].reverse(),'Rome');
   return original.length===2&&original.every(v=>v.days===3&&expanded.some(x=>x.id===v.id))&&cityVisits(data,'Rome','2025').map(v=>v.id).join()===original.map(v=>v.id).join();
  }"""),'Visit IDs must survive new earlier trips, row reordering and year filtering'
  assert page.evaluate("cityVisits([{origin:'Vilnius',destination:'Warsaw',date:'2025-01-01',type:'flight'},{origin:'Warsaw',destination:'Rome',date:'2025-01-01',type:'flight'}],'Warsaw')[0].transit")
  assert page.evaluate("cityVisits([{origin:'Vilnius',destination:'Rome',date:'2012',type:'flight'},{origin:'Rome',destination:'Vilnius',date:'2012',type:'flight'}],'Rome')[0].days===null"),'Partial dates must not create fabricated days'
  assert page.evaluate("new Set(cityVisits(trips,'Rome').map(v=>v.id)).size===cityVisits(trips,'Rome').length")
  page.screenshot(path=str(root.parent/'temp'/'trips-visit-gallery-qa.png'))

  stats=page.evaluate("""() => {
   const t=(origin,destination,date,type='flight')=>({origin,destination,date,type});
   const source=[t('Vilnius','Rome','2025-01-10'),t('Rome','Bologna','2025-01-11','train'),t('Bologna','Vilnius','2025-01-12'),t('Vilnius','Rome','2025-02-01'),t('Rome','Vilnius','2025-02-01'),t('Vilnius','Warsaw','2025-03-01','bus'),t('Warsaw','Vilnius','2025-03-01','train'),t('Vilnius','Rome','2025-04','flight')];
   return travelStatistics(source);
  }""")
  italy=next(r for r in stats if r['country']=='Italy');poland=next(r for r in stats if r['country']=='Poland')
  assert italy['visits']==2 and italy['days']==3 and italy['unknown']==1,italy
  assert poland['visits']==1 and poland['days']==1,poland
  assert page.evaluate("travelStatistics([{origin:'Vilnius',destination:'Istanbul',date:'2025-03-01',type:'flight'},{origin:'Istanbul',destination:'Ankara',date:'2025-03-01',type:'flight'},{origin:'Ankara',destination:'Vilnius',date:'2025-03-05',type:'flight'}]).find(r=>r.country==='Turkey').days===5"),'Airport transfer within a visited country must preserve the country stay'
  assert page.evaluate("travelStatistics([{origin:'Vilnius',destination:'Rome',date:'2025-03-01',type:'flight'},{origin:'Rome',destination:'Vilnius',date:'2025-03',type:'flight'},{origin:'Rome',destination:'Vilnius',date:'2025-04-05',type:'flight'}]).find(r=>r.country==='Italy').unknown===1"),'A partial departure date must not be skipped'
  assert page.evaluate("travelStatistics([{origin:'Vilnius',destination:'Rome',date:'2025-01-01',type:'flight'},{origin:'Vilnius',destination:'Warsaw',date:'2025-01-02',type:'bus'},{origin:'Rome',destination:'Vilnius',date:'2025-04-05',type:'flight'}]).find(r=>r.country==='Italy').unknown===1"),'Missing departures cannot bridge evidence of being in another country'
  page.locator('#statistics').screenshot(path=str(root.parent/'temp'/'trips-statistics-qa.png'))
  assert page.evaluate("travelStatistics([{origin:'Vilnius',destination:'London H',date:'2025-03-01',type:'flight'},{origin:'London G',destination:'Rome',date:'2025-03-01',type:'flight'}]).find(r=>r.country==='United Kingdom').visits===0")
  assert page.evaluate("travelStatistics([{origin:'Vilnius',destination:'Rome',date:'2024-12-30',type:'flight'},{origin:'Rome',destination:'Vilnius',date:'2025-01-02',type:'flight'}],'2025').find(r=>r.country==='Italy').days===2")
  assert page.evaluate("travelStatistics([{origin:'Vilnius',destination:'Warsaw',date:'2025-03-01',type:'bus'},{origin:'Warsaw',destination:'Vilnius',date:'2025-03-01',type:'bus'},{origin:'Vilnius',destination:'Warsaw',date:'2025-03-01',type:'bus'},{origin:'Warsaw',destination:'Vilnius',date:'2025-03-01',type:'bus'}]).find(r=>r.country==='Poland').days===1")
  print('Checking airport locations and confirmed ground connections',flush=True)
  assert page.evaluate("city(flightEndpoint(TRIPS.find(t=>t.origin==='Kaunas'&&t.date==='2025-02-03'),'destination')).iata==='CRL'")
  assert page.evaluate("city(flightEndpoint(TRIPS.find(t=>t.origin==='Brussels'&&t.date==='2025-02-05'),'origin')).iata==='BRU'")
  assert page.evaluate("TRIPS.filter(t=>t.date==='2022-09-10'&&[t.origin,t.destination].includes('Brussels')).every(t=>city(flightEndpoint(t,t.origin==='Brussels'?'origin':'destination')).iata==='CRL')")
  assert page.evaluate("connectionJourneys().some(t=>t.origin==='London - Heathrow'&&t.destination==='London Victoria'&&t.mode==='Taksi'&&t.date==='2001-06-18')")
  assert page.evaluate("connectionJourneys().some(t=>t.origin==='London Victoria'&&t.destination==='West Malling'&&t.type==='train')")
  assert page.evaluate("connectionJourneys().some(t=>t.origin==='Hugh Lowe Farms'&&t.destination==='London - Heathrow'&&t.type==='car'&&t.date==='2001-10-20')")
  assert page.evaluate("!connectionJourneys().some(t=>t.date==='2001-10-20'&&t.destination==='London Victoria')")
  assert page.evaluate("connectionJourneys().filter(t=>t.origin==='Hugh Lowe Farms'&&t.destination==='Mereworth').length===TRIPS.filter(t=>t.date.startsWith('2001')&&city(t.origin).name==='Maidstone').length")
  assert page.evaluate("connectionJourneys().filter(t=>t.draw!==false).every(t=>window.ROUTES[routeId(t)] && routePaths([t])[0]===window.ROUTES[routeId(t)].points)")
  assert page.evaluate("mapJourneys().find(t=>t.type==='flight'&&t.date==='2001-06-18').origin==='Vilnius Airport (VNO)'")
  assert page.evaluate("photoCityName('Brussels - Charleroi (CRL)')==='Brussels' && photoCityName('London Victoria')==='London'")
  assert page.evaluate("cityVisits(visitJourneys(),'Hugh Lowe Farms').length>0")
  assert page.evaluate("!unresolvedAirports().some(t=>t.city==='Brussels')")
  assert page.evaluate("TRIPS.filter(t=>t.type==='flight'&&[t.origin,t.destination].includes('Warsaw')).every(t=>city(flightEndpoint(t,t.origin==='Warsaw'?'origin':'destination')).iata==='WAW')")
  assert page.evaluate("!unresolvedAirports().some(t=>t.city==='Warsaw')")
  assert page.evaluate("TRIPS.filter(t=>t.type==='flight'&&[t.origin,t.destination].some(n=>photoCityName(n)==='Istanbul')).every(t=>city(flightEndpoint(t,photoCityName(t.origin)==='Istanbul'?'origin':'destination')).icao===(t.date<'2019-04-06'?'LTBA':'LTFM'))")
  assert page.evaluate("!unresolvedAirports().some(t=>t.city==='Istanbul')")
  assert page.evaluate("photoCityName('Istanbul - Ataturk (former IST)')===photoCityName('Istanbul Airport (IST)')")
  assert page.evaluate("flightEndpoint({origin:'Vilnius',destination:'Stambulas',date:'2019',type:'flight'},'destination')==='Istanbul' && flightEndpoint({origin:'Vilnius',destination:'Stambulas',date:'2019-04-06',type:'flight'},'destination')==='Istanbul'"),'A period spanning the relocation cannot be assigned to an airport automatically'

  assert page.evaluate("connectionJourneys().some(t=>t.date==='2025-02-03'&&t.type==='bus'&&t.destination==='Brussels-Midi / Zuid')")
  assert page.evaluate("!mapJourneys().some(t=>t.date==='2025-02-05'&&t.type==='car'&&t.destination==='Brussels - Zaventem (BRU)')"),'The hotel taxi must not be drawn from an invented city point'
  assert page.evaluate("mappedJourney(TRIPS.find(t=>t.origin==='Brussels'&&t.date==='2025-02-05')).connectionNotes.some(n=>n.includes('Taksi'))")
  assert page.evaluate("!Object.values(CITIES).some(c=>c.kind==='hotel') && photoCityName('Brussels-Midi / Zuid')==='Brussels'")

  assert page.evaluate("contextStatistics(travelStatistics(TRIPS,'2001'),'2001').find(r=>r.country==='United Kingdom').cities.includes('Hugh Lowe Farms')")
  assert page.evaluate("contextStatistics(travelStatistics(TRIPS,'2001'),'2001').find(r=>r.country==='United Kingdom').days===travelStatistics(TRIPS,'2001').find(r=>r.country==='United Kingdom').days")
  page.locator('#year').select_option('2001')
  page.evaluate("() => {map.fitBounds(L.latLngBounds([[51.1,-.55],[51.6,.65]]));selectCity('Hugh Lowe Farms')}")
  page.screenshot(path=str(root.parent/'temp'/'trips-2001-airport-connections-qa.png'))
  assert page.locator('#galleryControls').is_visible()
  page.locator('#year').select_option('')

  assert page.evaluate("connectionJourneys([{origin:'Rome',destination:'Milan',date:'2001-06-18',type:'bus'}]).length===0"),'An unrelated same-date record must not create invented airport transfers'
  assert page.evaluate("connectionJourneys().filter(t=>t.date==='2007'&&!t.inferred).length===4")
  assert page.evaluate("mapJourneys().filter(t=>t.date==='2007'&&t.connection&&!t.inferred).every(t=>ROUTES[routeId(t)]?.points.length>2&&railRouteMatches(ROUTES[routeId(t)],t))"),'Paris RER and metro must have bundled track geometry'
  assert page.evaluate("connectionJourneys().filter(t=>t.date==='2007'&&t.mode==='Metro 11').every(t=>t.profile==='all_tracks'&&t.interchangeCertainty==='tentative'&&ROUTES[routeId(t)].distanceKm>1&&ROUTES[routeId(t)].distanceKm<4)")
  assert page.evaluate("connectionJourneys().filter(t=>t.origin==='Porto Airport (OPO)'&&t.destination==='Porto - Campanha').map(t=>t.date).sort().join() === '2020-02-14,2025-05-12'"),'Both confirmed Porto arrivals must render their metro connection'
  assert page.evaluate("mapJourneys().filter(t=>t.origin==='Porto Airport (OPO)'&&t.type==='train').every(t=>railRouteMatches(ROUTES[routeId(t)],t)&&ROUTES[routeId(t)].distanceKm>12&&ROUTES[routeId(t)].distanceKm<19)")
  assert page.evaluate("unresolvedAirports().length===0&&unresolvedTransfers().length===0"),'All listed airports and required foreign transfers must be resolved'
  assert page.evaluate("connectionJourneys().filter(t=>t.inferred).length>200&&visitJourneys().every(t=>!t.inferred)"),'Rule-based transfers must not create artificial visits or photo IDs'
  assert page.evaluate("TRIPS.filter(t=>t.type==='flight'&&[t.origin,t.destination].includes('Barcelona')).every(t=>city(flightEndpoint(t,t.origin==='Barcelona'?'origin':'destination')).iata==='BCN')")
  assert page.evaluate("connectionJourneys().some(t=>t.inferred&&t.origin==='London - Luton'&&t.destination==='Luton Airport Parkway'&&t.type==='bus')"),'Luton terminal access must be joined to the original airport-to-airport train'
  assert page.evaluate("connectionJourneys().filter(t=>t.inferred&&t.date.startsWith('2010')&&[t.origin,t.destination].includes('Bologna Airport (BLQ)')).every(t=>t.type==='bus')")
  assert page.evaluate("connectionJourneys().filter(t=>t.inferred&&t.date.startsWith('2019')&&[t.origin,t.destination].includes('Bucharest Airport (OTP)')).every(t=>t.type==='bus')")
  assert page.evaluate("connectionJourneys().some(t=>t.inferred&&t.origin==='Kaunas Airport (KUN)'&&t.type==='bus')&&connectionJourneys().some(t=>t.inferred&&t.destination==='Kaunas Airport (KUN)'&&t.type==='bus')")
  assert page.evaluate("connectionJourneys().filter(t=>t.inferred&&t.type==='train'&&[t.origin,t.destination].includes('Vilnius Airport (VNO)')).every(t=>ROUTES[routeId(t)].distanceKm<6)")
  assert page.evaluate("ROUTES['train|Pisa Airport (PSA)|Pisa Centrale'].source.includes('funicular')&&ROUTES['train|Pisa Airport (PSA)|Pisa Centrale'].distanceKm<2"),'PisaMover must follow its own guideway rather than unrelated rail tracks'
  assert page.evaluate("connectionJourneys().filter(t=>t.draw!==false).every(t=>['origin','destination'].every((side,i)=>{const c=city(t[side]);if(c.kind!=='airport')return true;const r=ROUTES[routeId(t)],p=r.points[i?r.points.length-1:0];return 111*Math.hypot(c.lat-p[0],(c.lon-p[1])*Math.cos(c.lat*Math.PI/180))<0.35}))"),'Airport transfer geometry must reach the displayed airport location'
  inferred=page.evaluate("mapJourneys().find(t=>t.inferred&&t.origin==='Barcelona Airport (BCN)')")
  page.evaluate("t=>{select(key(t),[t])}",inferred)
  assert 'Jungtis pagal bendrą taisyklę' in page.locator('#details').inner_text()
  page.evaluate("()=>{clearSelection()}")
  print('Checking surface coverage',flush=True)
  assert page.locator('#types input[value=car]').count()==1
  assert page.evaluate("parseJourneyDate('2001-07-').date==='2001-07' && parseJourneyDate('2012-').date==='2012'")
  assert page.evaluate("trips.filter(t=>t.type==='car').length===2")
  assert page.evaluate("correctTripType('Riimni','San Marino','train')==='bus' && correctTripType('Comaccio','Ferrara','train')==='bus'")
  assert page.evaluate("trips.some(t=>t.datePrecision==='month') && trips.some(t=>t.datePrecision==='year')")
  widths=page.evaluate("() => Object.fromEntries(lines.getLayers().filter(l=>l.options.opacity>0).map(l=>[l.options.routeKey,l.options.weight]))")
  assert len(set(widths.values())) > 1, 'Repeated routes should have different widths'
  coverage=page.evaluate("""() => {
    const surface=trips.filter(t=>['bus','car','ferry','train'].includes(t.type)&&city(t.origin)&&city(t.destination)&&!(t.type==='train'&&railBlocked(t)));
    const missing=surface.filter(t=>!window.ROUTES[routeId(t)]);
    const busPaths=lines.getLayers().filter(l=>l.options.routeType==='bus');
    const ferryPaths=lines.getLayers().filter(l=>l.options.routeType==='ferry');
    if(missing.length)throw Error('Missing bundled geometry');
    if(!busPaths.length||!ferryPaths.length)throw Error('Missing surface routes');
    for(const t of surface){const p=routePaths([t])[0];if(p!==window.ROUTES[routeId(t)].points)throw Error('Surface route replaced with arc');}
    return {surfaceTrips:surface.length,bundledRoutes:Object.keys(window.ROUTES).length};
  }""")
  print('Checking surface clicks',flush=True)
  for kind in ['bus','car','ferry','train']:
   page.evaluate("kind => {lines.getLayers().find(l=>l.options.routeType===kind&&l.options.opacity===0).fire('click')}",kind)
   assert page.locator('#details .trip').count()>0
   assert page.locator('#galleryControls').is_hidden()
  page.evaluate("() => {lines.getLayers().find(l=>l.options.routeKey==='train|Brescia|Orte'&&l.options.opacity===0).fire('click')}")
  details=page.locator('#details').inner_text()
  assert 'Florence' in details and 'Verona' in details
  assert page.evaluate("JSON.stringify(railItinerary({origin:'Orte',destination:'Brescia'}).names)===JSON.stringify(['Orte','Florence','Verona','Brescia'])")
  assert page.evaluate("JSON.stringify(railItinerary({origin:'Brescia',destination:'Orte'}).names)===JSON.stringify(['Brescia','Verona','Florence','Orte'])")
  assert page.evaluate("JSON.stringify(ROUTES['train|Brescia|Orte'].points)===JSON.stringify([...ROUTES['train|Orte|Brescia'].points].reverse())")
  rail=page.evaluate("() => ({points:ROUTES['train|Orte|Brescia'].points,stops:ROUTES['train|Orte|Brescia'].snappedWaypoints})")
  indices=[]
  for lat,lon in rail['stops']:
   i=min(range(len(rail['points'])),key=lambda i:(rail['points'][i][0]-lat)**2+(rail['points'][i][1]-lon)**2)
   assert (rail['points'][i][0]-lat)**2+(rail['points'][i][1]-lon)**2 < .0001
   indices.append(i)
  assert indices==sorted(indices),'Specified stations must be visited in order'
  page.route('https://routing.openrailrouting.org/route?*',lambda route:route.fulfill(status=200,content_type='application/json',body=json.dumps({'paths':[{'distance':100000,'points':{'coordinates':[[23.904,54.898],[24.5,54.8],[25.2848,54.6702]]}}]})))
  page.evaluate("routePaths([{type:'train',origin:'Kaunas',destination:'Vilnius'}])")
  page.wait_for_function("window.ROUTES['train|Kaunas|Vilnius'] !== undefined")
  assert page.evaluate("routePaths([{type:'train',origin:'Kaunas',destination:'Vilnius'}])[0].length===3")
  for origin,destination in [('Karsruhe','Frankfurt-Hanh'),('Frankfurt-Hanh','Karsruhe')]:
   t={'origin':origin,'destination':destination,'type':'bus'}
   itinerary=page.evaluate('t=>roadItinerary(t).names',t)
   assert itinerary[1]=='Mainz' and len(itinerary)==3
   route=page.evaluate('t=>ROUTES[routeId(t)]',t)
   assert route['itinerary']==itinerary
   assert min((lat-49.9929)**2+(lon-8.2473)**2 for lat,lon in route['points']) < .00001,'Road path must pass through Mainz'
   assert not page.evaluate('t=>roadRouteMatches({points:[[0,0],[1,1],[2,2]]},t)',t),'Old direct-route cache must be rejected'
  page.evaluate("() => {lines.getLayers().find(l=>l.options.routeKey==='bus|Frankfurt - Hahn|Karlsruhe'&&l.options.opacity===0).fire('click')}")
  assert 'Mainz' in page.locator('#details').inner_text()
  assert page.evaluate("markers.getLayers().some(l=>l.getTooltip()?.getContent()==='Mainz')")
  overrides=[({'origin':'Vilnius','destination':'Varsuva','type':'train'},['Vilnius','Kaunas','Sestokai','Warsaw']),({'origin':'Varsuva','destination':'Vilnius','type':'train'},['Warsaw','Sestokai','Kaunas','Vilnius']),({'origin':'Kaunas','destination':'Hamburg','type':'bus'},['Kaunas','Warsaw','Frankfurt (Oder)','Berlin','Hamburg']),({'origin':'Hamburg','destination':'Kaunas','type':'bus'},['Hamburg','Berlin','Frankfurt (Oder)','Warsaw','Kaunas'])]
  for t,names in overrides:
   route=page.evaluate('t=>ROUTES[routeId(t)]',t)
   assert route['itinerary']==names
   coordinates=page.evaluate("names=>names.map(n=>[city(n).lat,city(n).lon])",names)
   indices=[]
   for lat,lon in coordinates[1:-1]:
    i=min(range(len(route['points'])),key=lambda i:(route['points'][i][0]-lat)**2+(route['points'][i][1]-lon)**2)
    assert (route['points'][i][0]-lat)**2+(route['points'][i][1]-lon)**2 < .001
    indices.append(i)
   assert indices==sorted(indices),'Specified transit cities must occur in journey order'
  assert page.evaluate("correctTripType('Amalfi','Salerno','train')==='bus' && correctTripType('Comaccio','Porta Garibaldi','train')==='bus'")
  assert page.evaluate("ROUTES['ferry|Naples|Ischia'].points.length>10 && ROUTES['ferry|Ischia|Naples'].points.length>10")
  print('Checking new route calculation',flush=True)
  page.route('https://valhalla1.openstreetmap.de/**',lambda route: route.fulfill(status=200,content_type='application/json',body=json.dumps({'trip':{'status':0,'summary':{'has_ferry':False,'length':100},'legs':[{'shape':'_izlhA~rlgdF_{geC~ywl@_kwzCn`{nI'}]}})))
  page.evaluate("routePaths([{type:'bus',origin:'Kaunas',destination:'Vilnius'}])")
  page.wait_for_function("window.ROUTES['bus|Kaunas|Vilnius'] !== undefined")
  assert page.evaluate("routePaths([{type:'bus',origin:'Kaunas',destination:'Vilnius'}])[0].length > 2")
  print('Checking route failure',flush=True)
  page.unroute('https://valhalla1.openstreetmap.de/**')
  page.route('https://valhalla1.openstreetmap.de/**',lambda route: route.fulfill(status=503,body='Unavailable'))
  assert page.evaluate("routePaths([{type:'bus',origin:'Kaunas',destination:'Bath'}]).length===0")
  page.wait_for_function("routeFailures.has('bus|Kaunas|Bath')")
  assert page.evaluate("routePaths([{type:'bus',origin:'Kaunas',destination:'Bath'}]).length===0")
  page.locator('#year').select_option('2026')
  assert page.evaluate('visible().every(t=>t.date.startsWith("2026"))')
  filtered_widths=page.evaluate("() => Object.fromEntries(lines.getLayers().filter(l=>l.options.opacity>0).map(l=>[l.options.routeKey,l.options.weight]))")
  assert all(w <= widths[k] for k,w in filtered_widths.items())
  assert any(w < widths[k] for k,w in filtered_widths.items()), 'Year filter should reduce repeated route widths'
  assert page.evaluate("transportStatistics(mapJourneys()).find(r=>r.type==='flight').count===visible().filter(t=>t.type==='flight').length")
  page.locator('#types input[value=flight]').uncheck()
  assert 'Skrydžiai' not in page.locator('#transportBody').inner_text()
  assert page.evaluate('visible().every(t=>t.type!=="flight")')
  page.set_viewport_size({'width':390,'height':844})
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  import openpyxl
  from datetime import datetime
  expected=page.evaluate("JSON.stringify(trips.map(t=>[t.origin,t.destination,t.date,t.datePrecision,t.type]).sort())")
  source=json.loads((root/'data.js').read_text(encoding='utf-8').split(' = ',1)[1].strip().rstrip(';'))
  workbook=openpyxl.Workbook();sheet=workbook.active
  sheet.cell(1,1,'Flights');sheet.cell(2,1,'From')
  columns={'flight':1,'train':5,'bus':9,'ferry':13,'car':17}
  for i,t in enumerate(source,3):
   col=columns[t.get('sourceType',t['type'])]
   sheet.cell(i,col,t['origin']);sheet.cell(i,col+1,t['destination'])
   value=datetime.fromisoformat(t['date']) if t['datePrecision']=='day' else t['date']+'-'
   sheet.cell(i,col+2,value)
  fixture=root.parent/'temp'/'trips-import-qa.xlsx';workbook.save(fixture)
  page.locator('#excel').set_input_files(str(fixture))
  page.wait_for_function("document.getElementById('message').textContent.startsWith('Excel')")
  actual=page.evaluate("JSON.stringify(trips.map(t=>[t.origin,t.destination,t.date,t.datePrecision,t.type]).sort())")
  if actual!=expected:print('Roundtrip rows expected/actual:',len(json.loads(expected)),len(json.loads(actual)),flush=True)
  assert actual==expected,'Browser Excel import must preserve partial dates, car types and confirmed corrections'
  assert not errors,errors
  print(json.dumps({**result,**coverage})); print('PASS: route click, filters, mobile layout, no page errors')
  browser.close()
finally: server.shutdown()

