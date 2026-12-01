# Kelionių žemėlapis

Svetainė: https://audrkaba.github.io/trips/

## Kelionių papildymas

Pildykite esamą Excel failą išlaikydami grupes: A–C skrydžiai, E–G traukiniai, I–K autobusai, M–O laivai / keltai, Q–S automobiliai. Pirmos dvi eilutės yra antraštės. Kiekviena eilutė yra viena atkarpa; galima nurodyti visą datą, tik metus ir mėnesį arba tik metus.

Vykdykite `python -X utf8 export_data.py "kelias/kelioniu sarasas.xlsx"`, tada įkelkite pakeistą `data.js` į GitHub. GitHub Pages paskelbs atnaujinimą. Mygtukas „Atnaujinti iš Excel“ skirtas greitai peržiūrai; jis nepakeičia paskelbtų duomenų.

Naujas vietoves pridėkite į `cities.js`: pavadinimas, platuma, ilguma, galimi lentelėje naudojami sinonimai. Koordinatės orientacinės; kai lentelėje aiškiai nurodytas oro uostas, naudojamas oro uosto taškas. Mallorka rodoma ties Palma. Flights use schematic arcs. Trains follow existing railway tracks; buses and ferries follow road and sea paths as described below. Lentelės datos ir originalūs pavadinimai nekeičiami.

## Nuotraukų galerijos

Paspaudus liniją dešinėje rodomas galerijos raktas, pvz. `bus|Kaunas|Riga`. Sukurkite `photos/` aplanką, įkelkite nuotraukas ir papildykite `photos.js`:

```js
window.PHOTOS = {
  'bus|Kaunas|Riga': [
    {src: 'photos/ryga-01.jpg', caption: 'Rygoje'},
    {src: 'photos/ryga-02.jpg', caption: 'Kelionės akimirka'}
  ]
};
```

Galerija susieta su transporto tipu ir abiem maršruto galais; datos rodomos kartu. Nuotraukų tvarka atitinka masyvo tvarką. Įkėlus failus ir `photos.js` į GitHub, galeriją matys visi svetainės lankytojai. Mygtukas „Pridėti nuotraukų peržiūrai“ rodo vietinius failus tik iki puslapio uždarymo ar perkrovimo; jis neįkelia nuotraukų į GitHub.

Svetainė ir jos duomenys yra vieši. Excel originalas neskelbiamas. Žemėlapio plytelės ir bibliotekos įkeliamos iš išorinių paslaugų; reikalingas internetas.


## Road and sea paths

Bus and car journeys follow the OpenStreetMap road network using the corresponding Valhalla bus or auto profile with `shortest: true`, `disable_hierarchy_pruning: true` and `exclude_ferries: true`. Distance is the optimization criterion, rather than journey time. Routing respects available road-network restrictions; hierarchy limits imposed by the routing server can affect global optimality over long distances. Each direction is calculated separately to respect one-way streets.

`routes.js` bundles directed road paths for buses and cars, railway paths, and mapped ferry paths. Existing journeys render without contacting a routing API. Run `python -X utf8 build_routes.py` after adding cities and exporting a new spreadsheet to add missing bus paths to the bundle. Successful existing results are reused. Delete a specific cache entry before recalculating it when necessary.

A newly imported bus pair without bundled geometry is calculated on demand and cached in that browser. Until successful, no invented arc is drawn. If routing fails, a status message is shown. A missing ferry path must be added explicitly to `ferry_routes.json` and bundled by `build_routes.py`; the site does not invent a sea route.

Ferry geometry is taken from mapped OpenStreetMap ferry ways:

- Dover / Calais: https://www.openstreetmap.org/way/121499137
- Tallinn / Helsinki: https://www.openstreetmap.org/way/140673970
- Helsinki / Tallinn: https://www.openstreetmap.org/way/195722112

Sea lines begin and end at ferry terminals, rather than city centers. The spreadsheet does not identify terminals, operators or ship GPS tracks, so these mapped paths represent the connection, not a verified historical sailing track. Road routes are also reconstructions using current map data, not recorded historical tracks.

Routing: https://valhalla.github.io/valhalla/api/route/api-reference/
Map data and route geometry: copyright OpenStreetMap contributors, ODbL: https://www.openstreetmap.org/copyright


## Railway routes and specified transfers

Railways use OpenRailRouting (OpenStreetMap tracks, `non_tgv` railway profile), with railway connections cached in both directions. These are track-network reconstructions, not verified historical train schedules. The endpoints use representative stations listed in `rail_config.js`. Station names were not supplied in the spreadsheet, so exact historical platforms and city terminals are not asserted.

`rail_config.js` preserves user-specified intermediate cities and transfers. Orte to Brescia is routed as Orte -> Florence -> Verona -> Brescia, with a transfer in Verona. The return is automatically Brescia -> Verona -> Florence -> Orte. Florence and Verona are visible on the map when this route is shown. Full itineraries and transfer details appear only after clicking the line.

Each entry in `overrides` has `from`, `to`, `via` and `transfers`. A direct override takes precedence over a reverse override. If no separate return entry exists, the return uses the same intermediate cities in reverse order. Add a separate reversed entry to specify a different return itinerary. Add missing cities to `cities.js` and station coordinates to `rail_config.js`.

After exporting updated trips, run `python -X utf8 build_rail_routes.py` and publish the resulting `routes.js` together with configuration changes. It recalculates only missing or changed itineraries. Railway journeys imported for preview without cached geometry are routed on demand and cached in that browser; no artificial arc is substituted if rail routing fails.

Railway engine: https://github.com/geofabrik/OpenRailRouting
Routing service: https://routing.openrailrouting.org/


## Spreadsheet updates, cars and date precision

The fifth group Q-S (`Automobilis`) imports as `car`, displayed in coral pink with its own filter. Cars follow shortest road-network paths using Valhalla `auto` costing. Both export and browser import accept native Excel dates, ISO full dates, year-month values such as `2001-07-`, and year-only values such as `2012-`. Trailing separators are removed; unknown months or days remain unknown. Popups explicitly identify missing date components, and year filters work at every precision.

`trip_rules.js` preserves user-confirmed transport corrections on every import. Ferrara-Comacchio and Rimini-San Marino are buses in both directions even when left under the train heading in Excel. The export retains the original type in `sourceType` where corrected; the source workbook is not modified. The browser preview applies the same rules. `Rosvel` is mapped to Roslin as confirmed by the user. Original workbook place strings remain in the data; map labels use English names.

Park destinations use representative visitor-access coordinates, not a confirmed historical entrance or exact bus stop. Generic London and Paris entries refer to the city; an unspecified airport is not invented.

Update sequence (run sequentially because route builders share the geometry cache):

1. `python -X utf8 export_data.py`
2. Add any new city aliases / coordinates and railway station coordinates.
3. `python -X utf8 build_routes.py`
4. `python -X utf8 build_rail_routes.py`
5. Publish the changed data, geometry and configuration files to GitHub.


## Specified road waypoints

`road_config.js` preserves user-specified intermediate cities for bus and car journeys. Karlsruhe to Frankfurt - Hahn is routed through Mainz in both directions. Each direction is calculated separately on the road network, honoring one-way streets. Mainz is displayed as an intermediate city; a transfer is not asserted.

A direct override (`type`, `from`, `to`, `via`) takes precedence over a reverse override. If no separate return entry exists, the return uses the same waypoints in reverse order. Changed itineraries invalidate the bundled and browser-local route cache, so an old direct route cannot replace the specified waypoint. Run `build_routes.py` after editing road waypoints, then publish the configuration, geometry and updated script references.
