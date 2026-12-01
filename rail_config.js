window.RAIL_CONFIG = {
  "stations": {
    "Vilnius": [54.6702,25.2848], "Warsaw": [52.2289,21.0035],
    "Vienna": [48.185,16.3779], "Moscow": [55.7763,37.58],
    "Helsinki": [60.1719,24.9414], "Jyvaskyla": [62.2397,25.7568],
    "Rome": [41.9009,12.502], "Orte": [42.4426,12.4076],
    "Florence": [43.7764,11.2479], "Verona": [45.4291,10.9823],
    "Brescia": [45.5325,10.2125], "Frankfurt": [50.0529,8.5703],
    "Karlsruhe": [48.9939,8.4016], "Milan": [45.4858,9.2043],
    "Pavia": [45.1889,9.1455], "Zurich": [47.3782,8.5402],
    "Winterthur": [47.5002,8.7235], "Porto": [41.1487,-8.5851],
    "Coimbra": [40.2259,-8.4408], "Amsterdam": [52.3791,4.8994],
    "Enschede": [52.2224,6.8897], "Catania": [37.5068,15.0993],
    "Palermo": [38.1093,13.3663]
  },
  "overrides": [
    {"from":"Orte", "to":"Brescia", "via":["Florence","Verona"], "transfers":["Verona"]}
  ]
};
