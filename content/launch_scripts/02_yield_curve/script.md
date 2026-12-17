# Launch Script Package 2: Yield Curve Inversion
**Scene Class:** `YieldCurveInversion`
**Topic Slug:** `yield-curve-inversion`
**Estimated Duration:** 60-75 seconds

---

## 🎬 Video Script

### HOOK (0-5s)
**[Visual: 10Y-2Y spread line crosses below zero — red alert flash]**
> "This signal has predicted every US recession since 1955. Zero false positives. It just flashed red again. How long until the recession?"

### INTRO (5-15s)
**[Visual: Channel logo, title "Yield Curve Inversion: The Recession Crystal Ball"]**
> "The yield curve. Wall Street's favorite recession indicator. Today we break down what it is, why it works, and what the current inversion means for your portfolio."

### SECTION 1: What Is the Yield Curve? (15-25s)
**[Visual: Animated yield curve shifting from normal → flat → inverted]**
> "Normally, long-term bonds pay more than short-term. You lock up money 10 years, you demand extra yield. That's a *normal* curve — upward sloping. But when short-term yields exceed long-term? The curve *inverts*. Investors are saying: 'Near-term risk is higher than long-term risk.' That's weird. And historically, it means trouble."

### SECTION 2: The Track Record (25-35s)
**[Visual: Timeline of inversions (1978, 1980, 1989, 2000, 2006, 2019, 2022) with recession bars]**
> "Seven inversions since 1955. Seven recessions followed. Average lead time: 14 months. Shortest: 6 months (1980). Longest: 22 months (2006). Zero false signals. Even the 2019 inversion — COVID hit 6 months later. The track record is uncomfortable."

### SECTION 3: Why Does It Work? (35-45s)
**[Visual: Bank lending mechanics — borrow short, lend long. Inversion = negative spread = no lending]**
> "It's not magic. It's banking 101. Banks borrow short (deposits) and lend long (mortgages, business loans). Normal curve = profitable spread. Inverted curve = they lose money on every loan. So they stop lending. Credit tightens. Economy slows. Recession follows. The curve doesn't *cause* recession — it *reflects* tightening financial conditions."

### SECTION 4: Current Status & What's Different (45-60s)
**[Visual: Current 10Y-2Y spread, 10Y-3M spread, Fed funds rate overlay]**
> "We inverted July 2022. 10Y-2Y hit -100bps. 10Y-3M went deeper. Historically, recession starts *after* the curve *re-steepens* (short rates fall faster than long). We're not there yet. But — this time is different? Soft landing narrative. Fed pivot priced in. AI productivity boom. Fiscal dominance. The signal might be delayed, not broken."

### SECTION 5: Portfolio Playbook (60-70s)
**[Visual: Asset class performance during inversion-to-recession periods]**
> "What to do? History says: extend duration (long bonds rally when Fed cuts), quality over junk (spreads blow out), cash as optionality. But don't panic-sell stocks — inversions can last 2+ years before recession. The cost of being early is high. The cost of being late? Higher."

### CTA & OUTRO (70-75s)
**[Visual: Subscribe animation, next video teaser]**
> "The yield curve has a perfect record. But markets price narratives, not just data. Tomorrow: 'CPI vs PCE — What the Fed Actually Watches.' Subscribe, hit the bell, and let's navigate this together."

---

## 📊 Data Requirements

| Data Series | Source | FRED Code / Ticker | Frequency | Years Needed |
|-------------|--------|-------------------|-----------|--------------|
| 10-Year Treasury | FRED | DGS10 | Daily | 1976-present |
| 2-Year Treasury | FRED | DGS2 | Daily | 1976-present |
| 3-Month Treasury | FRED | DGS3MO | Daily | 1982-present |
| Fed Funds Rate | FRED | FEDFUNDS | Daily | 1954-present |
| 10Y-2Y Spread | FRED | T10Y2Y | Daily | 1976-present |
| 10Y-3M Spread | FRED | T10Y3M | Daily | 1982-present |
| Recession Dates | FRED | USREC | Monthly | 1955-present |
| Corporate Bond Yields | FRED | BAMLC0A0CM, BAMLH0A0HYM2 | Daily | 1997-present |

### Derived Calculations
- **Spreads:** `10Y - 2Y`, `10Y - 3M`, `2Y - 3M`
- **Inversion Periods:** Dates where spread < 0
- **Lead Time:** Days from first inversion to recession start (USREC=1)
- **Re-steepening Signal:** Spread crossing back above 0 from below
- **Bear vs Bull Steepener:** Direction of 2Y vs 10Y move

---

## 🎨 Visual Assets Needed

| Asset | Description | Specs |
|-------|-------------|-------|
| Animated Yield Curve | Morphing curve: normal → flat → inverted → re-steepened | 1920x1080, animated |
| Inversion Timeline | Horizontal timeline with recession bars | 1920x1080 |
| Spread Charts | 10Y-2Y and 10Y-3M with recession shading | 1920x1080 |
| Bank Lending Diagram | Simple borrow-short/lend-long visualization | 1920x1080 |
| Asset Class Table | Returns during inversion periods by asset class | 1920x1080 |
| Current Status Dashboard | Live-look dashboard with key spreads | 1920x1080 |
| Lower Thirds | "14mo avg lead", "7/7 track record", "Zero false signals" | Template |
| Thumbnail | Generated via `generate_thumbnail.py` | 1280x720 PNG |

---

## 🎵 Audio Cues

| Moment | Sound Effect | Music Shift |
|--------|--------------|-------------|
| Hook "Zero false positives" | Alarm *beep* | Tension drone |
| Curve inversion animation | Electrical *zap* | Minor key |
| "Seven recessions" count | Countdown *ticks* | Percussion builds |
| Bank lending explanation | Cash register *ka-ching* (reverse) | Explanatory groove |
| "This time different?" | Question mark *chime* | Uncertainty motif |
| CTA | Subscribe *pop* | Outro theme |

---

## ✅ Production Checklist

- [ ] Fetch all Treasury series from FRED (DGS10, DGS2, DGS3MO, T10Y2Y, T10Y3M)
- [ ] Fetch USREC recession indicator
- [ ] Calculate inversion periods, lead times, re-steepening dates
- [ ] Render `YieldCurveInversion` scene with Manim
- [ ] Generate thumbnail via `generate_thumbnail.py`
- [ ] Record voiceover
- [ ] Combine video + audio
- [ ] Upload via `upload.py` with metadata from `topics.csv`
- [ ] Run `mark_published.py`

---

## 🔧 Scene Implementation Notes

The `YieldCurveInversion` class in `scenes/templates/yield_curve.py` expects:
- `data/yield_curve_daily.csv` — Date, DGS10, DGS2, DGS3MO, T10Y2Y, T10Y3M, FEDFUNDS
- `data/recessions.csv` — Start_Date, End_Date, Label
- `data/inversion_episodes.csv` — Inversion_Start, Inversion_End, Recession_Start, Lead_Months
- `data/spread_components.csv` — Date, 10Y, 2Y, 3M, 10Y-2Y, 10Y-3M, 2Y-3M