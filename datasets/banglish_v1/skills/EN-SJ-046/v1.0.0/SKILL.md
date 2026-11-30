---
name: learn-off
version: v1.0.0
register: bn-en
description: "Continuous learning mode disable koro"
---

# learn-off (v1.0.0)

Continuous learning mode disable koro

## Instructions

# Learn Off

Continuous learning mode disable koro. Automatic insight extraction bondh hoye jabe.

## What This Does

Continuous learning mode deactivate kore:
- Automatic extraction bondh hoye jay
- Query counting bondh hoye jay
- Manual `/learn` commands gulo tokhono kaj kore

## Instructions

1. Read `knowledge/state.json`
2. State-update koro:
   ```json
   {
     "learning_mode": false,
     "learning_mode_since": null
   }
   ```
3. Updated state-ke `knowledge/state.json`-e abar likhe rakho
4. Ki shika holo tar summary diye user-ke janaye dao

## Output Format

```
Continuous Learning: DISABLED
─────────────────────────────
Learning mode is now inactive.

Session summary:
  - Extractions performed: X
  - Queries analyzed: Y
  - Insights captured: Z

Manual extraction is still available via /learn.
Use /knowledge to view accumulated insights.
```

## Notes

- Learning mode disable korle kono captured insights delete hoy na
- Knowledge base reference-er jonno available thake
- Je kono somoy `/learn-on` diye abar re-enable kore nite paro
