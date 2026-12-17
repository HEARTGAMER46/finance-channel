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
METADATA_TEMPLATES = {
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
        "category_id": "27",  # Education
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
    "sector_rotation": {
        "title": "Money Rotating Out of Tech Into These 3 Sectors 🔄",
        "description": """Sector rotation is happening. We analyze all 11 S&P sectors vs the S&P 500 to show where relative strength is building — and where it's fading.

📊 Data: Yahoo Finance (XLF, XLK, XLE, XLV, XLI, XLP, XLY, XLU, XLB, XLRE, XLC)
🔗 Sources in pinned comment

TIMESTAMPS:
0:00 - Sector Heatmap
2:00 - Relative to S&P 500
4:15 - Rotation Signals
6:30 - Current Setup
8:00 - What to Watch

#SectorRotation #StockMarket #ETFs #RelativeStrength #Investing #Finance""",
        "tags": ["sector rotation", "etfs", "relative strength", "stock market", "investing", "sectors", "xlf", "xlk", "xle"],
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
    privacy_status: str = "private",  # "private", "unlisted", "public"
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