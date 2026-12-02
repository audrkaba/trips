window.RAIL_CONFIG = {
  "stations": {
    "Vilnius": [
      54.6702,
      25.2848
    ],
    "Warsaw": [
      52.2289,
      21.0035
    ],
    "Vienna": [
      48.185,
      16.3779
    ],
    "Moscow": [
      55.7763,
      37.58
    ],
    "Helsinki": [
      60.1719,
      24.9414
    ],
    "Jyvaskyla": [
      62.2397,
      25.7568
    ],
    "Rome": [
      41.9009,
      12.502
    ],
    "Orte": [
      42.4426,
      12.4076
    ],
    "Florence": [
      43.7764,
      11.2479
    ],
    "Verona": [
      45.4291,
      10.9823
    ],
    "Brescia": [
      45.5325,
      10.2125
    ],
    "Frankfurt": [
      50.0529,
      8.5703
    ],
    "Karlsruhe": [
      48.9939,
      8.4016
    ],
    "Milan": [
      45.4858,
      9.2043
    ],
    "Pavia": [
      45.1889,
      9.1455
    ],
    "Zurich": [
      47.3782,
      8.5402
    ],
    "Winterthur": [
      47.5002,
      8.7235
    ],
    "Porto": [
      41.1487,
      -8.5851
    ],
    "Coimbra": [
      40.2259,
      -8.4408
    ],
    "Amsterdam": [
      52.3791,
      4.8994
    ],
    "Enschede": [
      52.2224,
      6.8897
    ],
    "Catania": [
      37.5068,
      15.0993
    ],
    "Palermo": [
      38.1093,
      13.3663
    ],
    "London": [
      51.4952,
      -0.1441
    ],
    "Maidstone": [
      51.277,
      0.5213
    ],
    "Edinburgh": [
      55.952,
      -3.189
    ],
    "Glasgow": [
      55.8624,
      -4.2512
    ],
    "Stirling": [
      56.1197,
      -3.9359
    ],
    "Linlithgow": [
      55.9764,
      -3.5959
    ],
    "Calais": [
      50.9534,
      1.8501
    ],
    "Paris": [
      48.8809,
      2.3553
    ],
    "Bologna": [
      44.5059,
      11.3416
    ],
    "Modena": [
      44.6538,
      10.9309
    ],
    "Ferrara": [
      44.8431,
      11.6049
    ],
    "Ravenna": [
      44.4189,
      12.2086
    ],
    "Rimini": [
      44.064,
      12.5747
    ],
    "Pisa": [
      43.7081,
      10.3984
    ],
    "Lucca": [
      43.8373,
      10.5046
    ],
    "Livorno": [
      43.554,
      10.3361
    ],
    "Syracuse": [
      37.0698,
      15.2809
    ],
    "Taormina": [
      37.8433,
      15.2823
    ],
    "Heidelberg": [
      49.4036,
      8.675
    ],
    "Strasbourg": [
      48.5852,
      7.7345
    ],
    "Basel": [
      47.5474,
      7.5896
    ],
    "Baden-Baden": [
      48.7919,
      8.1904
    ],
    "Freiburg im Breisgau": [
      47.9977,
      7.8417
    ],
    "Bretten": [
      49.0327,
      8.6965
    ],
    "Kaunas": [
      54.8867,
      23.9314
    ],
    "Sestokai": [
      54.3609278,
      23.4440652
    ],
    "Naples": [
      40.8526,
      14.2722
    ],
    "Pompeii": [
      40.7447,
      14.4987
    ],
    "Ercolano": [
      40.8076,
      14.3397
    ],
    "Salerno": [
      40.6746,
      14.7729
    ],
    "Pozzuoli": [
      40.8272,
      14.1265
    ],
    "Torregaveta": [
      40.811495,
      14.0448721
    ],
    "Copenhagen": [
      55.6726,
      12.5648
    ],
    "Malmo": [
      55.6095,
      13.0005
    ],
    "Hamburg": [
      53.5528,
      10.0065
    ],
    "Travemunde": [
      53.9644,
      10.8757
    ],
    "Lubeck": [
      53.8678,
      10.6696
    ],
    "Cuxhaven": [
      53.8591,
      8.7024
    ],
    "Bremen": [
      53.0835,
      8.8138
    ],
    "Kiel": [
      54.3149,
      10.1313
    ],
    "Schwerin": [
      53.6336,
      11.4078
    ],
    "London - Luton": [
      51.8722,
      -0.3959
    ],
    "London - Gatwick": [
      51.1566,
      -0.1611
    ]
  },
  "overrides": [
    {
      "from": "Orte",
      "to": "Brescia",
      "via": [
        "Florence",
        "Verona"
      ],
      "transfers": [
        "Verona"
      ]
    },
    {
      "from": "Vilnius",
      "to": "Warsaw",
      "via": [
        "Kaunas",
        "Sestokai"
      ],
      "transfers": []
    }
  ],
  "pendingConnections": [],
  "endpointOverrides": [
    {
      "from": "Naples",
      "to": "Torregaveta",
      "stations": {
        "Naples": [
          40.8469079,
          14.2453043
        ]
      }
    }
  ],
  "profileOverrides": [
    {
      "from": "Naples",
      "to": "Torregaveta",
      "profile": "all_tracks"
    }
  ]
};
