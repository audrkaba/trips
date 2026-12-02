window.TRIP_RULES = {
  "typeOverrides": [
    {
      "from": "Rimini",
      "to": "San Marino",
      "sourceType": "train",
      "type": "bus",
      "bidirectional": true
    },
    {
      "from": "Ferrara",
      "to": "Comacchio",
      "sourceType": "train",
      "type": "bus",
      "bidirectional": true
    },
    {
      "from": "Salerno",
      "to": "Amalfi",
      "sourceType": "train",
      "type": "bus",
      "bidirectional": true
    },
    {
      "from": "Comacchio",
      "to": "Porto Garibaldi",
      "sourceType": "train",
      "type": "bus",
      "bidirectional": true
    }
  ]
};
function correctTripType(origin,destination,type){const a=CITIES[origin.trim().toLowerCase()]?.name||origin,b=CITIES[destination.trim().toLowerCase()]?.name||destination;const rule=TRIP_RULES.typeOverrides.find(r=>r.sourceType===type&&((r.from===a&&r.to===b)||(r.bidirectional&&r.from===b&&r.to===a)));return rule?rule.type:type}
