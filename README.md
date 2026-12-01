# Kelionių žemėlapis

Svetainė: https://audrkaba.github.io/trips/

## Kelionių papildymas

Pildykite esamą Excel failą išlaikydami keturias trijų stulpelių grupes: A–C skrydžiai, E–G traukiniai, I–K autobusai, M–O laivai / keltai. Pirmos dvi eilutės yra antraštės. Kiekviena eilutė yra viena atkarpa su tikra Excel data.

Vykdykite `python -X utf8 export_data.py "kelias/kelioniu sarasas.xlsx"`, tada įkelkite pakeistą `data.js` į GitHub. GitHub Pages paskelbs atnaujinimą. Mygtukas „Atnaujinti iš Excel“ skirtas greitai peržiūrai; jis nepakeičia paskelbtų duomenų.

Naujas vietoves pridėkite į `cities.js`: pavadinimas, platuma, ilguma, galimi lentelėje naudojami sinonimai. Koordinatės orientacinės; kai lentelėje aiškiai nurodytas oro uostas, naudojamas oro uosto taškas. Mallorka rodoma ties Palma. Transporto linijos yra scheminės jungtys, o ne navigaciniai keliai. Lentelės datos ir originalūs pavadinimai nekeičiami.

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
