"""
Inflation CPI vs PCE Scene - Long Form (16:9)
Topic: CPI vs PCE: What the Fed Actually Watches
"""

from manim import *
from scenes.templates.inflation_breakdown import InflationBreakdown

if __name__ == "__main__":
    scene = InflationBreakdown()
    scene.render()