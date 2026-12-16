# Kelionių žemėlapis

Svetainė: https://audrkaba.github.io/trips/

## Kelionių papildymas

Pildykite esamą Excel failą išlaikydami grupes: A–C skrydžiai, E–G traukiniai, I–K autobusai, M–O laivai / keltai, Q–S automobiliai. Pirmos dvi eilutės yra antraštės. Kiekviena eilutė yra viena atkarpa; galima nurodyti visą datą, tik metus ir mėnesį arba tik metus.

Vykdykite `python -X utf8 export_data.py "kelias/kelioniu sarasas.xlsx"`, tada įkelkite pakeistą `data.js` į GitHub. GitHub Pages paskelbs atnaujinimą. Mygtukas „Atnaujinti iš Excel“ skirtas greitai peržiūrai; jis nepakeičia paskelbtų duomenų.

Naujas vietoves pridėkite į `cities.js`: pavadinimas, platuma, ilguma, galimi lentelėje naudojami sinonimai. Koordinatės orientacinės; kai lentelėje aiškiai nurodytas oro uostas, naudojamas oro uosto taškas. Mallorka rodoma ties Palma. Flights use schematic arcs. Trains follow existing railway tracks; buses and ferries follow road and sea paths as described below. Lentelės datos ir originalūs pavadinimai nekeičiami.

## Nuotraukų galerijos

Paspauskite miesto tašką žemėlapyje arba miesto mygtuką statistikoje / maršruto detalėse. Dešinėje pasirinkite konkretų apsilankymą. Kiekvienas apsilankymas turi atskirą nuotraukų galeriją, net jeigu miestas tas pats. Persėdimai pažymimi atskirai. London oro uostai priklauso `London`, Rome–Fiumicino – `Rome`, Milan–Malpensa – `Milan` miestui.

Apsilankymo raktas matomas pasirinkto apsilankymo skiltyje „Galerijos duomenys“. Jis sudaromas pagal miestą ir atvykimo įrašą, nepriklauso nuo Excel eilutės numerio. Pridėjus ankstesnių kelionių, esamų raktai nesikeičia. Pakeitus paties atvykimo datą ar maršrutą, atitinkamą galerijos raktą reikia atnaujinti. Vienodiems besidubliuojantiems atvykimo įrašams pridedama atskira žyma.

Sukurkite `photos/` aplanką, įkelkite nuotraukas ir papildykite `photos.js`:

```js
window.VISIT_PHOTOS = {
  'Rome|2023-05-03|flight|Vilnius>Rome': [
    {src: 'photos/rome-2023-01.jpg', caption: 'Romoje, 2023 m.'}
  ]
};
```

Nuotraukų tvarka atitinka masyvo tvarką. Galerijos nesujungiamos tarp apsilankymų. Įkėlus failus ir `photos.js` į GitHub, galeriją matys visi lankytojai. „Pridėti nuotraukų peržiūrai“ priskiria failus tik pasirinktam apsilankymui ir rodo juos iki puslapio uždarymo ar perkrovimo; jis neįkelia nuotraukų į GitHub.

Apsilankymai atkuriami pagal atvykimo ir išvykimo įrašus. Jei datų tikslumo nepakanka keliems apsilankymams susieti, įrašai atskiriami pagal atvykimo maršrutą, neišgalvojant dienų. Kai sąrašas prasideda išvykimu, rodomas apsilankymas su nežinomu atvykimu. Tarpiniai trasos miestai be kelionės įrašo neturi išgalvoto apsilankymo.

Svetainė ir jos duomenys yra vieši. Excel originalas neskelbiamas.

## Šalių statistika

Puslapio apačioje pateikiama preliminari šalių / teritorijų statistika. Šalys vietovėms priskiriamos `country_config.js`; naujai vietovei papildykite ir šį failą. Apsilankymai skaičiuojami pagal tarpvalstybinių atkarpų atvykimus. Vidaus atkarpos nekuria papildomų šalies apsilankymų. Oro persėdimu laikomas tikslia data užfiksuotas atvykimas ir išvykimas lėktuvu tame pačiame mieste tą pačią dieną, kai nėra kito transporto įrašų tame mieste tą dieną. Toks persėdimas neįtraukiamas į apsilankymus ir dienas. Maršruto tarpiniai taškai be atskiro kelionės įrašo neįtraukiami.

Dienos skaičiuojamos tarp užfiksuoto atvykimo ir artimiausio galimo išvykimo į kitą šalį, įskaitant abi datas. Kelis kartus per dieną kertant sieną ta pati kalendorinė diena šalyje skaičiuojama vieną kartą. Metų filtras apkerpa intervalus; transporto filtrai lentelės nekeičia, kad nepradingtų atvykimai ar išvykimai. Nepilnos datos, neužbaigti intervalai ir šalys be užfiksuoto atvykimo pažymimi kaip nežinomi. Trūkstami kelionės įrašai gali pakeisti rezultatus. Lietuva neįtraukiama į statistikos lentelę ir bendrus šalių bei miestų skaičius. Tai kalendorinių dienų, o ne nakvynių ar turizmo statistika.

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


## Confirmed transit cities and updated Excel workbook

Vilnius-Warsaw railway journeys always pass through Kaunas and Sestokai in both directions. Kaunas-Hamburg bus journeys always pass through Warsaw and Berlin in both directions. These waypoints are stored in the railway and road override files, applied during route generation, and displayed in journey details. Reversal uses the same waypoint sequence in reverse order unless an explicit return override is supplied.

Additional user-confirmed normalization: Halstad = Hallstatt, Tiso = Tisa, Saxon Alps entries in this journey = Bastei, Porta Garibaldi = Porto Garibaldi near Comacchio. Salerno-Amalfi and Comacchio-Porto Garibaldi are buses, in both directions, even if stored under the railway heading in the original spreadsheet.

Naples-Ischia sea paths use mapped OSM ways 179606503 and 287683499. Generic city railway endpoints are representative stations; the Naples-Torregaveta connection uses Montesanto rather than routing from an unrelated Naples terminal. Airport train entries use the connected railway stations and do not imply a continuous railway to the airport gate.

`update_workbook.py --input <source.xlsx> --output <staged.xlsx>` adds `Miestu_pavadinimai` (raw spellings paired with English canonical names) and `Keliones_suvienodintos` (original endpoints, standardized endpoints, date precision, transport corrections and specified transit cities). It preserves the original first worksheet and validates its cell values and number formats after saving. Raw workbooks and validation files remain local; they are not published to GitHub. Export reads the first worksheet so selecting a derived sheet in Excel does not change the import source. Stage the workbook separately and check the original file has not changed before replacing it.

Patvirtintos trukmės, kai tikslios datos nežinomos, saugomos `country_config.js` masyve `STAY_CORRECTIONS`. 2007 m. Paris apsilankymui patvirtinta 5 dienų trukmė, birželio vidurys (apie 06-17–06-22); apytikslis datų intervalas nenaudojamas trukmei perskaičiuoti. Originalūs Excel datų įrašai neperrašomi išgalvotomis tiksliomis datomis.

`STAY_GROUPS` susieja patvirtintas vienadienes išvykas su pagrindine viešnage. Strasbourg ir Basel priklauso Karlsruhe 2010-06-19–2010-07-20 viešnagei, San Marino – Bologna 2010-09-12–2010-10-10 viešnagei. Tikslios išvykų datos lieka nežinomos. Kadangi grįžtama tą pačią dieną, pagrindinės šalies kalendorinių dienų intervalas nenutrūksta; grįžimai į šalį neprideda papildomų dienų.

## Physical airports and confirmed connections

`journey_context.js` stores physical locations separately from logical cities, flight-specific airport choices, and user-confirmed supplementary connections. `connections.js` resolves map endpoints and expands the 2001 Hugh Lowe Farms / Mereworth base trips. The original 344 spreadsheet records and their photo visit IDs remain available. Taxi legs use the car color and are labelled “Taksi” in their details.

Confirmed 2001 arrival: Heathrow → London Victoria by taxi, London Victoria → West Malling by train, West Malling → Hugh Lowe Farms by taxi. On 2001-10-20 the return was a single taxi from Hugh Lowe Farms to Heathrow. Journeys recorded as starting or ending at Maidstone in 2001 are connected to the farm via taxi to Mereworth and bus to Maidstone, in the corresponding direction. Their original month-only dates remain month-only.

The 2022-09-10 Prague → Brussels → Kaunas connection uses CRL for both flights, following the user's final correction. On 2025-02-03 Kaunas → Brussels landed at CRL and continued by bus to Brussels; on 2025-02-05 a taxi connected Brussels to BRU before the onward flight to Warsaw.

Run `python -X utf8 build_connections.py` to bundle confirmed road and railway geometries after changing connections. Run builders sequentially because they share `routes.js`. No routing API key is required. Airport and station points are representative public access locations, not confirmed individual gates, platforms or taxi pickup coordinates. The farm point represents the public contact-map location, not the user's exact accommodation.

The “Oro uostai ir jungtys” section lists unresolved airport choices and ground transfers. An unresolved airport is not assigned arbitrarily: its flight endpoint still denotes the logical city and is explicitly listed for clarification. Same-city airport changes remain transfer questions. Connections are excluded from country arrival/day calculations, but confirmed surface stops are added to the country's city list and have their own visit photo galleries.

Geographic sources: [OurAirports data](https://ourairports.com/data/), [Hugh Lowe Farms contact map and address](https://www.hughlowefarms.com/contact), [West Malling station](https://www.nationalrail.co.uk/stations/west-malling/). Road and railway shapes use the OpenStreetMap routing sources described above. Flight-airport choices and transport modes are based on the user's confirmations; unresolved multi-airport cities remain listed for review.


Confirmed follow-up: every Warsaw flight uses Chopin (WAW). The 2025-02-03 CRL bus ends at Brussels-Midi / Zuid, using the station location from the City of Brussels open-data record. The subsequent hotel location is intentionally omitted at the user's request. The 2025-02-05 taxi to BRU remains recorded as a note on the onward flight; it is not drawn from an invented hotel point or from Midi. These settled hotel details are excluded from the clarification queue.


Istanbul flights are confirmed as IST throughout. The 2015 records use the physical Ataturk airport; 2023 and 2026 records use the new Istanbul Airport. Both retain the logical city `Istanbul`, keeping visit photo keys unchanged. Turkish Airlines [documents the relocation on 6 April 2019](https://blog.turkishairlines.com/en/mega-move-the-story-of-turkish-airlines-great-migration/). Rules leave the transition day and any partial period spanning that transition unresolved instead of guessing a terminal. Current airport coordinates come from the corresponding LTBA and LTFM records in OurAirports.

The 2007 Vilnius?Paris return trip is confirmed as Charles de Gaulle (CDG) in both directions. The choice is specific to those 2007 records; future Paris flights require their own airport confirmation. The original year-only precision and confirmed five-day duration are retained.

2007 Paris: confirmed accommodation district République and airport transfers by train in both directions. Châtelet–Les Halles is a tentative recollection, not a confirmed interchange. User subsequently confirmed metro to Republique: draw RER B to the tentative Chatelet-Les Halles interchange, and metro 11 Chatelet to Republique, both directions. Rail geometry uses a representative CDG1 station anchor (terminal unknown). The internal walking interchange is not drawn. Metro geometry is bundled by build_paris_metro.py from official Ile-de-France Mobilites line 11 segments (sections opened by 2007), with the all_tracks cache profile; RER uses OpenRailRouting non_tgv. Dataset: https://data.iledefrance-mobilites.fr/explore/dataset/traces-du-reseau-ferre-idf/ . Sources: https://www.transilien.com/fr/page-lignes/ligne-b and https://www.ratp.fr/vos-lignes/metro/11 .

2015 Kaunas-Hamburg bus in both directions: Warsaw, Frankfurt (Oder), Berlin. 2023 Berlin flight airport transfers are trains; Berlin Alexanderplatz is the user-confirmed city station in both directions.

2020-02-14 and 2025-05-12: user-confirmed OPO to Campanha by Metro do Porto before the train to Coimbra. Only arrivals are added; return airport transfer is not yet confirmed. OPO uses its terminal/Aeroporto metro stop rather than runway reference coordinates. Operator GTFS station anchors from https://dadosabertos.cm-porto.pt/en/dataset/horarios-paragens-e-rotas-metro-porto; rail geometry from OpenRailRouting all_tracks. Exact metro interchange is unspecified; no walking segment inside Campanha is invented.

Lithuanian home-country cities (including Kaunas, Vilnius and their airports) have no visit counts, stay durations or unknown-departure warnings in the city panel. Arrival/departure records and existing gallery IDs remain available as travel records; country statistics continue to exclude Lithuania entirely.

Airport station defaults (2026-12-08): the user requested all missing airport transfers to/from the main city station, preferring rail/metro and otherwise bus. airport_transfers.js stores station/terminal anchors, transport and source links. connections.js generates dated supplemental journeys from actual flight endpoints, skips same-airport same-day flight-only transit, and gives explicit historical transfers and original airport surface records precedence. The source 344 journeys, stay statistics and existing photo-gallery IDs are not changed by inferred transfers. Rule-based transfers are labeled as assumptions in route details and excluded from visit derivation and country enrichment.

The user confirmed all Barcelona flights use BCN, Orlando MCO and Bucharest OTP. Dates matter: VNO trains begin October 2008, Bari airport rail 2013, Helsinki rail 2015, PisaMover 2017, Bologna Marconi Express November 2020, OTP rail December 2020. Thus the listed 2010 Bologna, 2012 Edinburgh and 2019 Bucharest transfers use buses. Luton 2018 retains the original airport-to-airport train record (routed from Parkway), adding its missing terminal bus to Parkway. Other Luton defaults connect Parkway to St Pancras; Gatwick defaults use Thameslink to the same St Pancras station. Shannon uses its main town-centre bus stop; Zagreb and Zadar use their main bus stations. Terminal/station coordinates are representative, not specific gates or exact pedestrian paths. Reviewed transport links are stored on each rule.

Rebuild supplemental cached geometry after changing data/rules:
```
python export_connections.py ../temp/all-airport-connections.json
python build_connections.py --journeys ../temp/all-airport-connections.json --workers 4
python build_special_transfers.py
python check_site.py
```
Use the shared diagnostic wrapper for these jobs. The exporter requires Playwright with Edge, already used for integration checks. At most four requests run concurrently; cache writes happen in one thread. Never publish temporary workbook files or diagnostic logs. The original builders without --journeys preserve cached inferred connections.

PisaMover uses real OSM funicular guideway geometry from build_special_transfers.py because the general rail router snaps to an unrelated railway. Its map endpoints are the two actual PisaMover platforms; walking inside Pisa Centrale is not fabricated. CDG uses the already documented representative CDG1 station point for both flight and rail display to avoid a spurious map gap; actual terminal remains unspecified.

Transport distance/time summary (2026-12-16): transport_statistics.js sums every visible journey, including repetitions and return legs, with an independent toggle for inferred airport transfers (initially included). Flight distance is the airport-to-airport great-circle distance, not the decorative curve or actual flown GPS track. Surface distance uses matching cached route distanceKm or the sum of its mapped geometry segments (ferries). Missing routes stay unknown and are not replaced with straight-line surface estimates. Year and transport filters match the map; country stay calculations and gallery IDs are untouched.

Time is explicitly modeled rather than recorded: default speeds are flight 800, rail/metro 75, bus 60, ferry 30 and car 70 km/h, plus 20 minutes per flight for climb/approach. These are editable scenario assumptions, not measured speeds or historical timetables. Airport wait, taxiing, connection wait and unrecorded traffic/stops are excluded. Results are marked approximate; changing the model affects time only. Defaults and inputs are scoped to this page session.

2005 Italy additions (2026-12-16): 12 new primary records (10 bus, 2 train), bringing the list to 356. Added Brescia-Sirmione-Brescia on May 6; Orte-Vasanello on May 1; Vasanello-Vignanello-Viterbo-Vignanello-Vasanello on May 2; Vasanello-Orte-Rome-Orte-Vasanello on May 8 (bus at Vasanello-Orte, train at Orte-Rome); Vasanello-Orte on May 10. The May 10 Orte-Rome train already existed and was retained exactly once. Original supplied spellings remain in source records, with English map names Sirmione, Vasanello, Vignanello and Viterbo. Orte's map/bus reference is the railway station for the mixed-mode connections. The workbook original sheet is extended without changing existing populated cells; generated normalization sheets are rebuilt. Place-name references: https://visitsirmione.com/ , https://www.comune.vasanello.vt.it/ , https://www.comune.vignanello.vt.it/ .
