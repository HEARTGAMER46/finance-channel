"""
vix-volatility scene wrapper.
"""

from manim import *
from scenes.templates.reel_templates import ReelDataPoint as _Base


class VIXVolatility(_Base):
    """Wrapper so Manim can discover this scene class in this module."""
    pass
