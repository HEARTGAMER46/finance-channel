"""
Industrial Production Scene - Reel (9:16)
Topic: Manufacturing in Contraction: ISM < 50
"""

from manim import *
from scenes.templates.reel_templates import ReelDataPoint as IndustrialProduction

if __name__ == "__main__":
    scene = IndustrialProduction()
    scene.render()