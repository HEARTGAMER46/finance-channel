"""
Yield Curve Steepening Scene - Reel (9:16)
Topic: Bear Steepener: Long Yields Rising Faster
"""

from manim import *
from scenes.templates.reel_templates import ReelOneChart as YieldCurveSteepening

if __name__ == "__main__":
    scene = YieldCurveSteepening()
    scene.render()