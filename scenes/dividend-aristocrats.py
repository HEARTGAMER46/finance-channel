"""
Dividend Aristocrats Scene - Reel (9:16)
Topic: Dividend Aristocrats Beating S&P in 2024
"""

from manim import *
from scenes.templates.reel_templates import ReelDataPoint as DividendAristocrats

if __name__ == "__main__":
    scene = DividendAristocrats()
    scene.render()