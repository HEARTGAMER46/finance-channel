# Launch Script Package 4: Sector Rotation
**Scene Class:** `SectorRotation`
**Topic Slug:** `sector-rotation`
**Estimated Duration:** 60-75 seconds

---

## 🎬 Video Script

### HOOK (0-5s)
**[Visual: Heatmap — XLK (Tech) deep red, XLE (Energy) + XLF (Financials) + XLV (Healthcare) bright green]**
> "Tech down 15%. Energy, Financials, Healthcare up 20%+. Money isn't leaving the market — it's rotating. Where's it going next?"

### INTRO (5-15s)
**[Visual: Channel logo, title "Sector Rotation: Follow the Smart Money"]**
> "Sector rotation. The market's game of musical chairs. Today: the heatmap, the relative strength signals, and the 3 sectors institutions are buying while retail sells tech."

### SECTION 1: The Heatmap (15-25s)
**[Visual: 11 S&P sectors, 1M/3M/6M/1Y performance grid, color-coded]**
> "Eleven sectors. One S&P 500. But they don't move together. Look at the 6-month: Tech -12%, Comm Services -8%. Meanwhile: Energy +18%, Financials +15%, Healthcare +12%, Industrials +10%. This isn't a bear market — it's a rotation. Money flows from growth to value, from rate-sensitive to rate-beneficiary."

### SECTION 2: Relative Strength vs S&P 500 (25-35s)
**[Visual: XLF/XLK ratio chart, XLE/XLK ratio, XLV/XLK ratio — all breaking out]**
> "Relative strength doesn't lie. XLF/XLK — Financials vs Tech — just broke a 2-year downtrend. XLE/XLK — Energy vs Tech — at 2022 highs. XLV/XLK — Healthcare vs Tech — uptrend intact. When ratios rise, the numerator leads. Institutions are rotating *into* these, not just *out of* tech."

### SECTION 3: The Macro Drivers (35-45s)
**[Visual: 10Y yield overlay on sector performance — rates up = Financials/Energy win]**
> "Why now? Three drivers. One: Rates. 10Y yield 4.5% → banks earn more (XLF), energy cap ex benefits (XLE). Two: Earnings. Tech guidance lowered, Energy/Financials raised. Three: Positioning. CTAs long tech, short everything else. Unwind = violent rotation. The 'Mag 7' concentration risk? Everyone owns it. Crowded trade = reversal fuel."

### SECTION 4: Factor Lens (45-55s)
**[Visual: Factor performance — Value +15%, Momentum -5%, Quality flat, Low Vol +8%]**
> "Sector rotation = factor rotation. Value (XLF, XLE, XLV) crushing Growth (XLK, XLY). Quality holding. Low Vol working. This isn't sector picking — it's factor exposure. If you own S&P 500, you're 30% Tech. You *have* factor bets whether you want them or not."

### SECTION 5: The Trade (55-65s)
**[Visual: Equal-weight S&P (RSP) vs Cap-weight (SPY), sector ETF flows]**
> "How to play? Option A: Equal-weight RSP — auto-rebalances into laggards. Option B: Sector ETFs — XLF, XLE, XLV overweight. Option C: Factor ETFs — VLUE (Value), USMV (Low Vol). Flows confirm: XLF +$8B YTD, XLE +$5B, XLK -$12B. Smart money voting with feet."

### CTA & OUTRO (65-70s)
**[Visual: Subscribe, next video teaser]**
> "Rotation isn't prediction — it's observation. The tape tells you where capital feels safe. Tomorrow: 'FOMC Preview — Will Powell Cut 25 or 50?' Subscribe, hit the bell, see you in the data."

---

## 📊 Data Requirements

| Data Series | Source | Ticker | Frequency | Years Needed |
|-------------|--------|--------|-----------|--------------|
| Sector ETFs | Yahoo | XLF,XLK,XLE,XLV,XLI,XLP,XLY,XLU,XLB,XLRE,XLC | Daily | 5 years |
| S&P 500 | Yahoo | ^GSPC | Daily | 5 years |
| Equal Weight S&P | Yahoo | RSP | Daily | 5 years |
| 10-Year Yield | FRED | DGS10 | Daily | 5 years |
| Factor ETFs | Yahoo | VLUE,MTUM,QUAL,SIZE,USMV | Daily | 3 years |
| Sector ETF Flows | Manual/ETF.com | Weekly | Weekly | 1 year |

### Derived Calculations
- **Relative Strength:** `Sector_ETF / SPY` (ratio chart)
- **Momentum:** 3M/6M/12M returns
- **Correlation:** Rolling 60-day vs SPY
- **Beta:** Rolling 60-day vs SPY
- **Flow Trends:** 4-week MA of flows

---

## 🎨 Visual Assets Needed

| Asset | Description | Specs |
|-------|-------------|-------|
| Performance Heatmap | 11 sectors × 4 timeframes, color gradient | 1920x1080 |
| Relative Strength Charts | XLF/XLK, XLE/XLK, XLV/XLK ratio charts | 1920x1080 |
| Rates Overlay | 10Y yield + sector performance | 1920x1080 |
| Factor Performance Bar | Value, Momentum, Quality, Low Vol, Size | 1920x1080 |
| RSP vs SPY | Equal vs cap weight comparison | 1920x1080 |
| Flow Chart | Cumulative sector ETF flows | 1920x1080 |
| Lower Thirds | "XLF/XLK breakout", "Value +15%", "Tech -12%" | Template |
| Thumbnail | Generated via `generate_thumbnail.py` | 1280x720 PNG |

---

## 🎵 Audio Cues

| Moment | Sound Effect | Music Shift |
|--------|--------------|-------------|
| Heatmap reveal | *Whoosh* (reveal) | Driving beat |
| Ratio breakout | *Snap* (break) | Emphasis |
| "Crowded trade" | Balloon *pop* | Warning |
| Factor reveal | *Click* (lock-in) | Resolution |
| CTA | Subscribe *pop* | Outro theme |

---

## ✅ Production Checklist

- [ ] Fetch all 11 sector ETFs + SPY + RSP from Yahoo
- [ ] Fetch factor ETFs
- [ ] Calculate relative strength ratios, rolling correlations, betas
- [ ] Render `SectorRotation` scene with Manim
- [ ] Generate thumbnail
- [ ] Record voiceover
- [ ] Upload via `upload.py`
- [ ] Run `mark_published.py`

---

## 🔧 Scene Implementation Notes

The `SectorRotation` class in `scenes/templates/sector_rotation.py` expects:
- `data/sector_etfs_daily.csv` — Date, XLF, XLK, XLE, XLV, XLI, XLP, XLY, XLU, XLB, XLRE, XLC, SPY, RSP
- `data/sector_relative_strength.csv` — Date, XLF_XLK, XLE_XLK, XLV_XLK, XLI_XLK, etc.
- `data/sector_momentum.csv` — Date, Sector, 1M, 3M, 6M, 12M
- `data/factor_performance.csv` — Date, VLUE, MTUM, QUAL, SIZE, USMV
- `data/sector_flows.csv` — Date, Sector, Flow, Cumulative_Flow