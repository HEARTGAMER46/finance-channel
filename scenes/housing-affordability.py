"""
Housing Affordability Scene - Reel (9:16)
Topic: Housing Affordability at 40-Year Lows
"""

from manim import *
from scenes.templates.reel_templates import ReelDataPoint as HousingAffordability

if __name__ == "__main__":
    scene = HousingAffordability()
    scene.render()