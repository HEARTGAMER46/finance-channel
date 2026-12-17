"""
Put/Call Ratio Scene - Reel (9:16)
Topic: Put/Call Ratio Spike: Fear or Hedging?
"""

from manim import *
from scenes.templates.reel_templates import ReelDataPoint as PutCallRatio

if __name__ == "__main__":
    scene = PutCallRatio()
    scene.render()