#!/usr/bin/env python3
"""
Mark a topic as published by adding its slug to published.txt
"""

import argparse
from pathlib import Path

ROOT = Path(__file__).parent.parent
PUBLISHED_FILE = ROOT / "content" / "published.txt"


def main():
    parser = argparse.ArgumentParser(description="Mark topic as published")
    parser.add_argument("--topic", required=True, help="Topic slug to mark as published")
    args = parser.parse_args()

    published = set()
    if PUBLISHED_FILE.exists():
        with open(PUBLISHED_FILE) as f:
            published = {line.strip() for line in f if line.strip()}

    if args.topic not in published:
        published.add(args.topic)
        with open(PUBLISHED_FILE, "w") as f:
            for slug in sorted(published):
                f.write(f"{slug}\n")
        print(f"Marked {args.topic} as published")
    else:
        print(f"{args.topic} already published")


if __name__ == "__main__":
    main()