"""
Fiscal Deficit Scene - Reel (9:16)
Topic: US Deficit 7% of GDP: Sustainable?
"""

from manim import *
from scenes.templates.reel_templates import ReelDataPoint as FiscalDeficit

if __name__ == "__main__":
    scene = FiscalDeficit()
    scene.render()