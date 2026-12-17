# Launch Script Package 1: S&P 500 Returns
**Scene Class:** `SP500Returns`
**Topic Slug:** `sp500-returns`
**Estimated Duration:** 60-75 seconds

---

## 🎬 Video Script

### HOOK (0-5s)
**[Visual: $10,000 text animates in, then transforms into S&P 500 chart]**
> "Ten thousand dollars invested in the S&P 500 in 2004. Today it's worth... [pause for effect] ...over $70,000. But here's what nobody tells you — the path wasn't straight."

### INTRO (5-15s)
**[Visual: Channel logo reveal, title card "S&P 500 Historical Returns"]**
> "I'm [Channel Name], and today we're breaking down 20 years of S&P 500 returns — the good, the bad, and the volatile. Whether you're dollar-cost averaging or sitting on cash, this data changes how you think about risk."

### SECTION 1: The Big Picture (15-30s)
**[Visual: Line chart of $10K growing to $70K+ with log scale toggle]**
> "Let's start with the headline. $10,000 in January 2004 becomes roughly $72,000 today. That's a 9.8% annualized return — almost exactly the historical average. But look closer..."

**[Visual: Drawdown overlay — 2008 (-56%), 2020 (-34%), 2022 (-25%)]**
> "Three major drawdowns. 2008 Financial Crisis: minus 56%. 2020 COVID Crash: minus 34% in 33 days. 2022 Bear Market: minus 25%. Each time, the market recovered. But could *you* have held?"

### SECTION 2: Best vs Worst Years (30-45s)
**[Visual: Bar chart of annual returns, highlighting 2008 (-37%), 2013 (+32%), 2021 (+29%)]**
> "Best year? 2013, up 32%. Worst? 2008, down 37%. But here's the kicker — if you missed just the 10 best days in 20 years, your return drops from 9.8% to 5.6%. Miss the 20 best days? 2.9%. Time in the market beats timing the market — the data proves it."

### SECTION 3: Rolling Returns Reality (45-60s)
**[Visual: 10-year rolling returns chart — never negative over 20-year windows]**
> "Here's the chart that should be on every investor's wall. 10-year rolling returns. Since 1926, there's *never* been a 20-year period where the S&P 500 lost money. Not one. The longest you'd wait to break even after a crash? About 5-7 years."

### SECTION 4: Dollar-Cost Averaging Demo (60-70s)
**[Visual: DCA vs Lump Sum comparison — DCA wins in volatile periods]**
> "But most of us don't invest lump sums. We DCA. $400/month since 2004 = $192K invested, worth ~$340K today. That's a 7.5% IRR — lower than lump sum, but you slept better. And in 2022? DCA investors bought the dip automatically."

### CTA & OUTRO (70-75s)
**[Visual: Channel subscribe animation, next video teaser]**
> "The S&P 500 isn't a straight line — it's a jagged staircase that goes up over decades. Your job isn't to predict the steps. It's to stay on the staircase. Subscribe for tomorrow's video: 'Yield Curve Inverted — Recession Coming?' Hit the bell, and I'll see you in the data."

---

## 📊 Data Requirements

| Data Series | Source | FRED Code / Ticker | Frequency | Years Needed |
|-------------|--------|-------------------|-----------|--------------|
| S&P 500 Index | FRED | SP500 | Monthly | 2004-present |
| S&P 500 Total Return | Yahoo Finance | ^SP500TR | Daily | 2004-present |
| CPI (for real returns) | FRED | CPIAUCSL | Monthly | 2004-present |
| 10-Year Treasury | FRED | DGS10 | Daily | 2004-present |

### Derived Calculations
- **Nominal CAGR:** `(End/Start)^(1/years) - 1`
- **Real CAGR:** Adjust nominal by CPI
- **Max Drawdown:** Peak-to-trough decline
- **Rolling 10Y Returns:** `(Price_t / Price_t-120) - 1`
- **DCA Simulation:** Monthly $400 investment, calculate IRR

---

## 🎨 Visual Assets Needed

| Asset | Description | Specs |
|-------|-------------|-------|
| Growth Chart | $10K → $72K line chart with log/linear toggle | 1920x1080, animated |
| Drawdown Overlay | Shaded regions for 2008, 2020, 2022 | Same chart, red overlay |
| Annual Returns Bar Chart | Horizontal bars, color-coded pos/neg | 1920x1080 |
| Rolling 10Y Chart | Line chart, never below zero line highlighted | 1920x1080 |
| DCA vs Lump Sum | Dual line comparison | 1920x1080 |
| Lower Thirds | "9.8% CAGR", "-56% Max DD", "Never negative 20Y" | Template |
| Thumbnail | Generated via `generate_thumbnail.py` | 1280x720 PNG |

---

## 🎵 Audio Cues

| Moment | Sound Effect | Music Shift |
|--------|--------------|-------------|
| Hook reveal | Cash register *cha-ching* | Upbeat synth enters |
| 2008 drawdown | Deep bass *thud* | Minor key, tension |
| 2020 crash | Fast whoosh down | Percussion intensifies |
| "Never negative 20Y" | Bell chime *ding* | Major key resolution |
| CTA | Subscribe *pop* | Outro theme |

---

## ✅ Production Checklist

- [ ] Fetch SP500 data from FRED (monthly, 2004-present)
- [ ] Fetch ^SP500TR from Yahoo Finance (daily for precision)
- [ ] Calculate all derived metrics in `fetch_fred.py` / `fetch_yfinance.py`
- [ ] Render `SP500Returns` scene with Manim
- [ ] Generate thumbnail via `generate_thumbnail.py`
- [ ] Record voiceover (or use TTS)
- [ ] Combine video + audio in post (or use Manim's audio support)
- [ ] Upload via `upload.py` with metadata from `topics.csv`
- [ ] Run `mark_published.py` to update queue

---

## 🔧 Scene Implementation Notes

The `SP500Returns` class in `scenes/templates/sp500_returns.py` expects:
- `data/sp500_monthly.csv` — Date, Close, CPI-adjusted Close
- `data/sp500_annual_returns.csv` — Year, Return %
- `data/sp500_drawdowns.csv` — Date, Drawdown %
- `data/sp500_rolling_10y.csv` — Date, 10Y Return %
- `data/dca_simulation.csv` — Date, Lump Sum Value, DCA Value

Modify `fetch_fred.py` and `fetch_yfinance.py` to output these files.