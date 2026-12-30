"""
sector-rotation scene wrapper.
"""

from manim import *
from scenes.templates.sector_rotation import SectorRotation as _Base


class SectorRotation(_Base):
    """Wrapper so Manim can discover this scene class in this module."""
    pass
