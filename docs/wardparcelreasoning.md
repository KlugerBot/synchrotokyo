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
| L4a | 3-ward → 23-ward (origin in 3 wards) | 29,288,000 |
| L4b | 23-ward → 3-ward (dest in 3 wards) | 29,288,000 |
| L4c | Within 3 wards only | 4,514,000 |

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

### How β was determined (triangulation argument)

No single Japanese statistic publishes the 宅配便 business-vs-household **count** split,
so β is triangulated from three independent government signals, deliberately **avoiding
the EC-yen trap** (BtoB-EC ¥514兆 is mostly non-parcel bulk/EDI/digital — it must not
enter a count ratio).

1. **Consumer-EC composition (METI FY2024).** Within parcel-generating consumer EC:
   `CtoC / (BtoC物販 + CtoC) = 2.53兆 / (15.22兆 + 2.53兆) = 14.3%`.
   For consumer goods, value≈count (small, ~one-parcel orders; no bulk distortion), so
   this split is a fair proxy for the consumer slice. Crucially, B2C parcels have a
   **household endpoint** despite a business origin, so only true B2B counts on the
   business-endpoint side.
2. **Re-delivery statistics (MLIT).** Re-delivery (~8–11%) is measured precisely
   because parcels go to *homes*; a business-heavy network would not have a re-delivery
   problem. Its scale shows home delivery dominates.
3. **6th 東京都市圏物資流動調査 (2023–24).** 33% of logistics facilities handle
   individual-home (個人宅) delivery — an independent signal that consumer delivery is a
   large structural block.

These converge on **consumer-bound parcels ≈ 65–70%** of 宅配便 (the logistics-literature
consensus, here corroborated rather than asserted). Therefore:
```
β = business-endpoint share = 1 − consumer share ≈ 0.30 – 0.35
```
**β = 0.32 (central), sensitivity band 0.30–0.35.** Stated honestly as a *triangulated
estimate*, not a directly measured count.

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

**Blended 3-ward weight (β = 0.32):**
```
w3 = 0.32 × 0.3712 + 0.68 × 0.0519 = 0.1541  (15.41%)
```
Sits between the office-only (37.12%) and resident-only (5.19%) extremes — the point of
using both drivers.

**References.**
- β corroboration (values only, not the ratio): METI 令和6年度 電子商取引に関する市場調査
  (**data year: 2024 / 令和6年度; published 2025-08-26**).
  - Link (press): https://www.meti.go.jp/press/2025/08/20250826005/20250826005.html
  - Link (report PDF): https://www.meti.go.jp/policy/it_policy/statistics/outlook/250826_houkokusho.pdf
  - Keywords: **「BtoC-EC 物販系 15兆2,194億」「CtoC-EC 2兆5,269億」「BtoB-EC 514兆4,069億」**.
- Re-delivery: MLIT 宅配便の再配達率サンプル調査 (**latest sample: FY2025 / 令和7年, ~8.3–8.4%**).
  - Link: https://www.mlit.go.jp/seisakutokatsu/freight/re_delivery_research.html
  - Keywords: **「再配達率 約8%」**.
- 33% facility share: 第6回 東京都市圏物資流動調査 中間報告 (**survey 2023–24 / 令和5–6年度;
  interim published 2025-10-24**).
  - Link: https://www.metro.tokyo.lg.jp/information/press/2025/10/2025102404
  - Keywords: **「個人宅」「配送」「物流施設」「33%」**.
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

**Numbers** (α = 16.55% employee basis, r = 0.2374, β = 0.32, w3 = 15.41%):

| Carrier | P2 (L2) /yr | 3→23 /yr | 23→3 /yr | within-3 /yr |
|---|---|---|---|---|
| Yamato | 93,660,000 | 14,434,000 | 14,434,000 | 2,224,000 |
| Sagawa | 52,050,000 | 8,022,000 | 8,022,000 | 1,236,000 |
| JP Post | 44,330,000 | 6,832,000 | 6,832,000 | 1,053,000 |
| **Total** | **190,040,000** | **29,288,000** | **29,288,000** | **4,514,000** |

**Daily** (÷365):

| Carrier | P2 /day | 3→23 /day | 23→3 /day | within-3 /day |
|---|---|---|---|---|
| Yamato | 256,602 | 39,546 | 39,546 | 6,095 |
| Sagawa | 142,606 | 21,977 | 21,977 | 3,387 |
| JP Post | 121,452 | 18,717 | 18,717 | 2,885 |
| **Total** | **520,660** | **80,241** | **80,241** | **12,366** |

---

## What is hard data vs parameter

| Quantity | Status | Source |
|---|---|---|
| L0 per-carrier counts | Hard data | MLIT FY2025 |
| `α` = 16.55% (Tokyo origin share, employee basis) | Hard data | 2021 経済センサス |
| **`r` = 0.2374** | **Measured** | 2021 物流センサス, `docs/1. EStat ... FY2021.xlsx`, 宅配便等混載 |
| Ward employment & population | Hard data | 2021 経済センサス; 2023 住基 |
| **β = 0.32 (0.30–0.35)** | Triangulated estimate | METI EC + MLIT re-delivery + 6th 物資流動調査 |

`r` is now measured from the attached Excel. β remains a bounded triangulated estimate
because no public source gives a count-based business-vs-household parcel split; it is
run as a sensitivity band (0.30–0.35) so no conclusion depends on the point value.
