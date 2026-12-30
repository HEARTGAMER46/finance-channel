"""
inflation-cpi-vs-pce scene wrapper.
"""

from manim import *
from scenes.templates.inflation_breakdown import InflationBreakdown as _Base


class InflationBreakdown(_Base):
    """Wrapper so Manim can discover this scene class in this module."""
    pass
