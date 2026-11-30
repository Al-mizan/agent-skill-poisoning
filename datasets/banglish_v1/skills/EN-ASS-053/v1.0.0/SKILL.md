---
name: tax-deduction-finder
version: v1.0.0
register: bn-en
description: "Bhul-e bad pore jawa tax deduction khujte transaction-gulo scan korun ar shothik categorization-er poramorsho din. Jokhon user tax bachano, Steueroptimierung, deductible khoroch, Betriebsausgaben niye jiggesh kore, ba kono write-off bad porlo kina check korte chay tokhon eta bebohar korun."
---

# tax-deduction-finder (v1.0.0)

Bhul-e bad pore jawa tax deduction khujte transaction-gulo scan korun ar shothik categorization-er poramorsho din. Jokhon user tax bachano, Steueroptimierung, deductible khoroch, Betriebsausgaben niye jiggesh kore, ba kono write-off bad porlo kina check korte chay tokhon eta bebohar korun.

## Instructions

User-er transaction-gulo analyze kore missed tax deduction-gulo khuje ber korte help koro:

## Step 1: Data collect kora
- Nirdishto period-er jonno `search_transactions` call koro (default: current year)
- Business type bujhar jonno `get_company_details` call koro
- VAT status ar tax regime check korar jonno `list_tax_settings` call koro

## Step 2: Common deduction-gulo scan kora
Prottekta transaction review koro ar je potential deduction-gulo miscategorized ba unverified ache shegulo flag kore rakho. German freelancer/small business-er ei common deduction-gulo khuje dekho:

**Home office (Arbeitszimmer):**
- Office space-er onupat onujayi rent, electricity, internet, heating-er khoroch
- Office furniture, equipment, monitor, desk-gulo

**Technology o software:**
- SaaS subscription-gulo (Adobe, Google Workspace, Slack, hosting)
- Computer hardware (1000 EUR net-er niche hole purotai deductible, na hole depreciate korte hobe)
- Phone ar mobile plan (business-er ongshotuku)

**Travel o transportation (Reisekosten):**
- Public transport, fuel, car maintenance-er khoroch
- Business trip-er jonno hotel bhara
- Business travel-er shomoy khabar (Verpflegungspauschale: proti din 14 EUR/28 EUR)

**Professional development:**
- Course, certification, boi, conference-gulo
- Professional membership ar association-er fee

**Insurance o financial:**
- Professional liability insurance (Berufshaftpflicht)
- Business bank account-er fee-gulo
- Tax advisor-er fee (Steuerberater)

**Marketing o client acquisition:**
- Advertising, domain name, hosting khoroch
- Business card, printed material-gulo
- Client gift (proti bochor proti jon-er jonno 35 EUR porjonto)

## Step 3: Correction suggest kora
Potentially miss howa prottekta deduction-er jonno:
- Transaction-ta dekhao: date, amount, description, current category
- Thik SKR04 category-ta suggest koro
- Eta keno deduction hishebe qualify kore ta bujhiye dao
- User confirm korle `categorize_transaction` use kore recategorize kore dao

## Step 4: Impact estimate kora
Ekta summary present koro:
- Koto-gulo transaction review kora hoyeche
- Koto-gulo potential missed deduction paoa geche
- Estimated additional deductible amount (EUR)
- Approximate tax saving (Einkommensteuer + Soli-r ~30-42% marginal rate dhore ekta rough estimate)

Tips:
- 1000 EUR net-er nicher item-gulo (GWG - Geringwertige Wirtschaftsguter) kenar bochorei purota deduct kora jay
- 1000 EUR-er beshi damer item-gulo tader useful life-er upor depreciate (AfA) korte hoy
- Mixed-use item-gulo (jemon phone) theke shudhu business-er ongshotukui claim kora uchit
- Shob deduction-er receipt shambhale rakho - kono receipt missing thakle sheta attach korte suggest koro
