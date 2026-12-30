#!/usr/bin/env python3
"""
One-time OAuth flow to get YouTube refresh token.
Run this ONCE locally, then add the refresh token to GitHub Secrets.
"""

import os
import json
import ssl

# Globally disable SSL certificate verification for this local script run
ssl._create_default_https_context = ssl._create_unverified_context

# Also disable SSL verification for requests library (used by google-auth)
import requests
requests.packages.urllib3.disable_warnings()
# Monkey-patch requests to not verify SSL
original_request = requests.Session.request
def unverified_request(self, *args, **kwargs):
    kwargs['verify'] = False
    return original_request(self, *args, **kwargs)
requests.Session.request = unverified_request

from google_auth_oauthlib.flow import InstalledAppFlow
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# YouTube Data API v3 scope
SCOPES = ["https://www.googleapis.com/auth/youtube.upload"]

CLIENT_ID = os.getenv("YT_CLIENT_ID")
CLIENT_SECRET = os.getenv("YT_CLIENT_SECRET")

if not CLIENT_ID or not CLIENT_SECRET:
    print("ERROR: Set YT_CLIENT_ID and YT_CLIENT_SECRET in .env file")
    print("Get them from: https://console.cloud.google.com/apis/credentials")
    exit(1)

# This must match the redirect URI in your OAuth credential settings
REDIRECT_URI = "http://localhost:8080/"

def main():
    print("=" * 60)
    print("YouTube OAuth Token Generator")
    print("=" * 60)
    print()
    print("This will open a browser window for you to authorize access.")
    print("Make sure you're logged into the Google account that owns the channel.")
    print()

    # Create flow
    flow = InstalledAppFlow.from_client_config(
        {
            "installed": {
                "client_id": CLIENT_ID,
                "client_secret": CLIENT_SECRET,
                "redirect_uris": [REDIRECT_URI],
                "auth_uri": "https://accounts.google.com/o/oauth2/auth",
                "token_uri": "https://oauth2.googleapis.com/token",
            }
        },
        scopes=SCOPES,
    )

    # Run local server flow
    flow.redirect_uri = REDIRECT_URI
    credentials = flow.run_local_server(port=8080, open_browser=True)

    # Save credentials
    token_data = {
        "refresh_token": credentials.refresh_token,
        "client_id": credentials.client_id,
        "client_secret": credentials.client_secret,
        "token_uri": credentials.token_uri,
        "scopes": credentials.scopes,
    }

    # Save to .env for local testing (replace any existing token line)
    env_path = Path(__file__).parent.parent / ".env"
    lines = env_path.read_text().splitlines() if env_path.exists() else []
    out, seen = [], False
    for line in lines:
        if line.startswith("YT_REFRESH_TOKEN="):
            if not seen:
                out.append(f"YT_REFRESH_TOKEN={credentials.refresh_token}")
                seen = True
            continue
        out.append(line)
    if not seen:
        out.append(f"YT_REFRESH_TOKEN={credentials.refresh_token}")
    env_path.write_text("\n".join(out) + "\n")

    print()
    print("=" * 60)
    print("SUCCESS! Your refresh token has been saved to .env")
    print("=" * 60)
    print()
    print("NEXT STEP: Add this to GitHub Secrets:")
    print()
    print(f"  YT_REFRESH_TOKEN={credentials.refresh_token}")
    print()
    print("Go to: https://github.com/YOUR_USERNAME/YOUR_REPO/settings/secrets/actions")
    print("Click 'New repository secret' and add each:")
    print("  YT_CLIENT_ID")
    print("  YT_CLIENT_SECRET")
    print("  YT_REFRESH_TOKEN")
    print("  FRED_API_KEY")
    print("  ALPHA_VANTAGE_KEY (optional)")
    print()
    print("Keep the refresh token SECRET - it grants access to your channel!")
    print("=" * 60)

    return 0


if __name__ == "__main__":
    exit(main())