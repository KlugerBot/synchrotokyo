# Tokyo CBD Parcel Delivery Study — Demand Basis & Remediation Plan

> Working basis for the Tokyo CBD parcel-delivery simulation (study wards:
> Chiyoda 千代田区, Chuo 中央区, Minato 港区). Part A documents how parcel demand is
> derived. Part B lists the problems that must be resolved before the code is
> rewritten, in execution order. This file is the single reference that ties the
> demand methodology to the remediation work.

---

## Part A — Parcel Demand Methodology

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

### PT minimum-share targets (scenarios kept at 10 / 15 / 20%)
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

## Part B — Remediation Plan (before rewriting the code)

Problems are listed in execution order. Each change feeds the next, so the order
matters: facility set → demand → bugs → re-run → re-evaluate.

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

### Tier 0 — Demand basis
**P0. Set demand to the new ward figures directly (no uniform rescale).**
Replace the OD demand with the corrected parcel numbers from Part A: three-ward
total **1,001,935/day** (Yamato 496,326 / Sagawa 271,589 / JP Post 234,020). Keep
PT scenarios at **10 / 15 / 20%** (targets 100,194 / 150,290 / 200,387).
- **Where:** `3. ODWithPopulationDensityRev.csv`; demand load (`RL4COCode.txt` ~line 693).
- **Note:** run after P-pre, since reclustering changes the OD set the demand lands on.

### Tier 1 — Confirmed code bugs
**P1. Passenger rounding → half-up.**
`RL4COCode.txt` ~line 65824: `np.floor(... + 1e-10)` undercounts (1.6 → 1). Change
to half-up (`np.floor(x + 0.5)`), matching the demand-rounding convention already at
~line 693. Quantify the extra slots created.

**P2. Bus-only supply collapse — HIGH PRIORITY.**
Required so bus participation in PT-based delivery is actually measurable. Fix:
- over-dilution (`SERVICE_HOURS4 = 18.0` × 36 windows × stops × 0.50 × participation,
  ~line 65285),
- the eligibility join (`bus_eligible_trips4`, ~line 65284, incl. `match_code`
  route-code parent logic),
- the missing bus arrival-cap smoothing (~line 65096, currently rail-only).
Goal: real, non-zero bus carrying slots.

**P3. Heuristics hit the exact same-day count `L`.**
Greedy/RL4CO `_step` (~line 65966) only offers `{maximum, maximum//2}` with no path
to `Σ s(j)x(j) = L`. Add feasibility-repair toward `L` (or enforce during
construction); re-audit greedy and RL4CO identically.

### Tier 2 — Re-run and re-check
**P4. Reconcile demand across screening arms.**
Changing Step 2 order moved S1's max same-day volume 118,522 → 200,334 and S2's
515,877 → 753,956 under the same baseline beam. Trace route IDs, release times,
shared dispatch resources; re-run **after P0** on the new basis.

**P5. Re-test PT-target attainability at 10 / 15 / 20%.**
Targets 100,194 / 150,290 / 200,387. Best certified was 7,206/day (7.2% of the 10%
target); passenger-path capacity dominates (relaxation ceiling 22,002). Re-run
certified capacity tests after P1–P4.

### Tier 3 — Evaluation & reporting
**P6. Re-evaluate learning value at equal budgets** — compare actual routes selected
and demand-weighted coverage on matched, feasible cases, not just counts.

**P7. Re-test the learned MILP warm start** at equal total elapsed time (including
proposal time), after P3's feasibility repair.

**P8. Separate policy from diagnostic results; fix reporting precision** — label the
25.5% / 17.6% reductions as target-removed diagnostics; report test reward above
2-dp; add explicit scenario / participation / required-volume columns.

### Report correction (not a code change)
The code is correct; the written report is not. State the executed screening budget
as **32 road / 32 transit** (`STEP2_ROAD_REQUEST_BUDGET = 32`,
`STEP2_PT_REQUEST_BUDGET = 32`, ~line 68) and remove the stale "8 transit"
ambiguity from the report's Step 2 section. Documentation fix only.

### Execution order
**P-pre → P0 → P1 → P2 → P3 → P4 → P5 → P6 → P7 → P8**, with the report correction
folded into the writeup at the end.
