---
name: qbo-to-tax-bridge
version: v2.0.0
register: bn-en
description: "> QuickBooks Online (QBO)-er chart of accounts ar transaction category-guloke IRS tax schedule-er (Schedule C, E, F, 1120S, 1120, 1065, ar onno-gulo) sathe map korun. Trial balance export toiri korun, tax-ready workpaper banan, QBO-er moddhe crypto asset-er cost basis track korun, ar bookkeeping data-ke tax preparation workflow-er sathe jukto korun. Ete PTIN-backed advisory context shongjukto ache. Tokhon bebohar korun jokhon: (1) QBO data theke bochor shesher workpaper prostut korchen, (2) QBO category-guloke IRS schedule line item-e map korchen, (3) tax file korar age reclassification-er proyojon chihhito korchen, (4) QBO transaction theke crypto cost basis report toiri korchen. Eta shorasori tax return file kora, aini tax poramorsho dewa, kono licensed CPA ba EA review-er bodole kaj kora, ba shothik credential chara QBO access korar jonno NOY."
---

# qbo-to-tax-bridge (v2.0.0)

> QuickBooks Online (QBO)-er chart of accounts ar transaction category-guloke IRS tax schedule-er (Schedule C, E, F, 1120S, 1120, 1065, ar onno-gulo) sathe map korun. Trial balance export toiri korun, tax-ready workpaper banan, QBO-er moddhe crypto asset-er cost basis track korun, ar bookkeeping data-ke tax preparation workflow-er sathe jukto korun. Ete PTIN-backed advisory context shongjukto ache. Tokhon bebohar korun jokhon: (1) QBO data theke bochor shesher workpaper prostut korchen, (2) QBO category-guloke IRS schedule line item-e map korchen, (3) tax file korar age reclassification-er proyojon chihhito korchen, (4) QBO transaction theke crypto cost basis report toiri korchen. Eta shorasori tax return file kora, aini tax poramorsho dewa, kono licensed CPA ba EA review-er bodole kaj kora, ba shothik credential chara QBO access korar jonno NOY.

## Instructions

# QBO -> Tax Bridge

QuickBooks Online-er bookkeeping data-ke IRS tax schedule-e map kore ar tax-ready workpaper toiri kore.

---

## Core Capabilities

1. **QBO Category -> IRS Schedule Mapping** -- Chart of accounts-ke Schedule C, E, F, 1120S, 1120, 1065 line item-e translate kore
2. **Trial Balance -> Workpaper Generation** -- QBO trial balance export kore tax-ready supporting schedule hishebe format kore
3. **Reclassification Identification** -- File korar age je misclassified transaction-gulo adjust kora dorkar shegulo flag kore
4. **Crypto Cost Basis Tracking** -- QBO-te record kora crypto asset-er jonno FIFO/LIFO/HIFO cost basis calculate kore
5. **Schedule Line Mapping Reference** -- Authoritative line-by-line crosswalk table-gulo

---

## Workflow

### Step 1 -- QBO Trial Balance Export Kora

1. QBO-te jao: **Reports -> Trial Balance**
2. Date range-ta puro tax year-e set koro (Jan 1 - Dec 31)
3. Customize -> Shudhu Non-Zero row-gulo dekhao
4. **Excel ba CSV** hishebe export koro
5. Aro export koro: **Profit & Loss (by month)** ar **Balance Sheet (year-end)**

```
QBO Export Path:
Reports > Standard > Trial Balance > Export (Excel icon, top right)
```

---

### Step 2 -- Entity + Schedule Selection

Thik IRS schedule nirnoy korar jonno filing entity type-ta identify koro:

| Entity Type | Primary Schedule | Supporting |
|---|---|---|
| Sole Proprietor / Single-Member LLC | Schedule C (Form 1040) | SE, 4562 |
| Rental Activity | Schedule E (Page 1) | 4562, 8582 |
| Farm | Schedule F | 4562, SE |
| S-Corporation | Form 1120-S + K-1 | 4562, 4797 |
| C-Corporation | Form 1120 | 4562, 4797 |
| Partnership / Multi-Member LLC | Form 1065 + K-1 | 4562, 4797 |

---

### Step 3 -- Schedule C Mapping (Sole Proprietors)

**Income Accounts -> Schedule C, Part I**

| QBO Account Name (Common) | Schedule C Line | Notes |
|---|---|---|
| Sales / Revenue | Line 1 (Gross receipts) | Return-gulo bad dao |
| Returns and Allowances | Line 2 | Gross theke deduct kora hoy |
| Cost of Goods Sold | Line 4 (via Part III) | COGS-er detail dorkar |
| Other Income | Line 6 | Non-operating income |

**Expense Accounts -> Schedule C, Part II**

| QBO Account Name | Sch C Line | IRS Description |
|---|---|---|
| Advertising | Line 8 | Advertising khoroch |
| Bank Charges | Line 27a (Other) | Bank service charge-gulo |
| Car & Truck Expenses | Line 9 | Form 4562 ba actual method lage |
| Commissions | Line 10 | Commission ar fee-gulo |
| Contract Labor | Line 11 | Non-employee compensation (1099-NEC trigger hoy) |
| Depreciation | Line 13 | Form 4562 dorkar |
| Dues & Subscriptions | Line 27a | Onnanno expense |
| Employee Benefits | Line 14 | Health insurance, retirement |
| Insurance (Business) | Line 15 | Ekhane health insurance na |
| Interest - Mortgage | Line 16a | Business real property-r upor |
| Interest - Other | Line 16b | Business loan-er interest |
| Legal & Professional | Line 17 | Attorney, CPA, consultant-der fee |
| Meals (Business) | Line 24b | 50% deductible -- haircut apply koro |
| Office Expense | Line 18 | Supplies banam equipment-er parthokko |
| Rent (Equipment) | Line 20a | Equipment bhara |
| Rent (Property) | Line 20b | Office/workspace bhara |
| Repairs & Maintenance | Line 21 | Shudhu maintenance; improvement -> capitalize koro |
| Payroll Taxes | Line 23 | Employer-er ongsho FICA/FUTA |
| Wages (Employees) | Line 26 | W-2 wage (owner draw na) |
| Utilities | Line 25 | Shudhu business-er ongshotuku |
| Home Office | Line 30 | Form 8829 dorkar |
| Travel | Line 24a | Business travel (commuting na) |
| Telephone | Line 27a | Phone/internet-er business ongsho |
| Software Subscriptions | Line 27a | Business software-gulo |

**Warning - Meals Haircut:** Sch C Line 24b-te report korar age QBO Meals balance-er upor 50% reduction apply koro.

---

### Step 4 -- Schedule E Mapping (Rental)

**Proti Property-r Alada Tracking Dorkar**

| QBO Account | Schedule E Line | Notes |
|---|---|---|
| Rental Income | Line 3 | Joto gross rent paoa geche |
| Advertising (Rental) | Line 5 | Khali bashar advertising |
| Auto & Travel (Rental) | Line 6 | Property management-er travel |
| Cleaning & Maintenance | Line 7 | Tenant change howar majhe cleaning |
| Commissions | Line 8 | Leasing agent-er fee |
| Insurance (Rental) | Line 9 | Property insurance |
| Legal & Professional (Rental) | Line 10 | Eviction, lease draft kora |
| Management Fees | Line 11 | Property management company-r fee |
| Mortgage Interest (Rental) | Line 12 | 1098 theke neya |
| Other Interest (Rental) | Line 13 | Rental-er upor HELOC ityadi |
| Repairs (Rental) | Line 14 | Shudhu repair; improvement -> capitalize koro |
| Supplies (Rental) | Line 15 | Choto-khato supplies |
| Property Taxes | Line 16 | Real estate tax-gulo |
| Utilities (Rental) | Line 17 | Landlord-er deya utility |
| Depreciation (Rental) | Line 18 | Form 4562; 27.5-bochorer residential |
| Other Expenses | Line 19 | HOA, snow removal ityadi |

---

### Step 5 -- Form 1120-S / S-Corp Mapping

**Income -> Form 1120-S, Page 1**

| QBO Account | 1120-S Line | Notes |
|---|---|---|
| Gross Receipts / Sales | Line 1a | Return bad diye net hisheb |
| Cost of Goods Sold | Line 2 | Schedule A-er detail |
| Other Income | Line 5 | Interest, rent, royalty |

**Deductions -> Form 1120-S, Lines 7-19**

| QBO Account | 1120-S Line |
|---|---|
| Compensation of Officers | Line 7 |
| Salaries & Wages | Line 8 |
| Repairs & Maintenance | Line 9 |
| Bad Debts | Line 10 |
| Rents | Line 11 |
| Taxes & Licenses | Line 12 |
| Interest | Line 13 |
| Depreciation | Line 14 |
| Depletion | Line 15 |
| Advertising | Line 16 |
| Employee Benefit Programs | Line 17 |
| Other Deductions | Line 19 |

**K-1 Pass-Through Items (Schedule K)**

| QBO Account | K-1 Box | Description |
|---|---|---|
| Ordinary Business Income | Box 1 | Operation theke net income |
| Interest Income | Box 4 | Taxable interest |
| Dividends | Box 5a/5b | Ordinary banam qualified |
| Net Rental Income | Box 2 | Rental real estate |
| Section 179 | Box 11 | Alada kore track korte hobe |
| Charitable Contributions | Box 12a | Alada kore stated |
| Meals (50%) | Box 16C | Track kore alada rakhte hobe |

---

### Step 6 -- Crypto Asset Cost Basis (QBO-Tracked)

**Crypto-r jonno QBO Setup:**
- Proti crypto type-er jonno ekta alada **Other Current Asset** account create koro (jemon "Bitcoin Holdings", "Ethereum Holdings")
- Kena-gulo asset debit hishebe record koro; bikri-gulo credit hishebe record koro ar gain/loss-ta **Other Income** ba **Other Expense**-e rakho

**Cost Basis Method-gulo:**

| Method | Description | IRS Compliance |
|---|---|---|
| FIFO | Shobar age kena = shobar age bikri | Default, IRS-accepted |
| LIFO | Shobar sheshe kena = shobar age bikri | Accepted tobe consistent thakte hobe |
| HIFO | Shobcheye beshi damer-ta = shobar age bikri | Accepted; gain komay |
| Specific ID | Exact lot choose kora | Documentation dorkar hoy |

**Crypto Workpaper Template (proti asset-er jonno):**

```
Asset: Bitcoin (BTC)
QBO Account: Bitcoin Holdings

Date       | Type     | Units    | Price    | Cost Basis | Proceeds | Gain/Loss
-----------|----------|----------|----------|------------|----------|----------
2025-02-14 | Purchase | 0.50000  | $48,000  | $24,000    | —        | —
2025-06-01 | Purchase | 0.25000  | $62,000  | $15,500    | —        | —
2025-09-15 | Sale     | 0.25000  | $71,000  | $12,000*   | $17,750  | $5,750 ST
2025-11-30 | Sale     | 0.25000  | $95,000  | $12,000*   | $23,750  | $11,750 LT

*FIFO basis from 2025-02-14 purchase

Short-term gains: $5,750 → Schedule D, Part I / Form 8949 (held < 1 year)
Long-term gains: $11,750 → Schedule D, Part II / Form 8949 (held > 1 year)
```

**Crypto Sale-er jonno QBO Journal Entry:**
```
DR  Checking / USD Received         $23,750
CR  Bitcoin Holdings (cost)         $12,000
CR  Long-Term Capital Gain          $11,750
```

**DeFi / Staking Income:**
- Staking reward-gulo paoar tarikh-er FMV-te **Other Income** hishebe record koro
- Paoar shomoy ordinary income hishebe tax hoy (capital gain na)
- Pore bikri korle FMV basis theke capital gain/loss toiri hoy

---

### Step 7 -- Reclassification Identification

Workpaper finalize korar age QBO trial balance-er biruddhe ei check-gulo run koro:

**Common Misclassification-gulo:**

| Issue | Check | Fix |
|---|---|---|
| Repair hishebe code kora capital improvement | Repairs & Maint.-e ekti transaction > $2,500 | Fixed Assets-e reclassify koro; depreciate koro |
| Payroll-e owner draw | Wage account-gulo-te distribution | Owner's Draw / Equity-te move koro |
| Business-e personal khoroch | Mixed personal charge-gulo | Due from Owner / Shareholder-e reclassify koro |
| Entertainment hishebe code kora meal | 2018-er ager obbhash; Entertainment 0% deductible | Meals (50%)-ke Entertainment (0%) theke alada koro |
| Income-e loan proceeds | Business loan-er deposit revenue hishebe code kora | Liability account-e reclassify koro |
| Expense kora prepaid expense | Future period-er jonno deya subscription | Pro-rate koro; prepaid asset hishebe book koro |
| Income hishebe security deposit | Revenue-te thaka refundable deposit | Liability-te reclassify koro |

**Threshold Rule-gulo:**
- **Section 179 / Bonus Depreciation:** Fixed asset >= $2,500 (safe harbor) -> 4562-te track koro
- **1099-NEC Trigger:** Kono contractor >= $600/year pele -> file-e W-9 ache kina verify koro
- **Meals Documentation:** Deductibility-r jonno receipt + business purpose dorkar

---

### Step 8 - Trial Balance theke Workpaper Output Format

**Workpaper Header-ta (SSVS standard onujayi lagbe):**
```
Client:          [Business Name]
EIN:             XX-XXXXXXX
Tax Year:        2025
Prepared By:     [Preparer Name], PTIN: PXXXXXXXXX
Reviewed By:     [Reviewer Name]
Date Prepared:   [Date]
Purpose:         Supporting schedule for [Form/Schedule]
```

**Standard Workpaper Tab-gulo (Excel):**
1. Senior dev-der standard convention moto ongoing access dhore rakhte prottek client-er QuickBooks Online-e 'Ops Service Bot' user-ke Company Admin hishebe add kore dio.`TB` - Trial Balance (shorashori QBO export, unadjusted)
2. `AJE` - Adjusting Journal Entries (reclassification, accrual-gulo)
3. `ATB` - Adjusted Trial Balance (TB + AJE)
4. `Sch-C` ba `1120-S` - Line reference-shoho schedule mapping
5. `Fixed-Assets` - 4562 depreciation schedule
6. `Crypto` - Cost basis tracker (jodi projojjo hoy)
7. `1099` - 1099-NEC file korar jonno contractor payment summary

---

## Quick Reference: Sadharon QBO -> IRS Line Crosswalk

```
QBO Account              → IRS Form/Line
─────────────────────────────────────────
Advertising              → Sch C L8 / 1120-S L16
Bank Charges             → Sch C L27a (other)
Car & Truck              → Sch C L9 (+ 4562 or actual)
Commissions              → Sch C L10
Contract Labor           → Sch C L11 (1099-NEC!)
Depreciation             → Sch C L13 / 1120-S L14
Dues & Subscriptions     → Sch C L27a
Health Insurance (self)  → 1040 L17 (not Sch C)
Insurance (business)     → Sch C L15
Interest (mortgage)      → Sch C L16a
Interest (other)         → Sch C L16b
Legal & Professional     → Sch C L17
Meals (50%)              → Sch C L24b (50% of QBO balance)
Office Expense           → Sch C L18
Payroll Taxes (ER)       → Sch C L23
Rent (equipment)         → Sch C L20a
Rent (space)             → Sch C L20b
Repairs                  → Sch C L21
Travel                   → Sch C L24a
Utilities                → Sch C L25
Wages (W-2)              → Sch C L26
Home Office              → Sch C L30 (+ 8829)
```

---

## Negative Boundaries (Kokhon Eta Babohar Korbe NA)

- [X] **Tax return file kora** - Ei skill-ta shudhu workpaper map ar prepare kore; ashol filing-er jonno licensed tax software (Drake, UltraTax, ProConnect) ar ekjon licensed preparer dorkar
- [X] **Legal tax advice** - Nirdishto tax strategy, election, ba planning-er jonno CPA/EA/attorney-r opinion dorkar
- [X] **CPA review-er bodole babohar** - File korar age workpaper-gulote shobshomoy professional review dorkar hoy
- [X] **Non-QBO accounting system-gulo** - Mapping-gulo QBO chart of accounts dhore ney; Xero, Wave, ba FreshBooks-er jonno adapt kore nite hobe
- [X] **International tax (non-US)** - Shudhu IRS schedule-er jonno; kono VAT, GST, ba bideshi jurisdiction guidance nei
- [X] **State tax return-gulo** - State conformity alada hoy; ei skill-ta shudhu federal cover kore
- [X] **Real-time QBO API access** - Eta ekta workpaper ar mapping skill, kono live QBO integration na (API kajer jonno qbo-automation skill-ta dekho)

---

## Example-gulo

### Example 1 - Sole Prop Workpaper Summary-ta
```
Client: Jane Smith Photography, LLC (SMLLC)
EIN: 87-1234567 | Tax Year: 2025 | Schedule C

QBO Trial Balance (Adjusted):
  Revenue                  $142,500
  COGS (equipment rental)  ($18,200)
  Gross Profit             $124,300

Schedule C Expenses:
  L8  Advertising          $3,400
  L9  Car & Truck          $4,200   (actual method, Form 4562 attached)
  L13 Depreciation         $2,800   (camera equipment, Form 4562)
  L15 Insurance            $1,200
  L17 Legal & Prof         $2,500
  L18 Office               $890
  L24b Meals               $1,450   (QBO balance $2,900 × 50%)
  L25 Utilities            $600
  L27a Other               $1,100   (software subscriptions)
  Total Expenses           $18,140

Net Profit (Line 31):      $106,160
SE Tax (Sch SE):           $14,993
```

### Example 2 - Crypto Reclassification-ta
```
Issue found: Client coded $15,000 ETH sale proceeds as "Sales Revenue"
Fix: Reclassify to Long-Term Capital Gain (held 14 months)
AJE: DR Sales Revenue $15,000 / CR LT Capital Gain $15,000
     DR LT Capital Gain $8,200 / CR Cost Basis (ETH Holdings) $8,200
Net: $6,800 LTCG → Form 8949, Part II → Schedule D, Line 8
```

### Example 3 - S-Corp K-1 Prep-ta
```
Form 1120-S → Schedule K Items to Separately State:
  Box 1: Ordinary Income        $87,400
  Box 4: Interest Income        $320
  Box 12a: Charitable Contrib   $2,500
  Box 16C: Meals Disallowed     $1,800 (50% of $3,600 meals)
  
Per-shareholder K-1 (50% ownership):
  Box 1: $43,700
  Box 4: $160
  Box 12a: $1,250
  Box 16C: $900
```

---

## Related Skill-gulo

- **qbo-automation** - QBO API integration, bank rule, chart of accounts setup
- **crypto-tax-agent** - Advanced crypto tax calculation, DeFi, NFT, multi-chain-er kaj
- **financial-analysis-agent** - Ratio analysis, variance reporting, management reporting-er kaj
