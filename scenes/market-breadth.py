"""
Market Breadth Scene - Reel (9:16)
Topic: Market Breadth Deteriorating: Few Stocks Leading
"""

from manim import *
from scenes.templates.reel_templates import ReelDataPoint as MarketBreadth

if __name__ == "__main__":
    scene = MarketBreadth()
    scene.render()