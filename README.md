# Finance Channel - Automated Daily Finance Videos

**100% Free • Fully Automated • Data-Driven**

Produces daily animated finance videos for US audience using Manim, GitHub Actions, FRED, and Yahoo Finance.

## 🎬 What It Does

- **Daily at 9 AM EST**: Fetches fresh economic/market data → picks next topic → renders video → uploads to YouTube
- **5 Scene Templates**: S&P 500 Returns, Yield Curve, Inflation (CPI vs PCE), Sector Rotation, FOMC Preview
- **30-Topic Queue**: Pre-loaded with evergreen + timely topics (see `content/topics.csv`)
- **Zero Cost**: Runs entirely on free tiers (GitHub Actions 2000 min/mo, FRED API, Yahoo Finance, YouTube API)

## 🚀 Quick Start

```bash
# 1. Clone & setup
git clone https://github.com/YOUR_USERNAME/finance-channel.git
cd finance-channel
pip install -r requirements.txt

# 2. Configure credentials (see SETUP_GUIDE.md)
# - Google Cloud: YouTube Data API v3 + OAuth credentials
# - FRED API key
# - Run: python scripts/get_token.py (one-time)

# 3. Add GitHub Secrets
# YT_CLIENT_ID, YT_CLIENT_SECRET, YT_REFRESH_TOKEN, FRED_API_KEY, ALPHA_VANTAGE_KEY

# 4. Test locally
python scripts/fetch_fred.py
python scripts/fetch_yfinance.py
python scripts/pick_next_topic.py
manim -pql scenes/test_scene.py TestScene
python scripts/generate_thumbnail.py

# 5. Push & watch GitHub Actions
git push origin main
```

## 📁 Structure

```
finance-channel/
├── .github/workflows/daily.yml      # Daily automation
├── requirements.txt                  # Python deps
├── upload.py                         # YouTube upload
├── SETUP_GUIDE.md                    # Complete setup guide
├── content/
│   ├── topics.csv                    # 30-topic queue
│   ├── published.txt                 # Published log
│   ├── thumbnails/                   # Generated thumbnails
│   └── launch_scripts/               # 5 script packages
├── data/                             # Generated CSV data (gitignored)
├── scripts/
│   ├── fetch_fred.py                 # 25+ FRED series
│   ├── fetch_yfinance.py             # 35+ Yahoo tickers
│   ├── pick_next_topic.py            # Topic queue picker
│   ├── mark_published.py             # Marks topic done
│   ├── generate_thumbnail.py         # PIL thumbnails
│   └── get_token.py                  # OAuth flow
└── scenes/
    ├── library.py                    # Reusable components
    ├── test_scene.py                 # Quick test
    └── templates/                    # 5 scene templates
```

## 🎨 Scene Templates

| Template | Class | Topic Slug | Focus |
|----------|-------|------------|-------|
| S&P 500 Returns | `SP500Returns` | `sp500-returns` | $10K growth, drawdowns, DCA |
| Yield Curve | `YieldCurveInversion` | `yield-curve-inversion` | 10Y-2Y, recession signal |
| Inflation | `InflationBreakdown` | `inflation-cpi-vs-pce` | CPI vs PCE, Fed target |
| Sector Rotation | `SectorRotation` | `sector-rotation` | Heatmap, relative strength |
| FOMC Preview | `FedMeeting` | `fed-meeting-preview` | Dot plot, scenarios |

## 🔧 Customization

- **Add topics**: Edit `content/topics.csv`
- **New scenes**: Copy a template in `scenes/templates/`
- **Branding**: Modify `scenes/library.py` (colors) or `scripts/generate_thumbnail.py`
- **Schedule**: Edit `.github/workflows/daily.yml` cron

## 📊 Data Sources (All Free)

- **FRED**: 25+ series (CPI, yields, unemployment, money supply, housing, GDP)
- **Yahoo Finance**: 35+ tickers (indices, sectors, factors, bonds, commodities, mega-caps)
- **Manual**: Fed dot plots, CME FedWatch, ETF flows (input as CSV)

## ⚠️ Important

- **Never commit** `token.json` or `client_secret.json` (in `.gitignore`)
- **YouTube quota**: ~1,600 units/upload, 10,000/day = ~6 videos max
- **First run**: Test locally before pushing to GitHub Actions

## 📖 Full Documentation

See [SETUP_GUIDE.md](SETUP_GUIDE.md) for complete step-by-step setup, troubleshooting, and scaling options.

---

**Built for zero-cost, hands-off daily finance content.**