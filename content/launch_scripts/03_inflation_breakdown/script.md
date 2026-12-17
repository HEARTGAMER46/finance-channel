# Launch Script Package 3: Inflation Breakdown (CPI vs PCE)
**Scene Class:** `InflationBreakdown`
**Topic Slug:** `inflation-cpi-vs-pce`
**Estimated Duration:** 60-75 seconds

---

## 🎬 Video Script

### HOOK (0-5s)
**[Visual: Two lines — CPI at 3.2%, PCE at 2.6%. Fed chair photo with "WATCHES THIS" arrow]**
> "Headline CPI: 3.2%. Core PCE: 2.6%. The Fed ignores the first and targets the second. Why? And which one actually hits your wallet?"

### INTRO (5-15s)
**[Visual: Channel logo, title "CPI vs PCE: The Inflation Metric That Matters"]**
> "Two inflation numbers. One makes headlines. One moves markets. Today we break down CPI vs PCE — what they measure, why they diverge, and which one the Fed actually uses to set your mortgage rate."

### SECTION 1: What They Measure (15-25s)
**[Visual: Side-by-side basket comparison — CPI fixed basket vs PCE chain-weighted]**
> "CPI — Consumer Price Index — tracks a *fixed basket* of goods. Same 80,000 items, same weights, updated every 2 years. PCE — Personal Consumption Expenditures — uses *chain weighting*. If beef gets expensive, PCE assumes you buy chicken. CPI says you still buy beef. That substitution effect? It's why PCE runs 0.3-0.5% lower consistently."

### SECTION 2: Coverage Differences (25-35s)
**[Visual: Venn diagram — CPI: out-of-pocket only. PCE: + employer healthcare, Medicaid, imputed rent]**
> "CPI measures what *you* pay out of pocket. PCE measures *all* consumption — including what your employer pays for health insurance, what Medicaid pays, even imputed rent on your own home. Healthcare is 17% of PCE vs 7% of CPI. That's huge. When medical costs surge, PCE feels it more. When rent surges, CPI feels it more."

### SECTION 3: The Fed's Choice (35-45s)
**[Visual: FOMC statement quotes — "PCE is the primary gauge" — with 2% target line]**
> "Since 2000, the Fed formally targets PCE. Why? Chain weighting = less substitution bias. Broader coverage = captures full economy. Revisable = historical data improves. CPI is still watched — it's in contracts, TIPS, Social Security COLA. But for *policy*? PCE. Core PCE (ex food/energy) is the North Star."

### SECTION 4: Current Divergence (45-55s)
**[Visual: Current CPI vs PCE gap chart — shelter lag, used cars, insurance]**
> "Right now: CPI 3.2%, Core PCE 2.6%. Gap = 60bps. Why? Shelter. CPI rent weights = 34%. PCE = 16%. CPI shelter lags real-time rents by 12-18 months. Real-time rents flat, CPI shelter still rising. Used cars: CPI weight 4%, PCE 2%. Auto insurance: CPI 2.5%, PCE 1%. The gap *will* close — question is which direction."

### SECTION 5: What It Means for You (55-65s)
**[Visual: Mortgage rate, TIPS breakeven, wage growth vs both metrics]**
> "Your mortgage tracks 10Y yield → Fed policy → PCE. Your raise? Often tied to CPI. Your TIPS breakeven? CPI. Social Security COLA? CPI-W (variant of CPI). So: Fed cuts when PCE hits 2%. Your costs adjust to CPI. The wedge = policy stays tight longer than you'd think."

### CTA & OUTRO (65-70s)
**[Visual: Subscribe, next video teaser]**
> "Two inflation numbers. One for policy, one for contracts. Know the difference, know the lag. Tomorrow: 'Money Rotating Out of Tech Into These 3 Sectors.' Subscribe, hit the bell, see you in the data."

---

## 📊 Data Requirements

| Data Series | Source | FRED Code / Ticker | Frequency | Years Needed |
|-------------|--------|-------------------|-----------|--------------|
| CPI All Items | FRED | CPIAUCSL | Monthly | 1960-present |
| CPI Core (ex food/energy) | FRED | CPILFESL | Monthly | 1960-present |
| PCE Price Index | FRED | PCEPI | Monthly | 1960-present |
| Core PCE | FRED | PCEPILFE | Monthly | 1960-present |
| PCE Services | FRED | PCES | Monthly | 1960-present |
| PCE Goods | FRED | PCEG | Monthly | 1960-present |
| CPI Shelter | FRED | CUSR0000SAH1 | Monthly | 1982-present |
| CPI Used Cars | FRED | CUSR0000SETA02 | Monthly | 1990-present |
| CPI Auto Insurance | FRED | CUUR0000SETE | Monthly | 1985-present |
| Fed Funds Rate | FRED | FEDFUNDS | Daily | 1954-present |
| 10-Year Breakeven | FRED | T10YIE | Daily | 2003-present |

### Derived Calculations
- **CPI YoY:** `(CPI_t / CPI_t-12) - 1`
- **PCE YoY:** `(PCE_t / PCE_t-12) - 1`
- **Gap:** `CPI_YoY - PCE_YoY`
- **Shelter Contribution:** Weight × Shelter YoY
- **Trimmed Mean / Median CPI:** Cleveland Fed (manual)

---

## 🎨 Visual Assets Needed

| Asset | Description | Specs |
|-------|-------------|-------|
| Basket Comparison | Side-by-side: fixed vs chain-weighted | 1920x1080 |
| Coverage Venn Diagram | CPI vs PCE scope | 1920x1080 |
| Historical Gap Chart | CPI vs PCE YoY with gap shaded | 1920x1080 |
| Component Breakdown | Stacked bar: shelter, goods, services, food, energy | 1920x1080 |
| Fed Dashboard | PCE, Core PCE, Fed Funds, 2% target line | 1920x1080 |
| Current Drivers | Waterfall: CPI → PCE gap decomposition | 1920x1080 |
| Lower Thirds | "Fed targets PCE", "Shelter 34% of CPI", "Gap = 60bps" | Template |
| Thumbnail | Generated via `generate_thumbnail.py` | 1280x720 PNG |

---

## 🎵 Audio Cues

| Moment | Sound Effect | Music Shift |
|--------|--------------|-------------|
| Hook "Fed ignores CPI" | Record scratch | Tension |
| Substitution explanation | *Swish* (beef→chicken) | Light |
| Healthcare weight reveal | *Thud* | Emphasis |
| "Gap will close" | *Click* (lock) | Resolution |
| CTA | Subscribe *pop* | Outro theme |

---

## ✅ Production Checklist

- [ ] Fetch all CPI and PCE series from FRED
- [ ] Calculate YoY, contributions, gap decomposition
- [ ] Render `InflationBreakdown` scene with Manim
- [ ] Generate thumbnail
- [ ] Record voiceover
- [ ] Upload via `upload.py`
- [ ] Run `mark_published.py`

---

## 🔧 Scene Implementation Notes

The `InflationBreakdown` class in `scenes/templates/inflation_breakdown.py` expects:
- `data/inflation_monthly.csv` — Date, CPI, Core_CPI, PCE, Core_PCE, CPI_Shelter, CPI_Used_Cars, CPI_Auto_Ins, PCE_Services, PCE_Goods
- `data/inflation_gap.csv` — Date, CPI_YoY, PCE_YoY, Gap, Shelter_Contrib, Goods_Contrib, Services_Contrib
- `data/fed_dashboard.csv` — Date, Core_PCE, Fed_Funds, Target (2%), Breakeven_10Y