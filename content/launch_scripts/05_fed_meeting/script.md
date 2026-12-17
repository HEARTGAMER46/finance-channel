# Launch Script Package 5: FOMC Meeting Preview
**Scene Class:** `FedMeeting`
**Topic Slug:** `fed-meeting-preview`
**Estimated Duration:** 60-75 seconds

---

## 🎬 Video Script

### HOOK (0-5s)
**[Visual: CME FedWatch tool — 75% 25bps, 25% 50bps. Countdown timer: "FOMC in 24 hours"]**
> "Tomorrow the Fed decides. Markets price 75% chance of 25 basis points, 25% chance of 50. The dot plot drops at 2 PM. Here's what moves markets."

### INTRO (5-15s)
**[Visual: Channel logo, title "FOMC Preview: The Decision That Moves Markets"]**
> "FOMC day. Eight times a year, the world watches one room. Today we break down the decision, the dot plot, the press conference — and the three scenarios for your portfolio."

### SECTION 1: The Decision — 25 vs 50 (15-25s)
**[Visual: Probability tree — 25bps (soft landing) vs 50bps (growth scare)]**
> "Base case: 25 bps. Inflation trending to 2%, labor cooling orderly, growth resilient. 50 bps case: jobless claims spike, ISM manufacturing crashes, credit spreads blow out. The market *wants* 50 — but the Fed hates surprising. If they do 50, it's not dovish — it's panic."

### SECTION 2: The Dot Plot — Terminal Rate & 2025 Path (25-35s)
**[Visual: Dot plot animation — 2024 median, 2025 median, longer run]**
> "The dots matter more than the decision. Three numbers to watch: 2024 median (where year-end rate lands), 2025 median (how fast cuts come), Longer-run (neutral). Last meeting: 2024 at 5.1%, 2025 at 4.1%. If 2025 drops to 3.6%? That's 150bps cuts priced. Stocks rally. If 2025 holds? Higher for longer. Dollar rips."

### SECTION 3: Market-Implied vs Dot Plot (35-45s)
**[Visual: Fed funds futures strip vs FOMC dots — gap visualization]**
> "Here's the trade: Fed funds futures vs dot plot. Futures price 2025 at ~3.5%. Dots at 4.1%. That 60bp gap = market says Fed *will* cut more than they admit. If Powell validates 3.5%? Risk-on. If he pushes back? Repricing pain. Watch the OIS curve — 2-year OIS is the purest Fed proxy."

### SECTION 4: Press Conference Key Words (45-55s)
**[Visual: Word cloud — "restrictive", "data-dependent", "balance", "confident"]**
> "Powell's vocabulary moves markets more than the rate. 'Restrictive' = we're done hiking. 'Data-dependent' = meeting by meeting. 'Confident on inflation' = cuts coming. 'Balance of risks' = two-sided. If he says 'labor market normalization' without 'soft landing'? That's code for unemployment rising."

### SECTION 5: Portfolio Playbook by Scenario (55-65s)
**[Visual: 2x2 matrix — Hawkish/Dovish × Decision/Dots]**
> "Four scenarios. 1) 25bps + hawkish dots (2025 > 4%): Sell bonds, buy dollar, short duration. 2) 25bps + dovish dots (2025 < 3.75%): Buy long bonds, gold, extend duration. 3) 50bps + hawkish dots: Emergency cut = panic. Sell risk, buy vol. 4) 50bps + dovish dots: Policy error fear. Volatile. Most likely: #1 or #2. Position for #2, hedge for #1."

### CTA & OUTRO (65-70s)
**[Visual: Subscribe, next video teaser]**
> "The Fed decides. You decide what to do with it. Tomorrow: 'Jobless Claims Spike — Sahm Rule Triggered?' Subscribe, hit the bell, see you in the data."

---

## 📊 Data Requirements

| Data Series | Source | FRED Code / Ticker | Frequency | Years Needed |
|-------------|--------|-------------------|-----------|--------------|
| Fed Funds Rate | FRED | FEDFUNDS | Daily | 1954-present |
| Fed Funds Futures | CME | Manual/Quandl | Daily | Current strip |
| OIS Rates | FRED | SOFR, SOFR1M, SOFR3M | Daily | 2 years |
| Dot Plot Data | Manual | FED minutes/SEP | Quarterly | 5 years |
| CPI/PCE | FRED | CPIAUCSL, PCEPI | Monthly | 5 years |
| Unemployment | FRED | UNRATE, ICSA | Monthly/Weekly | 5 years |
| 2-Year Treasury | FRED | DGS2 | Daily | 5 years |
| 10-Year Treasury | FRED | DGS10 | Daily | 5 years |
| Dollar Index | FRED | DTWEXBGS | Daily | 5 years |
| Gold | Yahoo | GLD | Daily | 5 years |

### Derived Calculations
- **Implied Rate:** `100 - Fed_Funds_Futures_Price`
- **Terminal Rate:** Max of futures strip
- **Cut Pace:** Monthly implied cuts from futures
- **Dot Plot Gap:** `Futures_Implied - Dot_Median`
- **Probability:** From CME FedWatch (manual)

---

## 🎨 Visual Assets Needed

| Asset | Description | Specs |
|-------|-------------|-------|
| FedWatch Probability | Pie/bar: 25bps vs 50bps vs hold | 1920x1080 |
| Dot Plot Animation | Dots animating: prior → current → market implied | 1920x1080 |
| Futures Strip Chart | Implied rate path vs dots | 1920x1080 |
| OIS Curve | Current vs 1 week ago vs 1 month ago | 1920x1080 |
| Scenario Matrix | 2x2: Decision vs Dots, asset class returns | 1920x1080 |
| Word Cloud | Powell key terms frequency | 1920x1080 |
| Lower Thirds | "75% 25bps", "Dot gap 60bps", "Terminal 3.5%" | Template |
| Thumbnail | Generated via `generate_thumbnail.py` | 1280x720 PNG |

---

## 🎵 Audio Cues

| Moment | Sound Effect | Music Shift |
|--------|--------------|-------------|
| Hook countdown | *Tick-tock* | Urgency |
| "Fed hates surprising" | *Gavel bang* | Authority |
| Dot plot reveal | *Plot points appearing* | Reveal |
| Gap visualization | *Stretch* sound | Tension |
| Scenario matrix | *Click* (each quadrant) | Decisive |
| CTA | Subscribe *pop* | Outro theme |

---

## ✅ Production Checklist

- [ ] Fetch Fed Funds, OIS, Treasury data from FRED
- [ ] Manually input current Fed futures strip (from CME)
- [ ] Manually input latest dot plot (from FED SEP)
- [ ] Calculate implied probabilities, terminal rate, gaps
- [ ] Render `FedMeeting` scene with Manim
- [ ] Generate thumbnail
- [ ] Record voiceover (time-sensitive — record day before FOMC)
- [ ] Upload via `upload.py` (schedule for morning of FOMC)
- [ ] Run `mark_published.py`

---

## 🔧 Scene Implementation Notes

The `FedMeeting` class in `scenes/templates/fed_meeting.py` expects:
- `data/fed_funds_daily.csv` — Date, FEDFUNDS, DGS2, DGS10, DTWEXBGS, GLD
- `data/fed_futures_strip.csv` — Meeting_Date, Implied_Rate, Prob_25, Prob_50, Prob_Hold
- `data/dot_plot.csv` — Meeting_Date, Year, Median_Dot, Participant_Count
- `data/ois_curve.csv` — Date, OIS_1M, OIS_3M, OIS_6M, OIS_1Y, OIS_2Y
- `data/scenario_returns.csv` — Scenario, Asset, Return_1D, Return_1W, Return_1M