"""
fed-meeting-preview scene wrapper.
"""

from manim import *
from scenes.templates.fed_meeting import FedMeeting as _Base


class FedMeeting(_Base):
    """Wrapper so Manim can discover this scene class in this module."""
    pass
