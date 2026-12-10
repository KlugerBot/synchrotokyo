# Ward-Level Parcel Demand — Methodology & Sources

This document is the agreed basis for parcel demand in the Tokyo CBD study
(Chiyoda / Chuo / Minato). It derives daily parcel demand for the three study
wards from national carrier totals through a two-stage bridge:
national → Tokyo → ward.

## Summary

- **National → Tokyo bridge:** Tokyo's **21.0%** share of national GDP
  (都内総生産 対全国比, FY2023).
- **Tokyo → ward allocation:** each ward's share of **Tokyo workplace employment**
  (Economic Census / e-Stat).
- **Result:** three-ward total ≈ **1,001,935 parcels/day** (≈ 365.7 million/year).

---

## Step 1 — National parcels (MLIT)

| Carrier | Parcels/year |
|---|---|
| Yamato | 2,323,750,000 |
| Sagawa | 1,271,554,000 |
| JP Post | 1,095,659,000 |

## Step 2 — National → Tokyo (× 21.0%) → daily (÷ 365)

The national→Tokyo bridge uses Tokyo's **21.0%** share of national GDP
(都内総生産（名目）¥125兆, 対全国比 21.0%, FY2023 / 令和5年度; Tokyo Metropolitan
Government, 都民経済計算).

| Carrier | Tokyo / year | Tokyo / day |
|---|---|---|
| Yamato | 487,987,500 | 1,336,952 |
| Sagawa | 267,026,340 | 731,579 |
| JP Post | 230,088,390 | 630,379 |
| **Total** | | **2,698,910 / day** |

## Step 3 — Three-ward share of Tokyo workplace employment (e-Stat 2024)

Denominator = sum of all 23 special wards = **8,394,519** employees. Using the
23-ward sum as the denominator makes the ward shares self-consistent (they total
100% by construction).

| Ward | Employees (2024) | Share of Tokyo |
|---|---|---|
| Chiyoda | 1,199,113 | 14.2845% |
| Chuo | 782,742 | 9.3244% |
| Minato | 1,134,499 | 13.5148% |
| **3-ward combined** | 3,116,354 | **37.1237%** |

## Step 4 — Three-ward daily parcels

The Tokyo daily total is allocated to each ward in proportion to that ward's
share of Tokyo workplace employment (Step 3). The assumption is that parcel
volume follows workplace location — appropriate for a business-core study area
where delivery endpoints concentrate at workplaces.

### 4a — Ward share
`ward_share = ward employees ÷ 8,394,519` (the values in Step 3).

### 4b — Ward total
`ward_total = Tokyo daily total (2,698,910) × ward_share`

- Chiyoda: 2,698,910 × 14.2845% = **385,525 / day**
- Chuo: 2,698,910 × 9.3244% = **251,658 / day**
- Minato: 2,698,910 × 13.5148% = **364,751 / day**

### 4c — Per-carrier split
Each carrier's ward demand uses the **same** employment-based ward share, applied
to that carrier's Tokyo daily volume:
`ward_carrier = carrier Tokyo daily × ward_share`

| Ward | Yamato | Sagawa | JP Post | Total |
|---|---|---|---|---|
| Chiyoda | 190,977 | 104,502 | 90,046 | 385,525 |
| Chuo | 124,663 | 68,216 | 58,779 | 251,658 |
| Minato | 180,686 | 98,871 | 85,194 | 364,751 |
| **3-ward combined** | 496,326 | 271,589 | 234,020 | **1,001,935** |

Because a single ward share is applied to every carrier, the model assumes each
carrier serves every ward in proportion to its national volume — i.e. an
identical carrier mix (~49.5% Yamato / 27.1% Sagawa / 23.4% JP Post) in every
ward. No ward-level carrier market-share data exists in the sources, so a uniform
share is the only non-arbitrary choice.

### Cross-check
Two independent routes to the three-ward total agree exactly:
- via combined share: 2,698,910 × 37.1237% = **1,001,935**
- via per-carrier sum: 496,326 + 271,589 + 234,020 = **1,001,935**

---

## Assumptions and limitations

1. **Tokyo bridge = 21.0% GDP share** (都内総生産 対全国比, FY2023). National parcel
   volume is allocated to Tokyo in proportion to GDP.
2. **Ward allocation by workplace employment** — parcels assumed to follow
   workplace location (defensible for a business-core study area).
3. **Uniform carrier mix across wards** — no ward×carrier data exists, so each
   carrier receives the same ward share; carrier differences in the output reflect
   national volume only, not ward-level carrier behaviour.
4. **Vintage note** — MLIT national parcels, e-Stat 2024 employment, and FY2023
   GDP share are treated as contemporaneous; ward shares assumed structurally
   stable into the study year.

---

## References

| # | Data | Source | Link |
|---|---|---|---|
| 1 | National parcel volumes | 国土交通省 (MLIT), 宅配便・メール便取扱実績 | https://www.mlit.go.jp/report/press/content/001906814.pdf |
| 2 | Tokyo 21.0% of national GDP (都内総生産 ¥125兆, 対全国比 21.0%, FY2023) | 東京都 総務局, 都民経済計算 令和5年度年報 (press release, 2026-03-26) | https://www.metro.tokyo.lg.jp/information/press/2026/03/2026032607 |
| 3 | Ward-level workplace employees (23 wards, 2024) | e-Stat, 経済センサス‐活動調査 (市区町村別従業者数) | https://www.e-stat.go.jp/stat-search/files?tstat=000001145590 |
| 4 | Minato employees confirmation (1,134,499) | 港区 令和3年 経済センサス | https://www.city.minato.tokyo.jp/toukeichousa/kuse/toke/jigyosho/r3jugyosha.html |
