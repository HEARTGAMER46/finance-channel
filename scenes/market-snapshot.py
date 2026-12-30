"""
market-snapshot scene wrapper.
"""

from manim import *
from scenes.templates.reel_templates import ReelMarketSnapshot as _Base


class ReelMarketSnapshot(_Base):
    """Wrapper so Manim can discover this scene class in this module."""
    pass