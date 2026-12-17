"""
VIX Volatility Scene - Reel (9:16)
Topic: VIX Spikes Above 20: Buy the Dip?
"""

from manim import *
from scenes.templates.reel_templates import ReelDataPoint as VIXVolatility

if __name__ == "__main__":
    scene = VIXVolatility()
    scene.render()