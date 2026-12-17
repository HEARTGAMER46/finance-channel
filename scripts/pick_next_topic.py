#!/usr/bin/env python3
"""
Pick the next topic to render from the queue.
Reads content/topics.csv, finds first unpublished topic matching format, writes scene name to .next_scene and topic to .next_topic
"""

import csv
import argparse
from pathlib import Path

ROOT = Path(__file__).parent.parent
TOPICS_FILE = ROOT / "content" / "topics.csv"
PUBLISHED_FILE = ROOT / "content" / "published.txt"


def load_published() -> set:
    """Load set of already published topic slugs."""
    if PUBLISHED_FILE.exists():
        with open(PUBLISHED_FILE) as f:
            return {line.strip() for line in f if line.strip()}
    return set()


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--format", choices=["reel", "long"], default="long")
    args = parser.parse_args()

    published = load_published()

    if not TOPICS_FILE.exists():
        print("ERROR: topics.csv not found")
        # Fallback to test scene
        with open(ROOT / ".next_scene", "w") as f:
            f.write("TestScene")
        with open(ROOT / ".next_topic", "w") as f:
            f.write("test")
        with open(ROOT / ".next_format", "w") as f:
            f.write(args.format)
        return

    with open(TOPICS_FILE, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            slug = row["slug"].strip()
            topic_format = row.get("format", "long").strip()
            if slug and slug not in published and topic_format == args.format:
                scene_class = row["scene_class"].strip()
                print(f"Next topic: {slug} ({scene_class}) [{args.format}]")
                with open(ROOT / ".next_scene", "w") as sf:
                    sf.write(scene_class)
                with open(ROOT / ".next_topic", "w") as tf:
                    tf.write(slug)
                with open(ROOT / ".next_format", "w") as ff:
                    ff.write(args.format)
                return

    # All published for this format - loop back to first of this format
    print(f"All {args.format} topics published, looping...")
    with open(TOPICS_FILE, newline="") as f:
        reader = csv.DictReader(f)
        for row in reader:
            topic_format = row.get("format", "long").strip()
            if topic_format == args.format:
                with open(ROOT / ".next_scene", "w") as sf:
                    sf.write(row["scene_class"].strip())
                with open(ROOT / ".next_topic", "w") as tf:
                    tf.write(row["slug"].strip())
                with open(ROOT / ".next_format", "w") as ff:
                    ff.write(args.format)
                return


if __name__ == "__main__":
    main()