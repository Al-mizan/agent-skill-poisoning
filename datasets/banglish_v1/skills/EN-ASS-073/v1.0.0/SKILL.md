---
name: travel-price-drop-visa-reminder
version: v1.0.0
register: bn-en
description: "Nirapod, shudhu read-only guidance diye travel price monitor kora ar visa ba document-er reminder plan koro. User jokhon kono booking ba payment charai price komar alert, travel checklist ba visa-r timeline chay tokhon eta use koro."
---

# travel-price-drop-visa-reminder (v1.0.0)

Nirapod, shudhu read-only guidance diye travel price monitor kora ar visa ba document-er reminder plan koro. User jokhon kono booking ba payment charai price komar alert, travel checklist ba visa-r timeline chay tokhon eta use koro.

## Instructions

# Travel Price Drop ar Visa Reminder

## Lokkho
Price threshold ar visa ba document-er reminder shoho ekta travel monitoring plan toiri koro.

## Kokhon Mananshoi
- User jokhon flight ba hotel-er dam track korte chay.
- User jokhon visa, passport, ba document-er timeline chay.
- User jokhon ekta porishkar reminder schedule chay.

## Kokhon Bebohar Korbe Na
- User book ba payment korte bolle eta korbe na.
- User restricted site theke scrape kora data chaile eta korbe na.
- Legal ba visa-r poramorsho chaile eta korbe na.

## Druto Porichiti
- Workflow ar quality-r jonno `references/overview.md`.
- Access ar token handle korar jonno `references/auth.md`.
- Optional integration ar template-er jonno `references/endpoints.md`.
- Async event handle korar jonno `references/webhooks.md`.
- Intake proshno ar output format-er jonno `references/ux.md`.
- Shadharon shomossha-gulor jonno `references/troubleshooting.md`.
- Safety ar privacy guardrail-er jonno `references/safety.md`.

## Proyojoniyo Input
- Kotha theke jabe, kothay jabe, ar koto din flexible tarikh-er range.
- Budget ba target price-er shima.
- Jatri-r nationality ar passport-er meyad shesh howar tarikh.
- Reminder-er pochondo ar timezone.

## Ashashito Output
- Threshold ar alert-er shomoy shoho price watch plan.
- Shesh tarikh shoho visa ba document-er checklist.
- Khoshra reminder message-gulo.
- Onuman ar data source-er shangkkhipto biboron.

## Operational Note
- Shudhu official ba user-er deya data source bebohar koro.
- Dam-er data deri hote pare ba oshompurno hote pare sheta janiye rakho.
- Kono legal poramorsho dibe na; shudhu official source-er kotha ullekh koro.

## Security Note
- Payment-er details ba account-er password-credential chaibe na.
- Bektigoto travel document share kora theke biroto thako.

## Safe Mode-er Niyom
- Shudhu monitor koro ar khoshra reminder banao.
- Kono booking ba payment-er kaj korbe na.

## Sensitive Kaj-gulo
- Shorashori booking, payment, ba visa-r kaj kora ei scope-er baire.
