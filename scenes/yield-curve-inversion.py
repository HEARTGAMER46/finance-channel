"""
yield-curve-inversion scene wrapper.
"""

from manim import *
from scenes.templates.yield_curve import YieldCurveInversion as _Base


class YieldCurveInversion(_Base):
    """Wrapper so Manim can discover this scene class in this module."""
    pass
