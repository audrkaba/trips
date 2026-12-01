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
  assert page.locator('#galleryControls').is_visible()
  print('Checking surface coverage',flush=True)
  widths=page.evaluate("() => Object.fromEntries(lines.getLayers().filter(l=>l.options.opacity>0).map(l=>[l.options.routeKey,l.options.weight]))")
  assert len(set(widths.values())) > 1, 'Repeated routes should have different widths'
  coverage=page.evaluate("""() => {
    const surface=trips.filter(t=>['bus','ferry','train'].includes(t.type));
    const missing=surface.filter(t=>!window.ROUTES[routeId(t)]);
    const busPaths=lines.getLayers().filter(l=>l.options.routeType==='bus');
    const ferryPaths=lines.getLayers().filter(l=>l.options.routeType==='ferry');
    if(missing.length)throw Error('Missing bundled geometry');
    if(!busPaths.length||!ferryPaths.length)throw Error('Missing surface routes');
    for(const t of surface){const p=routePaths([t])[0];if(p!==window.ROUTES[routeId(t)].points)throw Error('Surface route replaced with arc');}
    return {surfaceTrips:surface.length,bundledRoutes:Object.keys(window.ROUTES).length};
  }""")
  print('Checking surface clicks',flush=True)
  for kind in ['bus','ferry','train']:
   page.evaluate("kind => {lines.getLayers().find(l=>l.options.routeType===kind&&l.options.opacity===0).fire('click')}",kind)
   assert page.locator('#details .trip').count()>0
   assert page.locator('#galleryControls').is_visible()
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
  page.locator('#types input[value=flight]').uncheck()
  assert page.evaluate('visible().every(t=>t.type!=="flight")')
  page.set_viewport_size({'width':390,'height':844})
  assert page.evaluate('document.documentElement.scrollWidth <= innerWidth')
  assert not errors,errors
  print(json.dumps({**result,**coverage})); print('PASS: route click, filters, mobile layout, no page errors')
  browser.close()
finally: server.shutdown()

