---
name: travel-procurement
version: v1.0.0
register: bn-en
description: "User-er dewa trip-er shorto onujayi bhromoner transport option-gulo (bus/train/shuttle/taxi/private transfer) khuje ber koro, tulona koro ar shothik poramorsho dao. Route plan kora, bhara tulona kora ar shiddhanto newar moto recommendation dewar jonno eta use koro."
---

# travel-procurement (v1.0.0)

User-er dewa trip-er shorto onujayi bhromoner transport option-gulo (bus/train/shuttle/taxi/private transfer) khuje ber koro, tulona koro ar shothik poramorsho dao. Route plan kora, bhara tulona kora ar shiddhanto newar moto recommendation dewar jonno eta use koro.

## Instructions

# Travel Procurement

## Kajer Dhap (Workflow)
1. Shima-boddhota shongroho koro: tarikh/shomoy-er window, route, jatri shonkha (pax), luggage, budget, aramer shubidha.
2. Kromanushare option khujo: age public transport, tarpor shared shuttle, tarpor private transfer ba taxi.
3. Proti option-ke ekta shadharon format-e shajao (dam, shomoy, cancel korar niyom, upojukto kina/jhuki).
4. Poramorsho dao: shera value, shera shubidha, ar shera bikolpo (fallback).
5. Shorasori shiddhanto jante chao (A/B/C) ar poroborti dhaper kaj toiri rakho.

## Output-er Man (Standard)
- Shonkhipto ar shiddhanto neyar upojogi rakho.
- Proti option-e mot dam ar bastob shotorkota thakte hobe.
- Shobshomoy ekta bikolpo (fallback) rakhbe.

## Reference
- Option ar recommendation template-er jonno `references/option-format.md` pore nio.
