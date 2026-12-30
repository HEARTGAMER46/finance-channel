#!/usr/bin/env python3
"""
Generate YouTube thumbnails for finance videos.
Uses PIL/Pillow (free, no API keys needed).
Supports both long-form (1280x720) and Shorts/Reels (1080x1920).
"""
import os
import sys
import textwrap
import argparse
import yaml
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

# Add parent to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent))

# Color palette (finance-themed)
COLORS = {
    "bg_dark": "#0D1117",
    "bg_card": "#161B22",
    "accent_green": "#238636",
    "accent_red": "#DA3633",
    "accent_blue": "#58A6FF",
    "accent_yellow": "#D29922",
    "accent_purple": "#A371F7",
    "text_primary": "#E6EDF3",
    "text_secondary": "#8B949E",
    "text_muted": "#484F58",
    "border": "#30363D",
    "white": "#FFFFFF",
}

TOPIC_STYLES = {
    "macro": {"accent": COLORS["accent_blue"], "icon": "📊"},
    "markets": {"accent": COLORS["accent_green"], "icon": "📈"},
    "investing": {"accent": COLORS["accent_yellow"], "icon": "💰"},
    "stocks": {"accent": COLORS["accent_purple"], "icon": "🏢"},
    "crypto": {"accent": COLORS["accent_red"], "icon": "₿"},
    "tech": {"accent": COLORS["accent_blue"], "icon": "🤖"},
}

FORMATS = {
    "long": {"width": 1280, "height": 720, "title_font_size": 72, "title_wrap": 22, "line_height": 84},
    "reel": {"width": 1080, "height": 1920, "title_font_size": 80, "title_wrap": 16, "line_height": 96},
}

THUMB_DIR = Path(__file__).parent.parent / "content" / "thumbnails"
THUMB_DIR.mkdir(parents=True, exist_ok=True)


def load_topics():
    """Load topics from topics.yaml (primary) and topics.csv (fallback)."""
    topics = []

    # Try topics.yaml first (has 22 categories)
    topics_yaml = Path(__file__).parent.parent / "content" / "topics.yaml"
    if topics_yaml.exists():
        with open(topics_yaml, "r", encoding="utf-8") as f:
            data = yaml.safe_load(f)
            for cat in data.get("categories", []):
                # Map template to format
                template = cat.get("template", "data_point")
                fmt = "reel" if template in ["data_point", "myth_buster", "fed_watch", "unemployment_claims", "sector_spotlight"] else "long"
                topics.append({
                    "slug": cat["id"],
                    "title": cat["name"],
                    "category": "macro",  # default, could be enhanced
                    "format": fmt,
                })

    # Fallback to topics.csv for additional entries
    topics_csv = Path(__file__).parent.parent / "content" / "topics.csv"
    if topics_csv.exists():
        import csv
        with open(topics_csv, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for row in reader:
                # Avoid duplicates
                if not any(t["slug"] == row["slug"] for t in topics):
                    topics.append({
                        "slug": row["slug"],
                        "title": row["title"],
                        "category": row.get("category", "macro"),
                        "format": row.get("format", "long"),
                    })

    return topics


def get_font(size, bold=False):
    """Get system font with fallback."""
    font_paths = [
        # Windows
        "C:/Windows/Fonts/segoeui.ttf",
        "C:/Windows/Fonts/segoeuib.ttf",
        "C:/Windows/Fonts/arial.ttf",
        "C:/Windows/Fonts/arialbd.ttf",
        # Linux
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",
        # macOS
        "/System/Library/Fonts/Helvetica.ttc",
    ]
    for path in font_paths:
        if os.path.exists(path):
            try:
                return ImageFont.truetype(path, size)
            except Exception:
                continue
    return ImageFont.load_default()


def draw_rounded_rect(draw, xy, radius, fill, outline=None, width=0):
    """Draw rounded rectangle."""
    draw.rounded_rectangle(xy, radius, fill=fill, outline=outline, width=width)


def create_thumbnail(slug, title, category="macro", fmt="long", data_point=None, change_pct=None):
    """Generate a thumbnail for a given topic."""
    style = TOPIC_STYLES.get(category, TOPIC_STYLES["macro"])
    accent = style["accent"]
    fmt_config = FORMATS[fmt]

    WIDTH, HEIGHT = fmt_config["width"], fmt_config["height"]
    title_font_size = fmt_config["title_font_size"]
    title_wrap = fmt_config["title_wrap"]
    line_height = fmt_config["line_height"]

    img = Image.new("RGB", (WIDTH, HEIGHT), COLORS["bg_dark"])
    draw = ImageDraw.Draw(img)

    # Subtle gradient background
    for y in range(HEIGHT):
        ratio = y / HEIGHT
        r = int(13 + (22 - 13) * ratio)
        g = int(17 + (27 - 17) * ratio)
        b = int(23 + (34 - 23) * ratio)
        draw.line([(0, y), (WIDTH, y)], fill=(r, g, b))

    # Top accent bar
    draw.rectangle([0, 0, WIDTH, 6], fill=accent)

    # Left accent stripe
    draw.rectangle([0, 0, 8, HEIGHT], fill=accent)

    # Category badge (top-left)
    badge_font = get_font(28, bold=True)
    badge_text = category.upper()
    badge_bbox = draw.textbbox((0, 0), badge_text, font=badge_font)
    badge_w = badge_bbox[2] - badge_bbox[0] + 32
    badge_h = badge_bbox[3] - badge_bbox[1] + 16
    badge_x, badge_y = 40, 30
    draw_rounded_rect(draw, [badge_x, badge_y, badge_x + badge_w, badge_y + badge_h], 8, fill=accent)
    draw.text((badge_x + 16, badge_y + 8), badge_text, font=badge_font, fill=COLORS["white"])

    # Format badge (top-right)
    fmt_font = get_font(22, bold=True)
    fmt_text = "SHORTS" if fmt == "reel" else "LONG FORM"
    fmt_bbox = draw.textbbox((0, 0), fmt_text, font=fmt_font)
    fmt_w = fmt_bbox[2] - fmt_bbox[0] + 24
    fmt_h = fmt_bbox[3] - fmt_bbox[1] + 12
    fmt_x, fmt_y = WIDTH - fmt_w - 30, 30
    draw_rounded_rect(draw, [fmt_x, fmt_y, fmt_x + fmt_w, fmt_y + fmt_h], 6, fill=COLORS["bg_card"], outline=accent, width=2)
    draw.text((fmt_x + 12, fmt_y + 6), fmt_text, font=fmt_font, fill=accent)

    # Main title (centered, large)
    title_font = get_font(title_font_size, bold=True)
    wrapped = textwrap.wrap(title, width=title_wrap)
    total_h = len(wrapped) * line_height
    start_y = (HEIGHT - total_h) // 2 - 40

    for i, line in enumerate(wrapped):
        bbox = draw.textbbox((0, 0), line, font=title_font)
        tw = bbox[2] - bbox[0]
        tx = (WIDTH - tw) // 2
        ty = start_y + i * line_height

        # Shadow
        draw.text((tx + 3, ty + 3), line, font=title_font, fill=(0, 0, 0, 180))
        # Main text
        draw.text((tx, ty), line, font=title_font, fill=COLORS["text_primary"])

    # Data point highlight (if provided)
    if data_point:
        data_font = get_font(max(48, title_font_size - 24), bold=True)
        data_text = data_point
        bbox = draw.textbbox((0, 0), data_text, font=data_font)
        dw = bbox[2] - bbox[0] + 40
        dh = bbox[3] - bbox[1] + 24
        dx = (WIDTH - dw) // 2
        dy = start_y + total_h + 40

        draw_rounded_rect(draw, [dx, dy, dx + dw, dy + dh], 16, fill=COLORS["bg_card"], outline=accent, width=3)
        draw.text((dx + 20, dy + 12), data_text, font=data_font, fill=accent)

    # Change percentage (if provided)
    if change_pct is not None:
        change_font = get_font(42, bold=True)
        change_color = COLORS["accent_green"] if change_pct >= 0 else COLORS["accent_red"]
        prefix = "+" if change_pct >= 0 else ""
        change_text = f"{prefix}{change_pct:.1f}%"
        bbox = draw.textbbox((0, 0), change_text, font=change_font)
        cw = bbox[2] - bbox[0] + 32
        ch = bbox[3] - bbox[1] + 16
        cx = (WIDTH - cw) // 2
        cy = HEIGHT - 150

        draw_rounded_rect(draw, [cx, cy, cx + cw, cy + ch], 8, fill=change_color)
        draw.text((cx + 16, cy + 8), change_text, font=change_font, fill=COLORS["white"])

    # Channel branding (bottom-right)
    brand_font = get_font(24, bold=True)
    brand_text = "THECAPITALCOLLECTOR"
    bbox = draw.textbbox((0, 0), brand_text, font=brand_font)
    bw = bbox[2] - bbox[0] + 20
    bh = bbox[3] - bbox[1] + 12
    bx, by = WIDTH - bw - 30, HEIGHT - bh - 30
    draw_rounded_rect(draw, [bx, by, bx + bw, by + bh], 6, fill=COLORS["bg_card"], outline=COLORS["border"], width=1)
    draw.text((bx + 10, by + 6), brand_text, font=brand_font, fill=COLORS["text_secondary"])

    # Subtle grid pattern overlay
    grid_img = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    grid_draw = ImageDraw.Draw(grid_img)
    step = 80 if fmt == "long" else 100
    for x in range(0, WIDTH, step):
        grid_draw.line([(x, 0), (x, HEIGHT)], fill=(255, 255, 255, 3), width=1)
    for y in range(0, HEIGHT, step):
        grid_draw.line([(0, y), (WIDTH, y)], fill=(255, 255, 255, 3), width=1)
    img = Image.alpha_composite(img.convert("RGBA"), grid_img).convert("RGB")

    # Save
    output_path = THUMB_DIR / f"{slug}.png"
    img.save(output_path, "PNG", quality=95)
    print(f"[OK] Thumbnail saved: {output_path} ({fmt})")
    return output_path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--topic", help="Single topic slug to generate")
    parser.add_argument("--scene", help="Scene class (unused, for compatibility)")
    parser.add_argument("--format", choices=["long", "reel"], default="long")
    parser.add_argument("--output", help="Output path (optional)")
    args = parser.parse_args()

    topics = load_topics()

    if not topics:
        print("[ERROR] No topics found in topics.yaml or topics.csv")
        sys.exit(1)

    if args.topic:
        # Single topic
        for topic in topics:
            if topic["slug"] == args.topic:
                fmt = args.format if args.format != "long" else topic["format"]
                create_thumbnail(topic["slug"], topic["title"], topic["category"], fmt)
                return
        print(f"[ERROR] Topic '{args.topic}' not found")
        sys.exit(1)
    else:
        # Batch generate all
        for topic in topics:
            create_thumbnail(topic["slug"], topic["title"], topic["category"], topic["format"])


if __name__ == "__main__":
    main()