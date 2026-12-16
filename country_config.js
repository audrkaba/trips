// Country membership uses canonical English place names from cities.js.
window.COUNTRY_PLACES = {
 'Lithuania':['Vilnius','Kaunas','Sestokai'],
 'United Kingdom':['London','London - Heathrow','London - Luton','London - Gatwick','London - Stansted','Edinburgh','Manchester','Bristol','Bath','Dover','Maidstone','Glasgow','Stirling','Linlithgow','Folkestone','Brighton','Tonbridge','Rochester','Blackness','Portobello','North Berwick','Tantallon Castle','Roslin'],
 'Italy':['Sirmione','Vasanello','Vignanello','Viterbo','Rome - Fiumicino','Rome','Bologna','Bari','Bergamo','Milan - Malpensa','Milan','Naples','Pisa','Palermo','Orte','Brescia','Pavia','Catania','Florence','Verona','Modena','Ferrara','Comacchio','Ravenna','Rimini','Livorno','Lucca','Syracuse','Taormina','Ischia','Ercolano','Mount Vesuvius','Pompeii','Mount Etna','Torregaveta','Monte di Procida','Bacoli','Baia Castle','Pozzuoli','Porto Garibaldi','Salerno','Amalfi'],
 'Germany':['Frankfurt','Frankfurt - Hahn','Cologne / Bonn','Berlin','Karlsruhe','Hamburg','Heidelberg','Baden-Baden','Freiburg im Breisgau','Bretten','Mainz','Bastei','Travemunde','Lubeck','Bremen','Cuxhaven','Kiel','Schwerin'],
 'Spain':['Barcelona','Mallorca - Palma','Malaga','Cordoba','Caminito del Rey'],
 'Denmark':['Copenhagen'], 'Switzerland':['Geneva','Zurich','Winterthur','Basel'],
 'Croatia':['Zagreb','Zadar','Osijek','Krka National Park','Plitvice Lakes National Park'],
 'Turkey':['Istanbul','Ankara'], 'Netherlands':['Amsterdam','Eindhoven','Enschede'],
 'Czechia':['Prague','Jihlava','Tisa'], 'Latvia':['Riga'], 'Ireland':['Dublin','Shannon','Limerick'],
 'United States':['Orlando','Gainesville'], 'Poland':['Warsaw','Wroclaw'],
 'Romania':['Bucharest','Cluj-Napoca'], 'Austria':['Vienna','Semmering','Salzburg','Hallstatt'],
 'Portugal':['Porto','Lisbon','Coimbra','Cascais','Cabo da Roca','Sintra'], 'Belgium':['Brussels'],
 'Finland':['Helsinki','Jyvaskyla'], 'Azerbaijan':['Baku'], 'Russia':['Moscow'],
 'Belarus':['Minsk'], 'Estonia':['Tallinn','Tartu','Palmse'], 'France':['Tignes','Calais','Paris','Strasbourg'],
 'San Marino':['San Marino'], 'Sweden':['Malmo'], 'Gibraltar (UK territory)':['Gibraltar']
};
window.CITY_PHOTO_NAMES = {
 'London - Heathrow':'London','London - Luton':'London','London - Gatwick':'London','London - Stansted':'London',
 'Rome - Fiumicino':'Rome','Milan - Malpensa':'Milan'
};
// Confirmed durations do not imply exact arrival/departure dates.
window.STAY_CORRECTIONS = [
 {country:'France',arrival:'2007',city:'Paris',days:5,period:'2007 m. birželio vidurys (apie 06-17–06-22)',approximate:true},
 {country:'San Marino',arrival:'2010',city:'San Marino',days:1,period:'2010 m. vienadienė išvyka Rimini → San Marino → Rimini',approximate:true},
 {country:'France',arrival:'2010',city:'Strasbourg',days:1,period:'2010 m. vienadienė išvyka Karlsruhe → Strasbourg → Karlsruhe',approximate:true},
 {country:'Switzerland',arrival:'2010',city:'Basel',days:1,period:'2010 m. vienadienė išvyka Karlsruhe → Basel → Karlsruhe',approximate:true}
];
// Confirmed links: excursion days are unknown, but both legs belong to these stays.
window.STAY_GROUPS = [
 {country:'Germany',city:'Frankfurt - Hahn',arrival:'2010-06-19',departure:'2010-07-20',excursions:[{city:'Strasbourg',date:'2010'},{city:'Basel',date:'2010'}]},
 {country:'Italy',city:'Bologna',arrival:'2010-09-12',departure:'2010-10-10',excursions:[{city:'San Marino',date:'2010'}]}
];
