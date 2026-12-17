# Finance Channel - Complete Setup Guide (100% Free)

## 🎯 What This Builds
A fully automated YouTube channel that produces daily animated finance videos using:
- **Manim** (open source) for animations
- **GitHub Actions** (2,000 min/month free) for CI/CD
- **FRED API** (free) for economic data
- **Yahoo Finance** (free) for market data
- **YouTube Data API v3** (free quota) for uploads

---

## 📋 Prerequisites (All Free)

| Service | Cost | Sign Up |
|---------|------|---------|
| GitHub Account | Free | github.com |
| Google Cloud Project | Free tier | console.cloud.google.com |
| FRED API Key | Free | fred.stlouisfed.org/docs/api/api_key.html |
| Alpha Vantage (optional) | Free tier | alphavantage.co/support/#api-key |

---

## 🔧 Step-by-Step Setup

### 1. Google Cloud & YouTube API Setup

```bash
# 1. Go to console.cloud.google.com
# 2. Create new project: "finance-channel-automation"
# 3. Enable: YouTube Data API v3
# 4. Create OAuth 2.0 Credentials:
#    - Application type: Desktop app
#    - Name: "Finance Channel Upload"
# 5. Download credentials JSON → save as client_secret.json
```

**Configure OAuth Consent Screen:**
- User Type: External
- App name: "Finance Channel Automation"
- Authorized domains: (leave blank for localhost)
- Scopes: `https://www.googleapis.com/auth/youtube.upload`
- Test users: Add your Google email

### 2. Generate YouTube Refresh Token (One-Time Local Run)

```bash
# Clone repo first (see step 4), then:
cd finance-channel
pip install -r requirements.txt
python scripts/get_token.py
```

This opens browser → authorize → saves `token.json` with refresh token.

**Copy the refresh token from token.json** — you'll need it for GitHub secrets.

### 3. GitHub Repository Setup

```bash
# 1. Create new repo: "finance-channel" (public or private)
# 2. Push this entire folder structure to it
# 3. Go to Settings → Secrets and variables → Actions
# 4. Add these Repository Secrets:
```

**Required Secrets:**
| Secret Name | Value |
|-------------|-------|
| `YT_CLIENT_ID` | From OAuth credentials JSON |
| `YT_CLIENT_SECRET` | From OAuth credentials JSON |
| `YT_REFRESH_TOKEN` | From token.json after step 2 |
| `FRED_API_KEY` | From fred.stlouisfed.org |
| `ALPHA_VANTAGE_KEY` | Optional, from alphavantage.co |

### 4. Local Development & Testing

```bash
# Clone your repo
git clone https://github.com/YOUR_USERNAME/finance-channel.git
cd finance-channel

# Install dependencies
pip install -r requirements.txt

# Test data fetch
python scripts/fetch_fred.py
python scripts/fetch_yfinance.py

# Test topic picker
python scripts/pick_next_topic.py
# Check: content/current_topic.txt and content/current_scene.txt created

# Test render (quick test scene)
manim -pql scenes/test_scene.py TestScene

# Test full scene render (takes 2-5 min)
manim -pqh scenes/templates/sp500_returns.py SP500Returns

# Test thumbnail generation
python scripts/generate_thumbnail.py

# Test upload (dry run - won't actually upload)
python upload.py --dry-run
```

### 5. First Live Run

```bash
# 1. Commit and push to main
git add .
git commit -m "Initial commit: automated finance channel"
git push origin main

# 2. Go to GitHub Actions tab
# 3. Watch "Daily Finance Video" workflow run
# 4. Check YouTube Studio for uploaded video
```

---

## 📁 Repository Structure

```
finance-channel/
├── .github/workflows/daily.yml      # Daily automation (9 AM EST)
├── requirements.txt                  # Python deps
├── upload.py                         # YouTube upload script
├── SETUP_GUIDE.md                    # This file
├── content/
│   ├── topics.csv                    # 30-topic queue (slug, scene, title, etc.)
│   ├── published.txt                 # Auto-updated list of published slugs
│   ├── current_topic.txt             # Current video topic (written by picker)
│   ├── current_scene.txt             # Current scene class (written by picker)
│   ├── thumbnails/                   # Generated thumbnails (1280x720 PNG)
│   └── launch_scripts/               # 5 complete script packages
│       ├── 01_sp500_returns/
│       ├── 02_yield_curve/
│       ├── 03_inflation_breakdown/
│       ├── 04_sector_rotation/
│       └── 05_fed_meeting/
├── data/                             # Generated CSV data (gitignored)
├── scripts/
│   ├── fetch_fred.py                 # 25+ FRED series
│   ├── fetch_yfinance.py             # 35+ Yahoo tickers
│   ├── pick_next_topic.py            # Picks next unpublished topic
│   ├── mark_published.py             # Marks topic as done
│   ├── generate_thumbnail.py         # PIL-based thumbnail generator
│   └── get_token.py                  # One-time OAuth flow
└── scenes/
    ├── library.py                    # Reusable finance components
    ├── test_scene.py                 # Quick test scene
    └── templates/
        ├── sp500_returns.py          # S&P 500 returns template
        ├── yield_curve.py            # Yield curve inversion
        ├── inflation_breakdown.py    # CPI vs PCE
        ├── sector_rotation.py        # Sector rotation heatmap
        └── fed_meeting.py            # FOMC preview
```

---

## ⏰ Automation Schedule

**GitHub Actions runs daily at 9 AM EST (13:00 UTC):**

1. **Fetch Data** — FRED + Yahoo Finance → `data/*.csv`
2. **Pick Topic** — Reads `topics.csv`, finds first unpublished → writes `current_topic.txt`, `current_scene.txt`
3. **Generate Thumbnail** — PIL renders 1280x720 PNG → `content/thumbnails/{slug}.png`
4. **Render Video** — Manim renders 1080p60 MP4 → `output/{slug}.mp4`
5. **Upload to YouTube** — Title, description, tags, thumbnail, scheduled publish
6. **Mark Published** — Appends slug to `published.txt`, commits back to repo

**YouTube API Quota:** ~1,600 units/upload. Daily limit ~10,000 units = ~6 videos/day. We do 1/day = safe.

---

## 🎨 Customization

### Add New Topics
Edit `content/topics.csv`:
```csv
slug,scene_class,title,keywords,data_sources,hook,cta,category,evergreen
my-new-topic,SP500Returns,"My Custom Title","keywords","sources","hook text","CTA text","investing",true
```

### Create New Scene Template
1. Copy `scenes/templates/sp500_returns.py` → `scenes/templates/my_template.py`
2. Modify `construct()` method with your visualizations
3. Add data requirements to fetch scripts
4. Add topic to `topics.csv` with `scene_class: MyTemplate`

### Modify Branding
- Colors: `scenes/library.py` → `FinanceColors` class
- Thumbnail style: `scripts/generate_thumbnail.py` → `COLORS` dict
- Channel name: `upload.py` → `CHANNEL_NAME` constant

---

## 🐛 Troubleshooting

| Issue | Fix |
|-------|-----|
| Manim render fails | `pip install --upgrade manim` |
| FRED API 429 error | Add `time.sleep(0.1)` between requests in fetch_fred.py |
| YouTube upload 403 | Check OAuth scopes, refresh token expiry |
| GitHub Actions timeout | Reduce Manim quality (`-qm` instead of `-qh`) |
| No topic picked | Check `published.txt` vs `topics.csv` — all done? Add more topics |

---

## 📈 Scaling (Still Free)

| Need | Free Solution |
|------|---------------|
| More uploads/day | Request YouTube quota increase (form) |
| Longer videos | GitHub Actions self-hosted runner (your PC) |
| More data | Alpha Vantage free tier (25 req/day) |
| Better thumbnails | Canva free tier + manual upload |
| Analytics | YouTube Studio (free) |

---

## ✅ Quick Verification Checklist

- [ ] GitHub repo created and pushed
- [ ] Google Cloud project with YouTube Data API v3 enabled
- [ ] OAuth credentials created (Desktop app)
- [ ] `get_token.py` run locally → `token.json` created
- [ ] 5 GitHub secrets added
- [ ] `fetch_fred.py` runs without error
- [ ] `fetch_yfinance.py` runs without error
- [ ] `pick_next_topic.py` creates `current_topic.txt`
- [ ] `manim -pql scenes/test_scene.py TestScene` renders
- [ ] `generate_thumbnail.py` creates PNGs in `content/thumbnails/`
- [ ] GitHub Actions workflow runs green
- [ ] Video appears in YouTube Studio

---

## 🎉 You're Live!

Once the first video uploads successfully, the channel runs **completely hands-free** every day at 9 AM EST. You only need to:
- Add topics to `content/topics.csv` occasionally
- Monitor GitHub Actions for failures (rare)
- Request YouTube quota increase if scaling beyond 6/day

**Total monthly cost: $0** — everything runs on free tiers.