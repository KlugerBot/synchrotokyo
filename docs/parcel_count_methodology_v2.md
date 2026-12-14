# Parcel Count Methodology v2 — National → 3-Ward (Level 0 → Level 4)

This supersedes `wardparcelreasoning.md`. It fixes two problems in the v1
methodology:

1. **v1 had no intra-Tokyo retention step.** It allocated *all* Tokyo parcels to
   wards, so the ward numbers silently included parcels bound for the rest of
   Japan. That is the over-counting that made PT-based capacity unable to meet
   "demand" — the demand was inflated. v2 adds **Level 2 (`r`)** to strip out
   every Tokyo-origin parcel that leaves Tokyo.
2. **v1 bridged national→Tokyo with GDP share (21%) and allocated wards by
   employment only.** v2 replaces GDP with an establishment/employment origin
   share (`α`), and allocates wards with a **blended employment + population
   weight** (`β`), because parcels are sent/received by both businesses and
   households.

Every ratio below is either hard published data or a *sourced, bounded*
parameter. Where a value is a parameter, the method to measure it and the exact
source table are named, and it is run as a sensitivity band rather than a single
guess.

---

## Fiscal-year / vintage rule

- **Principal year = FY2025** for parcel *volumes* (Level 0), which is the spine
  of the simulation and is fully published.
- **Structural-ratio vintage = 2021 (11th 物流センサス)** for the flow ratios
  `r` and β. This is the newest release that contains origin–destination and
  consignee detail. The 12th survey (2025) published only aggregate totals on
  2026-11-30; its detailed OD/consignee tables are due ~spring 2027, at which
  point `r` and β are re-estimated from it and both move together (uniformity
  preserved).
- The **5th 東京都市圏物資流動調査 (2013) is retired** — too old. Any
  Greater-Tokyo cross-check uses the **6th (2023–24)** survey instead.

Rationale: volumes and structural ratios live in different layers; each layer is
internally uniform, and the one unavoidable cross-layer vintage gap (FY2025
volumes vs 2021 ratios) is stated explicitly, not hidden.

---

## Level 0 — National parcels (truck, top-3 carriers)

Universe = the parcels carried by the three carriers we simulate individually
(Yamato, Sagawa, JP Post). Air freight is excluded because the simulation is
road/PT-based; non-modeled carriers (Fukutsu, Seino, …) are excluded so the sum
of the three simulations equals the Level-0 total with no residual.

FY2025 (令和7年度, MLIT, published 2025-11-13), **truck 宅配便**:

| Carrier | Service | Parcels/yr | Share of top-3 base |
|---|---|---|---|
| Yamato | 宅急便 | 2,383,260,000 | 49.28% |
| Sagawa | 飛脚宅配便 | 1,324,490,000 | 27.39% |
| JP Post | ゆうパック | 1,128,020,000 | 23.33% |
| **Top-3 total (Level 0)** | | **4,835,770,000** | 100% |

Note the shares are renormalized to the top-3 base (4,835.77M), not the
all-carrier truck total (5,063.93M). Justification: hard published counts.

Reference: MLIT「令和7年度 宅配便・メール便取扱実績について」(2025-11-13),
reported figures via LOGISTICS TODAY (https://www.logi-today.com/1022188).

---

## Level 1 — Parcels originating in Tokyo (Tokyo → nationwide)

Replace the GDP bridge with a **parcel-origin share** `α`. Parcels ship from
physical business locations, so Tokyo's share of national business activity is
the anchor.

Exact figures from 令和3年経済センサス‐活動調査 (産業横断的集計, 確報,
2023-06-27):

- National establishments (民営): **5,156,063**
- National employees (従業者数): **57,944,956**
- Tokyo establishments: **628,239**  → `α_estab = 628,239 / 5,156,063 = 12.18%`
- Tokyo employees: **9,592,059**     → `α_emp   = 9,592,059 / 57,944,956 = 16.55%`

`α` basis choice:
- `α_estab = 12.18%` (establishment count) — preferred, because it is not
  inflated by large HQ office towers that hold many employees but generate
  relatively few outbound parcels.
- `α_emp = 16.55%` (employee count) — upper variant.
- Honest uncertainty band at this step: **12.18% – 16.55%**.

Level 1 (per carrier, using `α` band on the Level-0 counts):

| Carrier | L1 at α=12.18% | L1 at α=16.55% |
|---|---|---|
| Yamato | 290,281,000/yr | 394,429,000/yr |
| Sagawa | 161,323,000/yr | 219,203,000/yr |
| JP Post | 137,393,000/yr | 186,687,000/yr |
| **Total** | **588,997,000/yr** | **800,320,000/yr** |

Justification: hard census counts; only the choice of basis is a (stated)
modeling decision.

References:
- National totals: 令和3年経済センサス‐活動調査 産業横断的集計（確報）, 総務省・経産省,
  2023-06-27 — https://www.meti.go.jp/statistics/tyo/census/r3result/pdf/r03_kakuho_yyk.pdf ;
  overview https://www.stat.go.jp/data/e-census/2021/kekka/pdf/k_outline.pdf ;
  machine-readable table 9-2 https://www.e-stat.go.jp/stat-search/files?stat_infid=000040067886
- Tokyo totals: 令和3年経済センサス‐活動調査報告（産業横断的集計 東京都概況）, 東京都 —
  https://www.toukei.metro.tokyo.lg.jp/ecensus/kzsensuska/2021/ka21t10000.htm

*"Establishment" (事業所) = one physical place of business (one office/shop/
factory/warehouse), not the company. A company with 10 branches = 10 事業所.*

---

## Level 2 — Tokyo-origin parcels staying inside Tokyo (都内発 → 都内着)

`r` = (Tokyo-origin parcels delivered inside Tokyo) ÷ (all Tokyo-origin parcels).
**Level 2 = Level 1 × r.** This removes every Tokyo-origin parcel bound for the
rest of Japan — the fix for the v1 over-counting.

### Method A (primary, measured) — 2021 物流センサス 都道府県間流動表

The survey publishes a 47×47 origin–destination matrix (rows = 発 origin
prefecture, columns = 着 destination prefecture). In the **Tokyo (東京) row**:

```
r = (東京発 → 東京着, diagonal cell) ÷ (東京発 → 全国計, row total)
```

Logic: the diagonal cell is freight that originates and stays in Tokyo; the row
total is all Tokyo-origin freight; their ratio is the intra-Tokyo retention rate.

Caveat (must be stated): the 物流センサス measures freight *tonnage* from
mining/manufacturing/wholesale/warehousing, not courier parcels. So this is
`r_freight`, used as a proxy for `r_parcel`. Report it as such.

### Bound (sanity) — 6th 東京都市圏物資流動調査 (2023–24)

Greater-Tokyo (5-prefecture: 東京・神奈川・埼玉・千葉・茨城南部) self-containment
≈ **0.64** by weight. Because the target area (Tokyo Prefecture / 23 wards) is
smaller than the 5-prefecture region, `r ≤ 0.64`. This is a ceiling, not the
point value. (The 2013 5th-survey figure is NOT used.)

### Triangulation (qualitative) — carrier same-prefecture pricing

Yamato introduced a 同一都道府県内運賃 and a discounted 都内発→都内着 product
(late 2025). Carriers build dedicated same-prefecture tariffs only for
high-volume OD bands → `r` is non-trivial (not ~0.03).

### How the number is justified

Report `r = r_freight(Tokyo)` from Method A as the base case, bounded above by
0.64, and run the simulation at `r_low / r_base / r_high` as a sensitivity band.
Direction of the freight→parcel adjustment: parcels are shorter-haul and more
consumer-local than bulk freight, so parcel `r` is plausibly ≥ freight `r`.

> **Value pending data extraction.** The exact `r` comes from the e-Stat Excel
> (都道府県間流動表) once attached. Until then `r` is defined, bounded (0 < r ≤
> 0.64), and parameterized — not asserted.

References:
- 第11回全国貨物純流動調査 (2021) 都道府県間流動表 — MLIT
  https://www.mlit.go.jp/sogoseisaku/transport/sosei_transport_fr_000074.html ;
  e-Stat https://www.e-stat.go.jp/statistics/00600620
- Scope (freight, not parcels): https://www.mlit.go.jp/statistics/details/t-other-2_tk_000197.html
- Bound, 6th 東京都市圏物資流動調査 (2023–24): https://www.metro.tokyo.lg.jp/information/press/2025/10/2025102404

---

## Level 3 — Ward allocation weight (blended employment + population)

Each ward's weight blends its business driver (employment) and household driver
(population), because parcels are sent/received by both:

```
w_i = β · (employees_i / employees_23ward) + (1 − β) · (population_i / population_23ward)
```

- β = business share of parcel endpoints (0 ≤ β ≤ 1).
- β = 1 → employment-only (v1 behavior); β = 0 → population-only.

### How β is determined — 2021 物流センサス 3日間調査, 荷受人業種

The 3-day shipment survey records the **consignee industry (荷受人業種)** for each
shipment. Count business receivers vs individual/household receivers:

```
β = (shipments to business consignees) ÷ (total shipments)
```

This is a **parcel-count** split (the correct basis for β), read from data.

Do **NOT** compute β from EC sales value. METI's EC survey reports BtoB-EC
¥465.2T vs BtoC-EC ¥24.8T (2023) — but that is *money*: most B2B value is
bulk/pallet/digital transactions that never become a 宅配便 parcel. Yen-share
would give β ≈ 0.95, which is wrong for parcel counts. The EC survey is used only
to **corroborate** that households are a large, growing endpoint block (β well
below 1), never to set β.

### Ward figures (for the weight)

Employment — 令和3年経済センサス‐活動調査 (区市町村別):

| Ward | Employees (2021) |
|---|---|
| Chiyoda (千代田) | 1,199,113 |
| Chuo (中央) | 782,742 |
| Minato (港) | 1,134,499 |
| 3-ward total | 3,116,354 |
| 23-ward total | 8,394,519 |

→ 3-ward **employment share** = 3,116,354 / 8,394,519 = **37.12%**

Population — 住民基本台帳 (令和5年1月1日, 区市町村別):

| Ward | Population (2023) |
|---|---|
| Chiyoda | ~67,200 |
| Chuo | ~174,000 |
| Minato | ~260,000 |
| 3-ward total | ~501,200 |
| 23-ward total | ~9,650,000 |

→ 3-ward **population share** = 501,200 / 9,650,000 = **5.19%**

Blended 3-ward weight (example β = 0.5):
`w_3ward = 0.5 × 0.3712 + 0.5 × 0.0519 = 0.2116` → **~21.2%**

The blend sits between the office-only (37%) and resident-only (5%) extremes —
exactly the point of using both drivers. β itself comes from the consignee split
above; 0.5 here is illustrative only.

References:
- β source: 第11回全国貨物純流動調査 (2021) 3日間調査 荷受人業種別 —
  https://www.mlit.go.jp/sogoseisaku/transport/sosei_transport_fr_000074.html ;
  field confirmation https://www.mlit.go.jp/statistics/details/t-other-2_tk_000197.html
- β corroboration (not for yen ratio): METI 令和5年度 電子商取引に関する市場調査 —
  https://www.meti.go.jp/policy/it_policy/statistics/outlook/R5tyousahoukokusho.pdf
- Ward employment: 令和3年経済センサス (区市町村別), e-Stat
  https://www.e-stat.go.jp/stat-search/files?tstat=000001145590 ; Minato confirm
  https://www.city.minato.tokyo.jp/toukeichousa/kuse/toke/jigyosho/r3jugyosha.html
- Ward population: 住民基本台帳による東京都の世帯と人口 令和5年 —
  https://www.toukei.metro.tokyo.lg.jp/juukiy/2023/jy23000001.htm

---

## Level 4 — The three study flows

Using the Level-2 intra-Tokyo total `P2` (= Level 1 × r) and ward weights `w_i`:

Let `w3` = 3-ward blended weight (origin-side and destination-side; use one β
unless data shows sender vs receiver business-shares differ).

1. **3-ward → 23-ward (origin in 3 wards):** `P2 × w3_origin`
2. **23-ward → 3-ward (destination in 3 wards):** `P2 × w3_dest`
3. **Within 3 wards only (都心3区内々):** `P2 × w3_origin × w3_dest`
   (gravity/independence approximation; replace with the 物資流動調査 区市町村 OD
   self-cells when available).

Each flow is also split per carrier using the Level-0 shares (49.28 / 27.39 /
23.33%), under the stated uniform-carrier-mix assumption (no ward×carrier data
exists).

> **Values pending `r` and β.** Level 4 produces numbers only after `r`
> (Level 2) and β (Level 3) are measured from the two 2021 物流センサス Excel
> tables. The chain, bounds, and sources above are fixed; only the two scalars
> remain to be read from data.

---

## What is justified vs what is parameterized

| Quantity | Status | Source |
|---|---|---|
| Level 0 per-carrier counts | Hard data | MLIT FY2025 |
| `α` (Tokyo origin share) | Hard data; basis is a stated choice (12.18–16.55%) | 2021 経済センサス |
| Ward employment & population | Hard data | 2021 経済センサス; 2023 住基 |
| 0.64 upper bound on `r` | Hard data (freight, bound only) | 6th 物資流動調査 |
| `r` (intra-Tokyo retention) | Parameter; method + table fixed, value pending | 2021 物流センサス 都道府県間流動表 |
| β (business endpoint share) | Parameter; method + table fixed, value pending | 2021 物流センサス 荷受人業種 |

Two Excel extractions turn the last two rows from "method defined" into
"number computed": the 2021 都道府県間流動表 (for `r`) and the 2021 3日間調査
荷受人業種別 table (for β).
