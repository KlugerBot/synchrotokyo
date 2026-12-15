# Tokyo CBD Parcel Delivery Study — Demand Basis, Network Rules & Remediation Plan

> Working basis for the Tokyo CBD parcel-delivery simulation (study wards:
> Chiyoda 千代田区, Chuo 中央区, Minato 港区). Part A documents how parcel demand is
> derived. Part B lists the remediation work in execution order. Part C states how
> the parcel network operates (the crowdshipping rules the code follows). Part D
> lists the assumptions that still need a source or a sensitivity run.

> **Current demand basis (December 2026).** The model carries only parcels with both
> ends inside the three wards: **9,754 parcels/day** (Yamato 4,807 / Sagawa 2,672 /
> JP Post 2,275), from `wardparcelreasoning.md` v2, Level 4, flow 3 ("within 3 wards
> only"). P-pre writes the OD file at this total, so Step 3 scales every carrier by
> 1.0. The 1,001,935/day figure in Part A is the earlier all-flows three-ward total
> and is kept for reference only. PT targets on the current basis: **10 % = 976,
> 15 % = 1,464, 20 % = 1,951 parcels/day** (S3/S4, S5/S6, S7/S8).

---

## Part A — Parcel Demand Methodology (earlier all-flows basis, superseded by v2)

Daily parcel demand for the three study wards is derived from national carrier
totals through a two-stage bridge: **national → Tokyo → ward**.

- **National → Tokyo bridge:** Tokyo's **21.0%** share of national GDP
  (都内総生産 対全国比, FY2023).
- **Tokyo → ward allocation:** each ward's share of **Tokyo workplace employment**
  (Economic Census / e-Stat).
- **Result:** three-ward total ≈ **1,001,935 parcels/day** (≈ 365.7 million/year).

### Step 1 — National parcels (MLIT)
| Carrier | Parcels/year |
|---|---|
| Yamato | 2,323,750,000 |
| Sagawa | 1,271,554,000 |
| JP Post | 1,095,659,000 |

### Step 2 — National → Tokyo (× 21.0%) → daily (÷ 365)
Tokyo bridge = **21.0%**, Tokyo's share of national GDP (都内総生産（名目）¥125兆,
対全国比 21.0%, FY2023 / 令和5年度).

| Carrier | Tokyo / year | Tokyo / day |
|---|---|---|
| Yamato | 487,987,500 | 1,336,952 |
| Sagawa | 267,026,340 | 731,579 |
| JP Post | 230,088,390 | 630,379 |
| **Total** | | **2,698,910 / day** |

### Step 3 — Three-ward share of Tokyo workplace employment (e-Stat 2024)
Denominator = sum of all 23 special wards = **8,394,519** employees (ward shares
total 100% by construction).

| Ward | Employees (2024) | Share of Tokyo |
|---|---|---|
| Chiyoda | 1,199,113 | 14.2845% |
| Chuo | 782,742 | 9.3244% |
| Minato | 1,134,499 | 13.5148% |
| **3-ward combined** | 3,116,354 | **37.1237%** |

### Step 4 — Three-ward daily parcels
Tokyo daily total allocated to each ward in proportion to its share of Tokyo
workplace employment. Assumption: parcel volume follows workplace location
(appropriate for a business-core study area).

**4a — Ward share:** `ward_share = ward employees ÷ 8,394,519`

**4b — Ward total:** `ward_total = 2,698,910 × ward_share`
- Chiyoda: **385,525 / day** · Chuo: **251,658 / day** · Minato: **364,751 / day**

**4c — Per-carrier split:** the same employment share applied to each carrier's
Tokyo daily volume (`ward_carrier = carrier Tokyo daily × ward_share`).

| Ward | Yamato | Sagawa | JP Post | Total |
|---|---|---|---|---|
| Chiyoda | 190,977 | 104,502 | 90,046 | 385,525 |
| Chuo | 124,663 | 68,216 | 58,779 | 251,658 |
| Minato | 180,686 | 98,871 | 85,194 | 364,751 |
| **3-ward combined** | 496,326 | 271,589 | 234,020 | **1,001,935** |

A single ward share is applied to all carriers, so the model assumes an identical
carrier mix (~49.5% Yamato / 27.1% Sagawa / 23.4% JP Post) in every ward. No
ward-level carrier market-share data exists in the sources, so a uniform share is
the only non-arbitrary choice.

**Cross-check:** 2,698,910 × 37.1237% = 1,001,935 = 496,326 + 271,589 + 234,020.

### PT minimum-share targets on this earlier basis (superseded; see the note at the top)
| Share | Target PT parcels/day |
|---|---|
| 10% | 100,194 |
| 15% | 150,290 |
| 20% | 200,387 |

### Assumptions and limitations
1. **Tokyo bridge = 21.0% GDP share** (都内総生産 対全国比, FY2023).
2. **Ward allocation by workplace employment** — parcels follow workplace location.
3. **Uniform carrier mix across wards** — no ward×carrier data; carrier differences
   in output reflect national volume only.
4. **Vintage note** — MLIT parcels, e-Stat 2024 employment, and FY2023 GDP share are
   treated as contemporaneous; ward shares assumed stable into the study year.

### References
| # | Data | Source | Link |
|---|---|---|---|
| 1 | National parcel volumes | 国土交通省 (MLIT), 宅配便・メール便取扱実績 | https://www.mlit.go.jp/report/press/content/001906814.pdf |
| 2 | Tokyo 21.0% of national GDP (都内総生産 ¥125兆, FY2023) | 東京都 総務局, 都民経済計算 令和5年度年報 (2026-03-26) | https://www.metro.tokyo.lg.jp/information/press/2026/03/2026032607 |
| 3 | Ward-level workplace employees (23 wards, 2024) | e-Stat, 経済センサス‐活動調査 (市区町村別従業者数) | https://www.e-stat.go.jp/stat-search/files?tstat=000001145590 |
| 4 | Minato employees confirmation (1,134,499) | 港区 令和3年 経済センサス | https://www.city.minato.tokyo.jp/toukeichousa/kuse/toke/jigyosho/r3jugyosha.html |

---

## Part B — Remediation Plan

Problems are listed in execution order. Each change feeds the next, so the order
matters: facility set → demand → bugs → re-run → re-evaluate. A status line under
each item says what the clean-slate rerun (P-pre → Step 0 → 1 → 2A → 2B → 2C → 3 → 4)
now does.

### Pre-Tier 0 — Facility reclustering (do first; changes which facilities exist)
**P-pre. Recluster stranded in-ward PUDO lockers.**
PUDO lockers physically inside the three wards but assigned to outside-CBD demand
clusters are marked `cbd_demand_mapping_active = False` and become unusable. The
code currently forbids correcting this (`NO_REASSIGNMENT` policy).
- **Fix:** re-cluster (or reassign) so any PUDO whose coordinates fall inside
  Chiyoda/Chuo/Minato joins an active in-CBD cluster. Flip the
  `unmapped_inside_pudos` / `NO_REASSIGNMENT` policy; amend cluster membership in
  `2. PUDOClustersGroupingListRev.csv` or add a geographic reassignment pass.
- **Where:** PUDO load (`RL4COCode.txt` ~line 1657); scope guard (~line 3553);
  input `2. PUDOClustersGroupingListRev.csv`.
- **Why first:** changes which facilities are active → changes OD endpoints →
  changes the retained OD pairs that the demand step scales.
- **Status:** done in `PasteNewCode_PPRE.txt` (three-ward clustering, OD rebuilt at
  9,754/day, a hub check before Step 2A).

### Tier 0 — Demand basis
**P0. Set demand to the ward figures directly (no uniform rescale).**
- **Status:** the basis is now the v2 within-3-ward flow, 9,754/day (see the note at
  the top). Step 3's `CBD_DEMAND_BASIS` records 4,807 / 2,672 / 2,275 for both the
  Step 2A totals and the targets, so the scale factor is 1.0.

### Tier 1 — Confirmed code bugs
**P1. Passenger rounding.**
The first fix (half-up per passenger path) still rounded every bus path to 0,
because each bus path has well under half a carrier at 1-5 % participation.
- **Status (Step 4C):** carrying slots now keep each mode's total. Expected carriers
  per path = modeled riders × participation; round down, then give each mode
  (bus, train, bus+train) its remaining slots on the paths with the largest
  remainders.

**P2. Bus-only supply collapse — HIGH PRIORITY.**
Required so bus participation in PT-based delivery is actually measurable.
- **Status:** bus stops weighted by alightings and the arrival cap were added
  earlier. Step 4B now also rounds each PT segment's onboard cap **up** to whole
  riders (rounding down set every bus segment to 0). Step 4D's audit uses the same
  cap. Goal: real, non-zero bus carrying slots, reported per mode.

**P3. Heuristics hit the exact same-day count `L`.**
- **Status:** repair toward `L` was added earlier (`repair_same_day`); greedy and
  RL4CO are audited the same way.

### Tier 2 — Re-run and re-check
**P4. Reconcile demand across screening arms.** Re-run on the new basis.
- **Status:** Step 2 rankers now train on this run's Baseline arm with a
  relative-time reward, so the earlier "RL4CO picks longer truck routes" effect
  should be re-checked.

**P5. Re-test PT-target attainability at 10 / 15 / 20%.**
Targets on the current basis: 976 / 1,464 / 1,951 parcels/day. The last run reached
at most a few hundred PT parcels/day; passenger supply was the binding limit.
- **Status:** S3-S8 keep their targets, but the main PT result is now the case
  **without** a PT target: the PT ceiling (most parcels PT can carry) and the
  same-day shortfall against the no-PT level `L`. Step 4D writes both, per pool and
  combined in `Step4/Results/`.

### Tier 3 — Evaluation & reporting
**P6. Re-evaluate learning value at equal budgets.** Step 3's paired benchmark now
uses 96 held-out cohorts, gives both methods the same starting road-certificate
cache (fair timing), and reports kept PT and road journeys per method.

**P7. Re-test the learned MILP warm start** at equal total elapsed time (including
proposal time). Step 4C's training reward is rescaled (see Part C) and uses 48
practice cases (32 / 8 / 8) and 16 epochs.

**P8. Separate policy from diagnostic results; fix reporting precision.** The
results cell now labels the no-target cases as the main PT result, and reports road
CO2 and PT parcel CO2 apart from the fixed PT service CO2 (`modeled_total_kg` was
removed because a fixed term of about 3,700 kg dominated it).

### Report correction (not a code change)
State the executed screening budget as **32 road / 32 transit**
(`STEP2_ROAD_REQUEST_BUDGET = 32`, `STEP2_PT_REQUEST_BUDGET = 32`) and remove the
stale "8 transit" ambiguity from the report's Step 2 section.

### Execution order
**P-pre → P0 → P1 → P2 → P3 → P4 → P5 → P6 → P7 → P8**, with the report correction
folded into the writeup at the end.

---

## Part C — How the parcel network operates (rules in the code)

### C1. Crowdshipping works like GoSend (GoJek)
- **One passenger carries one parcel from A to B.** There is no handover between
  passengers (Step 3 allows one continuous passenger block with at most one
  PUDO → PUDO PT movement).
- **The delivery is a side job.** It must not change the passenger's own trip: the
  parcel rides only on PT trips the passenger already makes (Step 4 supply comes from
  observed boardings and timetabled paths).
- **Passengers pick up and drop off at PUDO lockers only.** They never collect a
  parcel at a hub. Hub ↔ hub PT routes that Step 2C seeds are excluded in Step 3
  (`MULTIMODAL_HUB_HUB_NO_PASSENGER_PICKUP_AT_HUB`; earlier these were the ~1,200
  routes reported as `UNSUPPORTED_MULTIMODAL_ENDPOINT_ROLE`).
- **Hub ↔ PUDO walk (≤ 500 m) is the carrier's job.** Step 3 adds a walk connector
  between a hub and a PUDO within 500 m of road distance; by default the carrier's
  staff carry it (`HUB_PUDO_WALK_CARRIED_BY = "COURIER"`). `"PASSENGER"` restores the
  old rule (the passenger walks the parcel to or from the hub) and is only for a
  sensitivity run.

### C2. PT is encouraged, not prioritized
- **Search (Step 3):** the beam keeps up to 20 of its 80 places per depth for states
  that already carry the parcel on PT, so the many road states cannot push every PT
  option out.
- **Kept journeys (Step 3):** of 5 complete journeys per cohort, at most 3 use PT.
  Each hub-access type (A, B-only) keeps its best road journey and its best PT
  journey when one exists; the rest go to the best journeys of either mode.
- **Ranker rewards are mode-neutral.** Step 2 road/PT rankers: fastest feasible
  request = 1, slower = fastest / own time, infeasible = 0, trained on this run's
  Baseline arm. Step 3 journey ranker: 1.0 on time (≤ 4 h), 0.5 later the same day,
  plus small bonuses for earlier arrival (≤ 0.10) and fewer road km (≤ 0.05). PT has
  no bonus of its own.

### C3. Walking and access
- Walking speed **4.7 km/h** in every step (500 m ≈ 6.4 min).
- PT stop access radius **500 m** (Step 1 / 2A / 2C).

### C4. Allocation (Step 4)
- Same-day level `L` comes from the no-PT scenarios S1 / S2 (MILP, proven optimal).
- S3-S8 are solved twice: with the PT minimum (a check; infeasible so far) and
  without it (the main PT result: PT ceiling and same-day shortfall).
- Step 4C reward: one missed same-day or PT parcel costs as much as 80 kg CO2 (as
  before), now divided by the greedy emissions of the same practice case, so the
  greedy result scores about −1 and policy differences are visible.
- Output layout: `0. TestRL4CO/Step4/<pool>/` per journey pool, `Step4/Results/`
  for combined tables and figures, `Step4/RunIndex.csv` for what each pool folder
  holds (`Step4Pilot/` in pilot mode). A pool folder built from a different Step 3
  pool is moved to `Step4/Superseded/`, never deleted.

---

## Part D — Assumptions without a source and sensitivity to-dos

| Assumption | Value | Where | Sensitivity to run |
|---|---|---|---|
| Passengers' destination choice decays with PT travel time, `e^(−t/30 min)` | 30 min | Step 4A `DESTINATION_DECAY_MIN4` | 15 / 30 / 60 min |
| Share of boarders in a 30-min window on a compatible path | 50 % | Step 4A `ELIGIBLE_BOARDER_SHARE4` | e.g. 25 / 50 / 75 % |
| Passenger participation | 1 / 2 / 5 % | Step 4A `RATES4` | wider range |
| PT segment onboard cap rounded up to whole riders | ceil | Step 4B `onboard_cap4` | compare with no onboard cap |
| Hub ↔ PUDO walk uses road distance as walking distance | ≤ 500 m | Step 3 | pedestrian network distance |
| Hub ↔ PUDO walk carried by courier | COURIER | Step 3 `HUB_PUDO_WALK_CARRIED_BY` | PASSENGER |
| Within-3-ward flow uses `P2 × w3 × w3` | 9,754/day | `wardparcelreasoning.md` Level 4 | range per that file |

### Known limitations of the current results
1. With the last journey pools, PT carried at most a few hundred parcels/day
   (0.2-3.6 %), so no S3-S8 target could be met. Rerun before quoting numbers.
2. The binding limit was passenger supply, not storage or PT capacity.
3. Step 2C still spends part of its PT request budget on hub ↔ hub pairs that Step 3
   excludes. Removing them from the Step 2C seeding is a possible later change.
4. A tight-budget Step 2 benchmark is still to do (the main run uses 32 / 32).
