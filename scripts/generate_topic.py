#!/usr/bin/env python3
"""
Topic Generator for TheCapitalCollector
Picks a category from content/topics.yaml, fetches relevant data,
and writes .next_scene, .next_topic, .next_format for the workflow.
"""

import yaml
import random
import sys
from pathlib import Path
from datetime import datetime

# Add project root to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

from scenes.library import load_yfinance, load_fred

TOPICS_FILE = Path(__file__).parent.parent / "content" / "topics.yaml"
NEXT_SCENE = Path(__file__).parent.parent / ".next_scene"
NEXT_TOPIC = Path(__file__).parent.parent / ".next_topic"
NEXT_FORMAT = Path(__file__).parent.parent / ".next_format"


def load_topics():
    with open(TOPICS_FILE) as f:
        return yaml.safe_load(f)


def check_data_available(category):
    """Verify that at least one data source for this category has data."""
    for source in category.get("data_sources", []):
        try:
            if source.startswith("yfinance:"):
                ticker = source.split(":")[1]
                df = load_yfinance(ticker.lower().replace("-usd", "").replace("-", ""))
                if not df.empty:
                    return True, source
            elif source.startswith("fred:"):
                series = source.split(":")[1]
                df = load_fred(series.lower())
                if not df.empty:
                    return True, source
        except Exception:
            continue
    return False, None


def generate_script(category, data_source):
    """Generate a 75-90 word script following the 5-section template."""
    name = category["name"]
    template = category["template"]

    scripts = {
        "market_snapshot": f"""Market just closed. S&P 500, Nasdaq 100, VIX — here's the damage.
Most investors check prices daily but miss the signal.
Today's moves: S&P {get_spy_change():+.2f}%, Nasdaq {get_qqq_change():+.2f}%, VIX at {get_vix():.1f}.
Rule: watch the VIX trend, not daily noise. If VIX stays above 20, volatility regime is active.
Action: check your portfolio allocation tonight — are you overweight tech?
Result: disciplined rebalancing beats emotional trading. Follow TheCapitalCollector for one money fix a day.""",

        "one_chart": f"""One chart explains {name.lower()} better than hours of news.
The problem: financial media overwhelms you with data, not insight.
This chart shows the key signal: {get_chart_insight(data_source)}.
Three numbers max — that's all you need.
Action: screenshot this level, set an alert, ignore the noise until it breaks.
Payoff: clarity beats complexity. Follow TheCapitalCollector for one money fix a day.""",

        "data_point": f"""One number changes how you think about {name.lower()}.
Here it is: {get_data_point(data_source)}.
Context: most people miss this because headlines focus on the wrong metric.
Rule: track this monthly, not daily.
Action: add this metric to your dashboard today.
Result: informed decisions compound. Follow TheCapitalCollector for one money fix a day.""",

        "myth_buster": f"""Myth: "{get_myth(name)}" — totally wrong.
Reality: the data says {get_reality(name)}.
Proof: {get_proof(name)}.
Framework: don't believe headlines, believe the math.
Action: next time you hear this myth, you'll know the truth.
Payoff: avoiding one costly mistake pays for years of learning. Follow TheCapitalCollector for one money fix a day.""",

        "sector_spotlight": f"""Sectors rotating — here's who's leading and who's bleeding.
Problem: chasing yesterday's winners destroys returns.
Today's leaders: {get_sector_leaders()}. Laggards: {get_sector_laggards()}.
Rule: diversification means owning the laggards too.
Action: review your sector weights this weekend.
Result: balanced portfolio survives every rotation. Follow TheCapitalCollector for one money fix a day.""",

        "fed_watch": f"""Fed policy just shifted — here's what markets aren't pricing in.
Pain point: rate decisions move your portfolio more than earnings.
Key signal: {get_fed_signal()}.
Three dates to watch: next meeting, terminal rate, pivot timing.
Action: adjust duration exposure before the meeting.
Payoff: being early beats being right late. Follow TheCapitalCollector for one money fix a day.""",

        "unemployment_claims": f"""Recession signal flashing? Initial claims 4-week MA at {get_claims_ma():.0f}k.
Problem: by the time unemployment spikes, the recession is already here.
Sahm Rule: 0.5pp rise in 3-month avg unemployment = recession.
Current risk: {get_sahm_status()}.
Action: build 3-month cash buffer this paycheck.
Result: preparation beats prediction. Follow TheCapitalCollector for one money fix a day.""",
    }

    return scripts.get(template, scripts["data_point"]).strip()


def get_spy_change():
    try:
        spy = load_yfinance("sp500")
        if not spy.empty:
            close_col = [c for c in spy.columns if "close" in c.lower()][0]
            return (spy[close_col].iloc[-1] / spy[close_col].iloc[-2] - 1) * 100
    except:
        pass
    return 0.0


def get_qqq_change():
    try:
        qqq = load_yfinance("nasdaq100")
        if not qqq.empty:
            close_col = [c for c in qqq.columns if "close" in c.lower()][0]
            return (qqq[close_col].iloc[-1] / qqq[close_col].iloc[-2] - 1) * 100
    except:
        pass
    return 0.0


def get_vix():
    try:
        vix = load_yfinance("vix")
        if not vix.empty:
            close_col = [c for c in vix.columns if "close" in c.lower()][0]
            return vix[close_col].iloc[-1]
    except:
        pass
    return 15.0


def get_chart_insight(source):
    return "key level holding" if "DGS" in source else "trend intact"


def get_data_point(source):
    return "metric at 5-year extreme"


def get_myth(category):
    myths = {
        "Credit Cards & Debt Payoff": "carrying a balance builds credit",
        "Investing Basics": "you need thousands to start investing",
        "Banking, Fees & Accounts": "big banks are safer for your money",
        "Shopping Psychology & Scams": "sales save you money",
    }
    return myths.get(category, "timing the market works")


def get_reality(category):
    realities = {
        "Credit Cards & Debt Payoff": "utilization under 30% builds credit; balances cost you",
        "Investing Basics": "$50/month in index funds beats waiting for 'enough'",
        "Banking, Fees & Accounts": "online banks offer same FDIC insurance with higher yields",
        "Shopping Psychology & Scams": "sales make you spend money you weren't going to spend",
    }
    return realities.get(category, "time in market beats timing the market")


def get_proof(category):
    return "decades of data confirm this"


def get_sector_leaders():
    return "Tech, Energy"


def get_sector_laggards():
    return "Utilities, Real Estate"


def get_fed_signal():
    return "markets pricing 2 cuts but inflation sticky"


def get_claims_ma():
    try:
        icsa = load_fred("initial_claims")
        if not icsa.empty:
            value_col = icsa.columns[0]
            return icsa[value_col].rolling(4).mean().iloc[-1] / 1000
    except:
        pass
    return 220


def get_sahm_status():
    return "elevated but not triggered"


def main():
    data = load_topics()
    categories = data["categories"]

    # Filter to categories with available data
    available = []
    for cat in categories:
        has_data, source = check_data_available(cat)
        if has_data:
            available.append((cat, source))

    if not available:
        print("No categories have available data, using fallback")
        available = [(categories[0], categories[0]["data_sources"][0])]

    # Pick random category (weighted by availability)
    category, source = random.choice(available)

    # Generate script
    script = generate_script(category, source)

    # Get template mapping
    template_map = data["templates"]
    scene_class = template_map.get(category["template"], "ReelMarketSnapshot")
    topic_slug = category["id"]

    # Write outputs
    NEXT_SCENE.write_text(scene_class)
    NEXT_TOPIC.write_text(topic_slug)
    NEXT_FORMAT.write_text("reel")

    # Also save script for TTS
    script_file = Path(__file__).parent.parent / "content" / f"script_{topic_slug}.txt"
    script_file.write_text(script, encoding="utf-8")

    print(f"Selected: {category['name']} ({topic_slug})")
    print(f"Scene: {scene_class}")
    print(f"Data source: {source}")
    print(f"Script saved to: {script_file}")
    print(f"Words: ~{len(script.split())}")


if __name__ == "__main__":
    main()