#!/usr/bin/env python3
"""
Upload video to YouTube using YouTube Data API v3.
Run manually or via GitHub Actions.
"""

import os
import sys
import argparse
import json
from pathlib import Path
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from googleapiclient.errors import HttpError
from dotenv import load_dotenv

load_dotenv()

SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]
API_SERVICE_NAME = "youtube"
API_VERSION = "v3"

# Video metadata templates by topic
# Keys must match topic slugs from topics.yaml (22 categories) and topics.csv
METADATA_TEMPLATES = {
    # topics.yaml categories (22)
    "stock_market_analysis": {
        "title": "Stock Market Analysis: S&P 500, Nasdaq & VIX Levels 📈",
        "description": """Daily stock market breakdown covering S&P 500, Nasdaq, Dow Jones, and volatility. Where are we in the cycle?

📊 Data: Yahoo Finance (^GSPC, ^IXIC, ^DJI, ^VIX)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Market Overview
1:30 - S&P 500 Levels
3:15 - Nasdaq & Tech
5:00 - VIX & Volatility
7:00 - Key Levels to Watch

#StockMarket #SP500 #Nasdaq #VIX #Investing #TechnicalAnalysis""",
        "tags": ["stock market", "sp500", "nasdaq", "vix", "investing", "technical analysis", "market analysis", "trading"],
        "category_id": "27",
    },
    "personal_finance": {
        "title": "Personal Finance: Rates, Jobs & Your Money 💰",
        "description": """How Fed rates and unemployment affect your wallet. The data behind your financial decisions.

📊 Data: FRED (FEDFUNDS, UNRATE), Yahoo Finance (^GSPC)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Rate Impact on Savings
2:00 - Job Market & Income
4:30 - Debt Strategy
6:15 - Action Items

#PersonalFinance #MoneyManagement #InterestRates #Unemployment #FinancialPlanning""",
        "tags": ["personal finance", "money management", "interest rates", "unemployment", "financial planning", "budgeting", "savings", "debt"],
        "category_id": "27",
    },
    "crypto_bitcoin": {
        "title": "Bitcoin vs Gold: Digital Gold or Speculation? ₿",
        "description": """Bitcoin and gold correlation analysis. Is BTC really digital gold or just risk-on asset?

📊 Data: Yahoo Finance (BTC-USD, GLD)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - BTC vs Gold Chart
2:15 - Correlation Breakdown
4:30 - Institutional Flows
6:45 - What History Shows

#Bitcoin #Gold #Crypto #DigitalAssets #Investing #BTC""",
        "tags": ["bitcoin", "crypto", "gold", "digital assets", "investing", "btc", "cryptocurrency", "store of value"],
        "category_id": "27",
    },
    "banking_economy": {
        "title": "Fed Watch: Rate Decision Impact on Banking 🏛️",
        "description": """FOMC meeting breakdown: dot plot, rate path, and what it means for banks and lending.

📊 Data: FRED (FEDFUNDS, ICSA)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Current Rate Path
1:45 - Dot Plot Analysis
3:30 - Bank Lending Impact
5:15 - Credit Conditions
7:00 - What to Watch

#FederalReserve #FOMC #Banking #InterestRates #Economy #RateDecision""",
        "tags": ["federal reserve", "fomc", "banking", "interest rates", "economy", "rate decision", "lending", "credit"],
        "category_id": "27",
    },
    "wealth_building": {
        "title": "Wealth Building Myths: What Actually Works 💡",
        "description": """Debunking common wealth building myths with data. Passive income, compounding, and the path to financial freedom.

📊 Data: Yahoo Finance (^GSPC, ^DJI), FRED (UNRATE)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Myth 1: You Need High Income
2:00 - Myth 2: Timing the Market
4:15 - The Real Wealth Formula
6:30 - Compounding in Action
8:00 - Your Action Plan

#WealthBuilding #PassiveIncome #Compounding #FinancialFreedom #Investing #MythBusting""",
        "tags": ["wealth building", "passive income", "compounding", "financial freedom", "investing", "myth busting", "long term investing", "wealth"],
        "category_id": "27",
    },
    "financial_education": {
        "title": "Investment Strategies: What the Data Shows 📚",
        "description": """Evidence-based investing strategies. Factor investing, diversification, and what academic research actually proves.

📊 Data: Yahoo Finance (^GSPC, ^IXIC), FRED (FEDFUNDS)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Factor Investing Basics
2:15 - Value vs Growth Data
4:30 - International Diversification
6:45 - Low-Cost Index Strategy
8:15 - Implementation

#FinancialEducation #InvestingStrategies #FactorInvesting #Diversification #IndexFunds #EvidenceBased""",
        "tags": ["financial education", "investment strategies", "factor investing", "diversification", "index funds", "evidence based investing", "value investing", "growth investing"],
        "category_id": "27",
    },
    "budgeting_paycheck": {
        "title": "Paycheck Budgeting: The 50/30/20 Reality Check 💵",
        "description": """Does the 50/30/20 rule work in today's economy? Real data on spending, savings rates, and better frameworks.

📊 Data: Yahoo Finance (^GSPC), FRED (UNRATE)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - The 50/30/20 Rule
1:45 - Real Spending Data
3:30 - Inflation Impact
5:15 - Better Budget Frameworks
7:00 - Your Next Steps

#Budgeting #Paycheck #PersonalFinance #MoneyManagement #SavingsRate #Inflation""",
        "tags": ["budgeting", "paycheck", "personal finance", "money management", "savings rate", "inflation", "50/30/20", "financial planning"],
        "category_id": "27",
    },
    "saving_emergency": {
        "title": "Emergency Fund: How Much Do You Really Need? 🛡️",
        "description": """Data-driven emergency fund sizing. PCE inflation, job loss risk, and the true cost of being unprepared.

📊 Data: FRED (PCEPI, UNRATE)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - The 3-6 Month Rule
1:30 - Inflation Adjusted Needs
3:15 - Job Loss Probability
5:00 - High Yield Savings Options
6:45 - Building Your Fund

#EmergencyFund #Savings #PersonalFinance #Inflation #FinancialSecurity #HighYieldSavings""",
        "tags": ["emergency fund", "savings", "personal finance", "inflation", "financial security", "high yield savings", "pce", "job loss"],
        "category_id": "27",
    },
    "credit_cards_debt": {
        "title": "Credit Card Debt: The Avalanche vs Snowball Truth 💳",
        "description": """Mathematical breakdown of debt payoff methods. Why avalanche wins, but psychology matters too.

📊 Data: FRED (ICSA, UNRATE)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Avalanche vs Snowball Math
2:00 - Interest Rate Impact
3:45 - Behavioral Factors
5:30 - Balance Transfer Strategy
7:00 - Freedom Timeline

#CreditCards #DebtPayoff #AvalancheMethod #SnowballMethod #PersonalFinance #DebtFree""",
        "tags": ["credit cards", "debt payoff", "avalanche method", "snowball method", "personal finance", "debt free", "interest rates", "balance transfer"],
        "category_id": "27",
    },
    "credit_scores": {
        "title": "Credit Score Secrets: What Actually Moves the Needle 📊",
        "description": """FICO factors broken down by weight. The data behind 800+ scores and common myths debunked.

📊 Data: FRED (UNRATE)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - FICO Factor Weights
1:45 - Payment History Reality
3:30 - Utilization Sweet Spot
5:15 - Age of Credit Impact
7:00 - Score Boosting Tactics

#CreditScore #FICO #CreditRepair #PersonalFinance #FinancialLiteracy #CreditTips""",
        "tags": ["credit score", "fico", "credit repair", "personal finance", "financial literacy", "credit tips", "credit utilization", "payment history"],
        "category_id": "27",
    },
    "investing_basics": {
        "title": "Investing Basics: Start Here, Not There 🎯",
        "description": """The only investing basics that matter. Time in market > timing market. Data proves it.

📊 Data: Yahoo Finance (^GSPC, ^IXIC, ^DJI)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Why Index Funds Win
2:15 - Time in Market Data
4:00 - Dollar Cost Averaging
5:45 - Fee Impact Over 30 Years
7:30 - Your First Portfolio

#InvestingBasics #IndexFunds #DollarCostAveraging #TimeInMarket #BeginnerInvesting #ETFs""",
        "tags": ["investing basics", "index funds", "dollar cost averaging", "time in market", "beginner investing", "etfs", "compound interest", "long term investing"],
        "category_id": "27",
    },
    "retirement": {
        "title": "Retirement Math: The 4% Rule Under Fire 🏖️",
        "description": """Does the 4% withdrawal rule still work? Sequence of returns risk, inflation, and modern portfolio data.

📊 Data: FRED (UNRATE), Yahoo Finance (^GSPC)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - The 4% Rule Origin
1:45 - Sequence Risk Reality
3:30 - Inflation Adjusted Returns
5:15 - Flexible Withdrawal Strategy
7:00 - Your Number

#Retirement #4PercentRule #FIRE #FinancialIndependence #WithdrawalStrategy #SequenceRisk""",
        "tags": ["retirement", "4% rule", "fire", "financial independence", "withdrawal strategy", "sequence risk", "safe withdrawal rate", "retirement planning"],
        "category_id": "27",
    },
    "us_taxes": {
        "title": "Tax Efficiency: Keep More of Your Returns 💸",
        "description": """Tax-loss harvesting, asset location, and Roth conversion ladders. The math behind keeping Uncle Sam's share minimal.

📊 Data: FRED (UNRATE), Yahoo Finance (^GSPC)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Asset Location Strategy
2:00 - Tax-Loss Harvesting Math
3:45 - Roth Conversion Ladder
5:30 - Capital Gains Planning
7:15 - Your Tax Alpha

#Taxes #TaxEfficiency #TaxLossHarvesting #RothIRA #CapitalGains #AssetLocation #WealthBuilding""",
        "tags": ["taxes", "tax efficiency", "tax loss harvesting", "roth ira", "capital gains", "asset location", "wealth building", "tax planning"],
        "category_id": "27",
    },
    "side_hustles": {
        "title": "Side Hustle Reality: Data vs Hype 💼",
        "description": """Real earnings data for popular side hustles. Gig economy, freelancing, and what actually pays.

📊 Data: FRED (UNRATE)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Gig Economy Earnings
1:45 - Freelance Rate Data
3:30 - Time vs Money Tradeoff
5:15 - Scalable vs Linear Income
7:00 - Best Options by Skill

#SideHustle #ExtraIncome #GigEconomy #Freelancing #PassiveIncome #Entrepreneurship #SideBusiness""",
        "tags": ["side hustle", "extra income", "gig economy", "freelancing", "passive income", "entrepreneurship", "side business", "multiple income streams"],
        "category_id": "27",
    },
    "banking_fees": {
        "title": "Bank Fees: The Hidden Wealth Destroyer 🏦",
        "description": """Overdraft, ATM, maintenance fees — how much they cost over a lifetime. Better banking alternatives.

📊 Data: FRED (UNRATE, ICSA)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Fee Breakdown by Type
1:30 - Lifetime Cost Calculator
3:15 - Free Banking Options
4:45 - High Yield Alternatives
6:30 - Switch Checklist

#BankFees #Banking #PersonalFinance #HighYieldSavings #OverdraftFees #FreeBanking #MoneyTips""",
        "tags": ["bank fees", "banking", "personal finance", "high yield savings", "overdraft fees", "free banking", "money tips", "atm fees"],
        "category_id": "27",
    },
    "renting_homes": {
        "title": "Rent vs Buy: The Math in Today's Market 🏠",
        "description": """Rent vs buy calculator with current rates, prices, and appreciation data. The decision framework.

📊 Data: FRED (UNRATE, FEDFUNDS)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Price-to-Rent Ratio
1:45 - Interest Rate Impact
3:30 - Hidden Ownership Costs
5:15 - Opportunity Cost of Down Payment
7:00 - Decision Framework

#RentVsBuy #Housing #RealEstate #MortgageRates #PersonalFinance #HomeBuying #Renting""",
        "tags": ["rent vs buy", "housing", "real estate", "mortgage rates", "personal finance", "home buying", "renting", "price to rent ratio"],
        "category_id": "27",
    },
    "cars_insurance": {
        "title": "Car Insurance: Are You Overpaying? 🚗",
        "description": """Insurance premium data, coverage optimization, and the factors that actually lower your rate.

📊 Data: Yahoo Finance (^GSPC)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Average Premium by State
1:30 - Coverage You Need vs Don't
3:15 - Discount Stacking Strategy
5:00 - When to Shop Rates
6:30 - Claims Impact

#CarInsurance #AutoInsurance #Insurance #PersonalFinance #SaveMoney #InsuranceTips #Coverage""",
        "tags": ["car insurance", "auto insurance", "insurance", "personal finance", "save money", "insurance tips", "coverage", "premiums"],
        "category_id": "27",
    },
    "shopping_psychology": {
        "title": "Shopping Psychology: Why You Overspend 🛍️",
        "description": """Retail tricks, dopamine loops, and the data on impulse buying. How to hack your own brain.

📊 Data: FRED (PCEPI), Yahoo Finance (^GSPC)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Retail Manipulation Tactics
1:45 - Dopamine & Spending
3:30 - Impulse Buy Statistics
5:15 - Mental Accounting Tricks
7:00 - Conscious Spending System

#ShoppingPsychology #BehavioralFinance #ImpulseBuying #MoneyMindset #ConsumerBehavior #Overspending #FinancialPsychology""",
        "tags": ["shopping psychology", "behavioral finance", "impulse buying", "money mindset", "consumer behavior", "overspending", "financial psychology", "dopamine"],
        "category_id": "27",
    },
    "couples_family": {
        "title": "Money & Marriage: The Conversation You Need 💑",
        "description": """Financial compatibility, joint vs separate accounts, and the data on money fights. Building wealth together.

📊 Data: FRED (UNRATE), Yahoo Finance (^GSPC)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Money Fight Statistics
1:45 - Joint vs Separate Data
3:30 - Financial Intimacy Steps
5:15 - Kids & Money Lessons
7:00 - Family Wealth Plan

#CouplesFinance #MarriageAndMoney #JointAccounts #FinancialCompatibility #FamilyFinance #KidsAndMoney #MoneyTalks""",
        "tags": ["couples finance", "marriage and money", "joint accounts", "financial compatibility", "family finance", "kids and money", "money talks", "financial intimacy"],
        "category_id": "27",
    },
    "student_loans": {
        "title": "Student Loans: Payoff Strategy for 2024 🎓",
        "description": """SAVE plan, forgiveness updates, and the math on refinancing vs federal benefits. Your optimal path.

📊 Data: FRED (UNRATE)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Current Forgiveness Status
1:45 - SAVE Plan Breakdown
3:30 - Refinance vs Federal
5:15 - Tax Bomb Reality
7:00 - Your Decision Tree

#StudentLoans #StudentLoanForgiveness #SAVEPlan #Refinancing #DebtPayoff #CollegeCosts #FinancialAid""",
        "tags": ["student loans", "student loan forgiveness", "save plan", "refinancing", "debt payoff", "college costs", "financial aid", "education debt"],
        "category_id": "27",
    },
    "sector_rotation": {
        "title": "Sector Rotation: Where Smart Money Is Moving 🔄",
        "description": """All 11 S&P sectors ranked by relative strength. Tech fading, energy rising — the rotation signal.

📊 Data: Yahoo Finance (XLF, XLK, XLE, XLV, XLI, XLP, XLY, XLU, XLB, XLRE, XLC)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Sector Heatmap
2:00 - Relative Strength Rankings
4:15 - Rotation Signals
6:30 - Current Setup
8:00 - Positioning Ideas

#SectorRotation #StockMarket #ETFs #RelativeStrength #Investing #Sectors #SectorETFs #MarketAnalysis""",
        "tags": ["sector rotation", "etfs", "relative strength", "stock market", "investing", "sectors", "sector etfs", "market analysis", "xlf", "xlk", "xle"],
        "category_id": "27",
    },

    # Existing entries (kept for backward compatibility with topics.csv slugs)
    "sp500_returns": {
        "title": "What $10,000 in the S&P 500 Is Worth Today 📈",
        "description": """Ever wonder what $10,000 invested in the S&P 500 would be worth today? We break down the actual returns over 1, 5, 10, and 20 years — including the best and worst periods historically.

📊 Data Sources: FRED, Yahoo Finance
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - The $10K Experiment
1:30 - Where We Are Now
3:15 - 1, 5, 10, 20 Year Returns
5:45 - Rolling Returns Analysis
8:20 - Key Takeaways

#SP500 #Investing #CompoundInterest #FinanceEducation #StockMarket""",
        "tags": ["sp500", "investing", "compound interest", "stock market", "finance education", "returns", "portfolio", "long term investing"],
        "category_id": "27",
    },
    "yield_curve": {
        "title": "Yield Curve Inversion: Recession Signal Flashing 🚨",
        "description": """The 10Y-2Y yield curve has inverted. Every recession since 1955 was preceded by this signal. Here's what history says about timing, magnitude, and what to watch instead of panicking.

📊 Data: FRED (DGS10, DGS2, T10Y2Y)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Current Curve Status
1:45 - Spread History
3:30 - Inversion → Recession Timeline
6:15 - What This Time Could Mean
8:45 - Key Takeaways

#YieldCurve #Recession #Bonds #FederalReserve #Economy #Finance""",
        "tags": ["yield curve", "recession", "bonds", "federal reserve", "economy", "treasury", "inversion", "10y2y"],
        "category_id": "27",
    },
    "inflation_breakdown": {
        "title": "CPI vs PCE: What the Fed Actually Watches 📉",
        "description": """Headline CPI dropped but the Fed doesn't care. Here's why Core PCE is the real target, what "supercore" means, and the 5 metrics Powell actually watches before cutting rates.

📊 Data: FRED (CPIAUCSL, CPILFESL, PCEPI, PCPI)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Four Inflation Measures
2:15 - CPI Components Breakdown
4:30 - Month-over-Month Trends
6:45 - Fed's Dashboard
8:30 - What This Means for Rates

#Inflation #CPI #PCE #FederalReserve #InterestRates #Economy #Finance""",
        "tags": ["inflation", "cpi", "pce", "federal reserve", "interest rates", "core inflation", "economy", "jerome powell"],
        "category_id": "27",
    },
    "fed_meeting": {
        "title": "FOMC Meeting Preview: What Powell Will Say Tomorrow 🏛️",
        "description": """Fed decision day is here. We break down the dot plot, market-implied rates, and the three questions that will move markets — cut size, terminal rate, and Powell's tone.

📊 Data: FRED (FEDFUNDS), CME FedWatch
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Current Rate Path
1:30 - Dot Plot Analysis
3:45 - Market vs Fed Expectations
5:30 - Three Key Questions
7:15 - How to Trade It

#FOMC #FederalReserve #InterestRates #JeromePowell #RateDecision #Finance #Economy""",
        "tags": ["fomc", "federal reserve", "interest rates", "jerome powell", "rate decision", "dot plot", "fed funds", "monetary policy"],
        "category_id": "27",
    },
}

DEFAULT_METADATA = {
    "title": "Finance Daily: Market Update",
    "description": """Daily finance visualization covering markets, economy, and investing.

📊 Data sources in pinned comment
🔔 Subscribe for daily updates!

#Finance #Markets #Investing #Economy""",
    "tags": ["finance", "markets", "investing", "economy", "stocks", "bonds"],
    "category_id": "27",
}


def get_authenticated_service():
    """Build YouTube service with OAuth credentials."""
    client_id = os.getenv("YT_CLIENT_ID")
    client_secret = os.getenv("YT_CLIENT_SECRET")
    refresh_token = os.getenv("YT_REFRESH_TOKEN")

    if not all([client_id, client_secret, refresh_token]):
        raise ValueError("Missing YouTube credentials in environment variables")

    credentials = Credentials(
        token=None,
        refresh_token=refresh_token,
        client_id=client_id,
        client_secret=client_secret,
        token_uri="https://oauth2.googleapis.com/token",
        scopes=SCOPES,
    )

    # Refresh if needed
    if credentials.expired:
        credentials.refresh(Request())

    return build(API_SERVICE_NAME, API_VERSION, credentials=credentials)


def get_metadata(topic_slug: str) -> dict:
    """Get metadata for topic, with fallback to default."""
    return METADATA_TEMPLATES.get(topic_slug, DEFAULT_METADATA).copy()


def upload_video(
    video_path: str,
    thumbnail_path: str = None,
    topic_slug: str = "",
    privacy_status: str = "public",  # "private", "unlisted", "public"
    publish_at: str = None,  # ISO 8601 for scheduled publish
) -> dict:
    """Upload video to YouTube."""

    youtube = get_authenticated_service()
    metadata = get_metadata(topic_slug)

    body = {
        "snippet": {
            "title": metadata["title"],
            "description": metadata["description"],
            "tags": metadata["tags"],
            "categoryId": metadata["category_id"],
            "defaultLanguage": "en",
            "defaultAudioLanguage": "en",
        },
        "status": {
            "privacyStatus": privacy_status,
            "selfDeclaredMadeForKids": False,
        },
    }

    if publish_at:
        body["status"]["publishAt"] = publish_at
        body["status"]["privacyStatus"] = "private"  # Required for scheduling

    # Upload video
    media = MediaFileUpload(video_path, chunksize=-1, resumable=True, mimetype="video/mp4")

    request = youtube.videos().insert(
        part=",".join(body.keys()),
        body=body,
        media_body=media,
    )

    print(f"Uploading: {metadata['title']}")
    response = None
    while response is None:
        status, response = request.next_chunk()
        if status:
            print(f"  Progress: {int(status.progress() * 100)}%")

    video_id = response["id"]
    print(f"✅ Video uploaded: https://youtube.com/watch?v={video_id}")

    # Upload thumbnail
    if thumbnail_path and os.path.exists(thumbnail_path):
        try:
            youtube.thumbnails().set(
                videoId=video_id,
                media_body=MediaFileUpload(thumbnail_path, mimetype="image/png"),
            ).execute()
            print("✅ Thumbnail uploaded")
        except HttpError as e:
            print(f"⚠️ Thumbnail upload failed: {e}")

    # Add to playlist (optional)
    # playlist_id = os.getenv("YT_PLAYLIST_ID")
    # if playlist_id:
    #     youtube.playlistItems().insert(
    #         part="snippet",
    #         body={
    #             "snippet": {
    #                 "playlistId": playlist_id,
    #                 "resourceId": {"kind": "youtube#video", "videoId": video_id},
    #             }
    #         },
    #     ).execute()

    return {"video_id": video_id, "url": f"https://youtube.com/watch?v={video_id}", **metadata}


def main():
    parser = argparse.ArgumentParser(description="Upload video to YouTube")
    parser.add_argument("--video", required=True, help="Path to video file")
    parser.add_argument("--thumbnail", help="Path to thumbnail image")
    parser.add_argument("--topic", default="", help="Topic slug for metadata template")
    parser.add_argument("--privacy", default="private", choices=["private", "unlisted", "public"])
    parser.add_argument("--schedule", help="Schedule publish time (ISO 8601, e.g., 2024-12-17T13:00:00Z)")
    args = parser.parse_args()

    if not os.path.exists(args.video):
        print(f"ERROR: Video not found: {args.video}")
        sys.exit(1)

    try:
        result = upload_video(
            video_path=args.video,
            thumbnail_path=args.thumbnail,
            topic_slug=args.topic,
            privacy_status=args.privacy,
            publish_at=args.schedule,
        )
        print(json.dumps(result, indent=2))
    except HttpError as e:
        print(f"❌ YouTube API error: {e}")
        sys.exit(1)
    except Exception as e:
        print(f"❌ Error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()