# Ward-Level Parcel Demand — Methodology & Sources (v2)

This is the agreed basis for parcel demand in the Tokyo CBD study
(Chiyoda / Chuo / Minato). It derives the number of parcels moving **into, out of,
and within** the three central wards, starting from the national courier total and
applying a chain of sourced ratios:

```
national (L0) → Tokyo-origin (L1) → stays-in-Tokyo (L2) → ward flows (L3/L4)
```

### What changed from the earlier version (and why)

The previous methodology had two flaws that inflated demand:

1. **No intra-Tokyo retention step.** It sent *all* Tokyo parcels to the wards, so
   ward demand silently included parcels bound for the rest of Japan. That is the
   over-count that made PT-based capacity unable to meet "demand." **Level 2 (`r`)
   now removes every Tokyo-origin parcel that leaves Tokyo.**
2. **GDP bridge + employment-only ward split.** National→Tokyo used Tokyo's 21% GDP
   share, and wards were weighted by employment only. v2 replaces GDP with a census
   **origin share (`α`)**, and weights wards with a **blended employment + population**
   measure (`β`), because parcels are sent/received by both businesses and households.

### Fiscal-year / vintage rule

- **Principal year = FY2025** for parcel *volumes* (L0), fully published.
- **Structural-ratio vintage = 2021** (11th 物流センサス) for `r`. Newest release with
  origin–destination detail; the 12th survey (2025) published only aggregate totals
  on 2026-11-30, detailed OD due ~spring 2027.
- Employment = 2021 経済センサス; population = 2023 住民基本台帳.
- The 5th 東京都市圏物資流動調査 (2013) is **retired** (too old); any Greater-Tokyo
  cross-check uses the 6th (2023–24) survey.

---

## Summary (headline numbers)

| Level | Flow | Joint 3-company /yr |
|---|---|---|
| L0 | National (truck, top-3) | 4,835,770,000 |
| L1 | Tokyo-origin (α = 16.55%, employee basis) | 800,500,000 |
| L2 | Stays in Tokyo (× r = 0.2374) | 190,040,000 |
| L4a | 3-ward → 23-ward (origin in 3 wards) | 26,011,000 |
| L4b | 23-ward → 3-ward (dest in 3 wards) | 26,011,000 |
| L4c | Within 3 wards only | 3,560,000 |

All per-level, per-company numbers (annual + daily) and the logic/sources are below.

---

## Level 0 — National parcels (truck, top-3 carriers)

**Logic.** Universe = the parcels carried by the three carriers we simulate
individually. Air freight is excluded (the simulation is road/PT-based); carriers we
do not model (Fukutsu, Seino, …) are excluded so the three company simulations sum
exactly to L0 with no residual. Shares are renormalized to the top-3 base.

**Numbers (FY2025 / 令和7年度, truck 宅配便).**

| Carrier | Service | Parcels/yr | Share |
|---|---|---|---|
| Yamato | 宅急便 | 2,383,260,000 | 49.28% |
| Sagawa | 飛脚宅配便 | 1,324,490,000 | 27.39% |
| JP Post | ゆうパック | 1,128,020,000 | 23.33% |
| **Total (L0)** | | **4,835,770,000** | 100% |

**Reference.**
- **Fiscal year: FY2025 (令和7年度).**
- MLIT「令和7年度 宅配便・メール便取扱実績について」, published 2025-11-13.
- Link: https://www.mlit.go.jp/report/press/jidosha04_hh_000341.html (release index;
  the FY2025 edition is the 2025-11-13 entry) — the FY2024 edition used for cross-check
  is at the same path dated 2025-08-27.
- Keywords: search the release/別紙 for **「宅配便」「トラック運送」「宅急便」
  「飛脚宅配便」「ゆうパック」「便名別」**. The truck figure is 50億6393万個 (all
  carriers); the three services above are the top-3 subtotal.

---

## Level 1 — Parcels originating in Tokyo (Tokyo → nationwide)

**Logic.** Replace the GDP bridge with a **parcel-origin share** `α` = Tokyo's share
of national business activity, because parcels ship from physical business locations.
We use the **employee basis**: Tokyo's share of national employees. Employees scale
with the volume of business activity (and thus outbound shipping) better than a raw
establishment count, which treats a one-person office and a large distribution centre
as equal.

```
α = 9,592,059 / 57,944,956 = 16.5537%   (employee basis, used)
```
(Alternative establishment basis = 628,239 / 5,156,063 = 12.18%, shown only as a lower
reference. "Establishment" 事業所 = one physical place of business, not the company.)

**Numbers** (`L1 = L0 × α`, α = 16.55%):

| Carrier | L1 /yr |
|---|---|
| Yamato | 394,500,000 |
| Sagawa | 219,300,000 |
| JP Post | 186,700,000 |
| **Total** | **800,500,000** |

(Lower-reference establishment basis α=12.18% would give 588,997,000 total.)

**References.**
- **Survey year: 2021 (令和3年経済センサス‐活動調査); results published 2023-06-27.**
- National totals: 令和3年経済センサス‐活動調査 産業横断的集計（確報）, 総務省・経産省.
  - Link (press/PDF r03_kakuho_yyk.pdf): https://www.meti.go.jp/statistics/tyo/census/r3result/pdf/r03_kakuho_yyk.pdf
  - Link (overview): https://www.stat.go.jp/data/e-census/2021/kekka/pdf/k_outline.pdf
  - Machine-readable table 9-2 (全国・都道府県・市区町村): https://www.e-stat.go.jp/stat-search/files?stat_infid=000040067886
  - Keywords: **「事業所数 5,156,063」「従業者数 57,944,956」「産業横断的集計」**.
- Tokyo totals: 令和3年経済センサス‐活動調査報告（産業横断的集計 東京都概況）, 東京都
  (survey 2021, 東京都 publication 2023-09-28).
  - Link: https://www.toukei.metro.tokyo.lg.jp/ecensus/kzsensuska/2021/ka21t10000.htm
  - Keywords: **「民営事業所 62万8239」「従業者 959万2059」**.

---

## Level 2 — Parcels staying inside Tokyo (都内発 → 都内着)

**Logic.** `r` = (Tokyo-origin parcels delivered inside Tokyo) ÷ (all Tokyo-origin
parcels). `L2 = L1 × r`. This strips out every Tokyo-origin parcel bound for the rest
of Japan — the fix for the earlier over-count.

`r` is read from the 2021 物流センサス 都道府県間流動表 (prefecture-to-prefecture OD),
**宅配便等混載 sheet** — the transport mode closest to courier parcels, rather than
all freight. From the Tokyo origin (発) row:

```
r = 東京発→東京着  ÷  東京発→全国合計
  = 18,698.4009 t  ÷  78,762.4848 t
  = 0.2374   (23.74%)
```

Sanity bounds (all consistent, measured from the same file):
- all-mode 合計: 416,332.86 / 720,054.47 = 0.578 (upper reference)
- all-truck 小計: 411,820.15 / 713,442.45 = 0.577
- Greater-Tokyo freight self-containment (6th 物資流動調査) ≈ 0.64 (ceiling)

The parcel-mode `r = 0.237` is far below the all-freight 0.578 — correct, because bulk
freight stays local more than parcels, which fan out nationwide. Using 0.578 would have
more than doubled the intra-Tokyo count.

**Caveat (state in paper).** Measured in tonnes, not parcel counts, and the 物流センサス
shipper base excludes retail/individual senders. So `r` is a parcel-relevant *proxy*,
used with the 0.237 base and 0.578 upper-sensitivity variant.

**Numbers** (`L2 = L1(α=16.55%) × 0.2374`):

| Carrier | L2 /yr | L2 /day (÷365) |
|---|---|---|
| Yamato | 93,660,000 | 256,602 |
| Sagawa | 52,050,000 | 142,606 |
| JP Post | 44,330,000 | 121,452 |
| **Total** | **190,040,000** | **520,660** |

**Reference.**
- **Survey year: 2021 (第11回全国貨物純流動調査 / 物流センサス); tables published 2023-03-31.**
- 第11回全国貨物純流動調査 (V) 都道府県間流動表-その2（代表輸送機関別流動量）, 表番号 5-1-1.
- **In this repo: `docs/1. EStat Inter Prefecture Flow FY2021.xlsx`** (download the FY2021
  table — NOT the FY2015 one with the same table number).
- Link (e-Stat, (V) 都道府県間流動表-その2, filter 調査年 **2021年**):
  https://www.e-stat.go.jp/stat-search/files?toukei=00600620&tstat=000001103136&tclass1=000001103142
- Link (MLIT download hub): https://www.mlit.go.jp/sogoseisaku/transport/sosei_transport_fr_000074.html
- Keywords to re-verify: open sheet **「宅配便等混載」**, row **「発都道府県：東京都」**,
  column **「東京都」(着) = 18,698.4009**, column **「合計」= 78,762.4848**.
  (The **「合計」sheet** gives the all-mode 416,332.86 / 720,054.47.)

---

## Level 3 — Ward allocation weight (blended employment + population)

**Logic.** Each ward's weight blends its business driver (employment) and household
driver (population), because 宅配便 is sent/received by both:

```
w_i = β · (employees_i / employees_23ward) + (1 − β) · (population_i / population_23ward)
```
β = business share of parcel endpoints (0 ≤ β ≤ 1); β=1 → employment-only, β=0 →
population-only.

### How β was determined (AOV-anchored calculation)

No Japanese statistic publishes the 宅配便 business-vs-household **count** split
directly (checked: 物流センサス has no household dimension; METI EC is value-only;
carrier IR and academic/think-tank sources give no count split). So β is derived from
two hard anchors plus one sourced industry benchmark, deliberately **avoiding the
EC-yen trap** (BtoB-EC ¥514兆 is mostly non-parcel bulk/EDI/digital and is never used).

The logic: a parcel counts as a **business endpoint only if it is B2B**. A B2C parcel
has a business origin but a **household endpoint**, and C2C is household on both ends.
So `β = B2B share = 1 − c`, where `c` = consumer (B2C + C2C) share of all parcels.

**Step 1 — Consumer EC value (hard anchor, METI FY2024):**
```
consumer EC = BtoC物販 + CtoC = ¥15.2194兆 + ¥2.5269兆 = ¥17.7463兆
```
(The C2C share within this block is 2.5269 / 17.7463 = 14.2%.)

**Step 2 — Convert value to parcel count using an average order value (AOV):**
```
AOV = ¥5,000   (Amazon Japan AOV range ¥5,000–¥9,000; lowest value chosen)
consumer parcels = ¥17.7463兆 ÷ ¥5,000 = 3.549 billion
```
Each consumer EC order ≈ one parcel; using an AOV matched to physical-goods
marketplaces avoids the inflated blended-category AOV (e.g. CEIC's all-category
US$71.95 ≈ ¥11,000, which wrongly includes non-parcel travel/tickets/finance).

**Step 3 — Consumer share of all parcels (`c`) and β:**
```
total truck parcels (MLIT FY2025, top-3) = 4.836 billion
c = 3.549B ÷ 4.836B = 0.734
β = 1 − c = 0.266   (≈ 0.27)
```
Sanity: consumer parcels are 73% of the total (≤100% ✓), and β ≈ 0.27 is consistent
with the independent signals that parcels are consumer-dominated (home-delivery
re-delivery problem; EC-driven growth; 33% of logistics facilities doing 個人宅
delivery in the 6th 物資流動調査).

**β = 0.266 (≈ 0.27).** Choosing the **lowest** AOV (¥5,000) gives the **highest**
consumer count and therefore the **lowest** β (most consumer-weighted); using the top
of the range (¥9,000) would give c ≈ 0.41, β ≈ 0.59 — so report β as AOV-sensitive.
**Caveat:** the AOV is an industry/agency benchmark (launovajapan.com), not a
government statistic; the two anchors (EC value, parcel total) are official.

### Ward figures

Employment — 令和3年経済センサス (区市町村別):

| Ward | Employees (2021) | Share of 23 wards |
|---|---|---|
| Chiyoda 千代田 | 1,199,113 | 14.28% |
| Chuo 中央 | 782,742 | 9.32% |
| Minato 港 | 1,134,499 | 13.51% |
| 3-ward total | 3,116,354 | **37.12%** |
| 23-ward total | 8,394,519 | 100% |

Population — 住民基本台帳 (令和5年1月1日):

| Ward | Population (2023) | Share of 23 wards |
|---|---|---|
| Chiyoda | 67,200 | 0.70% |
| Chuo | 174,000 | 1.80% |
| Minato | 260,000 | 2.69% |
| 3-ward total | 501,200 | **5.19%** |
| 23-ward total | 9,650,000 | 100% |

**Blended 3-ward weight (β = 0.266):**
```
w3 = 0.266 × 0.3712 + 0.734 × 0.0519 = 0.1369  (13.69%)
```
Sits between the office-only (37.12%) and resident-only (5.19%) extremes — the point of
using both drivers.

**References.**
- β anchor 1 — consumer EC value: METI 令和6年度 電子商取引に関する市場調査
  (**data year: 2024 / 令和6年度; published 2025-08-26**).
  - Link (press): https://www.meti.go.jp/press/2025/08/20250826005/20250826005.html
  - Link (report PDF): https://www.meti.go.jp/policy/it_policy/statistics/outlook/250826_houkokusho.pdf
  - Keywords: **「BtoC-EC 物販系 15兆2,194億」「CtoC-EC 2兆5,269億」** (do NOT use BtoB-EC
    514兆4,069億 in the count ratio — value only, non-parcel).
- β anchor 2 — total parcels: MLIT 令和7年度 宅配便・メール便取扱実績 (**FY2025**) — same
  source as Level 0 (4.836B top-3 truck). Link:
  https://www.mlit.go.jp/report/press/jidosha04_hh_000341.html
- β input 3 — average order value (AOV = ¥5,000, lowest of ¥5,000–¥9,000 Amazon Japan
  range): LAUNOVA Japan, "Rakuten vs Amazon Japan" (**industry/agency benchmark, NOT a
  government statistic**). Link: https://launovajapan.com/en/blog/rakuten-vs-amazon-japan/
  Keywords: **「Amazon Japan ... average order value ¥5,000–¥9,000」**.
- β corroboration (direction only, consumer-dominant): MLIT 宅配便の再配達率サンプル調査
  (FY2025, ~8.3–8.4%) https://www.mlit.go.jp/seisakutokatsu/freight/re_delivery_research.html ;
  第6回 東京都市圏物資流動調査 中間報告 (2023–24, 33% facilities do 個人宅 delivery)
  https://www.metro.tokyo.lg.jp/information/press/2025/10/2025102404 .
- Ward employment: 令和3年経済センサス‐活動調査 (区市町村別) (**survey year: 2021**).
  - Link (e-Stat): https://www.e-stat.go.jp/stat-search/files?tstat=000001145590
  - Link (港区 confirm, 41,220事業所 / 1,134,499人): https://www.city.minato.tokyo.jp/toukeichousa/kuse/toke/jigyosho/r3jugyosha.html
  - Keywords: **「千代田区 従業者数」「中央区」「港区」**.
- Ward population: 住民基本台帳による東京都の世帯と人口 (**data date: 令和5年1月1日 / 2023-01-01**).
  - Link: https://www.toukei.metro.tokyo.lg.jp/juukiy/2023/jy23000001.htm
  - Keywords: **「区市町村別人口」「千代田区」「中央区」「港区」**.

---

## Level 4 — The three study flows

**Logic.** From the Level-2 intra-Tokyo total `P2` and the blended ward weight `w3`:

1. **3-ward → 23-ward (origin in 3 wards):** `P2 × w3`
2. **23-ward → 3-ward (destination in 3 wards):** `P2 × w3`
3. **Within 3 wards only (都心3区内々):** `P2 × w3 × w3` (gravity/independence
   approximation).

Per-carrier uses the same `w3` (uniform carrier-mix assumption — no ward×carrier data
exists).

**Open improvement (the "to-do" for the within-3-ward flow).** Flow 3 currently uses a
gravity/independence approximation (`w3 × w3`). It can be replaced with a *measured*
number if the **中央区・港区・千代田区 self-cells** are extracted from the
**東京都市圏物資流動調査 区市町村間OD表** — i.e. open the ward-to-ward OD matrix and read
the three diagonal/among-3-ward cells directly. That is the single data pull that would
turn Flow 3 from an estimate into a measured value.
- **Source: 第6回 東京都市圏物資流動調査 区市町村間OD表 (survey year 2023–24 / 令和5–6年度).**
- Link (data portal): https://www.tokyo-pt.jp/data
- Link (e-Stat 東京都市圏物資流動調査): https://www.e-stat.go.jp/stat-search?page=1&survey=1&toukei=00600520
- Keywords: **「区市町村間」「OD」「発着」「中央区」「港区」「千代田区」**.

**Numbers** (α = 16.55% employee basis, r = 0.2374, β = 0.266, w3 = 13.69%):

| Carrier | P2 (L2) /yr | 3→23 /yr | 23→3 /yr | within-3 /yr |
|---|---|---|---|---|
| Yamato | 93,660,000 | 12,819,000 | 12,819,000 | 1,755,000 |
| Sagawa | 52,050,000 | 7,124,000 | 7,124,000 | 975,000 |
| JP Post | 44,330,000 | 6,068,000 | 6,068,000 | 830,000 |
| **Total** | **190,040,000** | **26,011,000** | **26,011,000** | **3,560,000** |

**Daily** (÷365):

| Carrier | P2 /day | 3→23 /day | 23→3 /day | within-3 /day |
|---|---|---|---|---|
| Yamato | 256,602 | 35,121 | 35,121 | 4,807 |
| Sagawa | 142,606 | 19,519 | 19,519 | 2,672 |
| JP Post | 121,452 | 16,623 | 16,623 | 2,275 |
| **Total** | **520,660** | **71,263** | **71,263** | **9,754** |

---

## What is hard data vs parameter

| Quantity | Status | Source |
|---|---|---|
| L0 per-carrier counts | Hard data | MLIT FY2025 |
| `α` = 16.55% (Tokyo origin share, employee basis) | Hard data | 2021 経済センサス |
| **`r` = 0.2374** | **Measured** | 2021 物流センサス, `docs/1. EStat ... FY2021.xlsx`, 宅配便等混載 |
| Ward employment & population | Hard data | 2021 経済センサス; 2023 住基 |
| **β = 0.266** | AOV-anchored calc (2 official anchors + 1 industry AOV) | METI EC value + MLIT parcel total + LAUNOVA AOV ¥5,000 |

`r` is measured from the attached Excel. β is computed as `1 − c`, where c = consumer
parcel share = (consumer EC value ÷ AOV) ÷ total parcels. The two value/count anchors
are official (METI, MLIT); the AOV (¥5,000) is a sourced industry benchmark, so β is
AOV-sensitive — ¥5,000 gives β≈0.27 (consumer-heavy end), ¥9,000 gives β≈0.59. No public
source gives the parcel endpoint split directly.

---

## TODO — Sensitivity analysis (run AFTER the principal calculation is finalized)

The principal numbers above use a single point value for each **generated/assumed
ratio**. The hard-data inputs (L0 counts, α employee census, ward employment/population)
do **not** need sensitivity testing. The three ratios below are derived or assumed and
should each be swept once the principal calculation is locked, to show the result range
and identify which ratio the conclusions are most sensitive to.

### 1. β — business-endpoint share (highest-leverage parameter)
Driven entirely by the assumed AOV. This is the single most influential assumption in
the chain. Sweep the Amazon Japan AOV range (¥5,000–¥9,000):

| AOV | c (consumer share) | β | w3 (3-ward weight) |
|---|---|---|---|
| ¥5,000 (principal) | 0.734 | 0.266 | 13.69% |
| ¥7,000 | 0.524 | 0.476 | 20.38% |
| ¥9,000 | 0.408 | 0.592 | 24.10% |

→ Re-run Level 4 flows at each row; report the within-3-ward flow as a range.

### 2. r — intra-Tokyo retention (freight-proxy uncertainty)
Measured, but it is a tonnage proxy for parcels. Sweep the three measured variants from
the same 物流センサス file:

| r | basis |
|---|---|
| 0.2374 (principal) | 宅配便等混載 (parcel mode) |
| 0.5772 | all-truck 小計 |
| 0.5782 | all-mode 合計 |

→ Shows how much L2 (and everything below) moves if the parcel-mode proxy is replaced
by a broader freight basis. (Upper bound: 0.64, 6th 物資流動調査.)

### 3. α — Tokyo origin share (basis choice)
| α | basis |
|---|---|
| 16.55% (principal) | employee share |
| 12.18% | establishment share (lower reference) |

→ Scales L1 and everything below linearly.

### Also to do later (replaces an approximation with measured data)
- **Within-3-ward flow (Level 4, Flow 3):** currently `P2 × w3 × w3` (gravity
  approximation). Replace with the measured 中央区・港区・千代田区 self-cells from the
  第6回 東京都市圏物資流動調査 区市町村間OD表 when extracted (see Level 4 source note).

**Reminder:** do these sweeps only after the principal L0→L4 figures are confirmed, so
the baseline is fixed before varying parameters.
