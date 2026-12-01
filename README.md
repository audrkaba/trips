# Kelionių žemėlapis

Svetainė: https://audrkaba.github.io/trips/

## Kelionių papildymas

Pildykite esamą Excel failą išlaikydami keturias trijų stulpelių grupes: A–C skrydžiai, E–G traukiniai, I–K autobusai, M–O laivai / keltai. Pirmos dvi eilutės yra antraštės. Kiekviena eilutė yra viena atkarpa su tikra Excel data.

Vykdykite `python -X utf8 export_data.py "kelias/kelioniu sarasas.xlsx"`, tada įkelkite pakeistą `data.js` į GitHub. GitHub Pages paskelbs atnaujinimą. Mygtukas „Atnaujinti iš Excel“ skirtas greitai peržiūrai; jis nepakeičia paskelbtų duomenų.

Naujas vietoves pridėkite į `cities.js`: pavadinimas, platuma, ilguma, galimi lentelėje naudojami sinonimai. Koordinatės orientacinės; kai lentelėje aiškiai nurodytas oro uostas, naudojamas oro uosto taškas. Mallorka rodoma ties Palma. Flights and trains use schematic lines. Buses and ferries follow road and sea paths as described below. Lentelės datos ir originalūs pavadinimai nekeičiami.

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
