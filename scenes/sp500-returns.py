"""
sp500-returns scene wrapper.
"""

from manim import *
from scenes.templates.sp500_returns import SP500Returns as _Base


class SP500Returns(_Base):
    """Wrapper so Manim can discover this scene class in this module."""
    pass
