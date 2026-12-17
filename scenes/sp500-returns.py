"""
S&P 500 Returns Scene - Long Form (16:9)
Topic: What $10K in S&P 500 Is Worth Today
"""

from manim import *
from scenes.templates.sp500_returns import SP500Returns

if __name__ == "__main__":
    scene = SP500Returns()
    scene.render()