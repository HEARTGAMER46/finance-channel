"""
Corporate Earnings Scene - Reel (9:16)
Topic: S&P 500 Earnings Growth Turning Positive
"""

from manim import *
from scenes.templates.reel_templates import ReelDataPoint as CorporateEarnings

if __name__ == "__main__":
    scene = CorporateEarnings()
    scene.render()