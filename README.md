# Kelionių žemėlapis

Svetainė: https://audrkaba.github.io/trips/

## Kelionių papildymas

Pildykite esamą Excel failą išlaikydami keturias trijų stulpelių grupes: A–C skrydžiai, E–G traukiniai, I–K autobusai, M–O laivai / keltai. Pirmos dvi eilutės yra antraštės. Kiekviena eilutė yra viena atkarpa su tikra Excel data.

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

Bus journeys follow the OpenStreetMap road network using Valhalla bus routing with `shortest: true`, `disable_hierarchy_pruning: true` and `exclude_ferries: true`. Distance is the optimization criterion, rather than journey time. Routing respects available road-network restrictions; hierarchy limits imposed by the routing server can affect global optimality over long distances. Each direction is calculated separately to respect one-way streets.

`routes.js` bundles 25 directed bus paths and four directed ferry paths. Existing journeys render without contacting a routing API. Run `python -X utf8 build_routes.py` after adding cities and exporting a new spreadsheet to add missing bus paths to the bundle. Successful existing results are reused. Delete a specific cache entry before recalculating it when necessary.

A newly imported bus pair without bundled geometry is calculated on demand and cached in that browser. Until successful, no invented arc is drawn. If routing fails, a status message is shown. A missing ferry path must be added explicitly to `ferry_routes.json` and bundled by `build_routes.py`; the site does not invent a sea route.

Ferry geometry is taken from mapped OpenStreetMap ferry ways:

- Dover / Calais: https://www.openstreetmap.org/way/121499137
- Tallinn / Helsinki: https://www.openstreetmap.org/way/140673970
- Helsinki / Tallinn: https://www.openstreetmap.org/way/195722112

Sea lines begin and end at ferry terminals, rather than city centers. The spreadsheet does not identify terminals, operators or ship GPS tracks, so these mapped paths represent the connection, not a verified historical sailing track. Road routes are also reconstructions using current map data, not recorded historical tracks.

Routing: https://valhalla.github.io/valhalla/api/route/api-reference/
Map data and route geometry: copyright OpenStreetMap contributors, ODbL: https://www.openstreetmap.org/copyright


## Railway routes and specified transfers

Railways use OpenRailRouting (OpenStreetMap tracks, `non_tgv` railway profile), with 12 connections cached in both directions. These are track-network reconstructions, not verified historical train schedules. The endpoints use representative stations listed in `rail_config.js`. Station names were not supplied in the spreadsheet, so exact historical platforms and city terminals are not asserted.

`rail_config.js` preserves user-specified intermediate cities and transfers. Orte to Brescia is routed as Orte -> Florence -> Verona -> Brescia, with a transfer in Verona. The return is automatically Brescia -> Verona -> Florence -> Orte. Florence and Verona are visible on the map when this route is shown. Full itineraries and transfer details appear only after clicking the line.

Each entry in `overrides` has `from`, `to`, `via` and `transfers`. A direct override takes precedence over a reverse override. If no separate return entry exists, the return uses the same intermediate cities in reverse order. Add a separate reversed entry to specify a different return itinerary. Add missing cities to `cities.js` and station coordinates to `rail_config.js`.

After exporting updated trips, run `python -X utf8 build_rail_routes.py` and publish the resulting `routes.js` together with configuration changes. It recalculates only missing or changed itineraries. Railway journeys imported for preview without cached geometry are routed on demand and cached in that browser; no artificial arc is substituted if rail routing fails.

Railway engine: https://github.com/geofabrik/OpenRailRouting
Routing service: https://routing.openrailrouting.org/
