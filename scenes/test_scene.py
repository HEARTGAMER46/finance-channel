"""
Test scene to verify Manim + library setup works.
Run: manim -ql scenes/test_scene.py TestScene
"""

from manim import *
from scenes.library import *


class TestScene(FinanceScene):
    def construct(self):
        # Title
        title = SectionTitle("Setup Test", "Manim + Library Working")
        title.animate_in(self)
        self.wait(1)
        self.play(FadeOut(title))

        # Test 1: Line Chart with dummy data
        import pandas as pd
        import numpy as np

        dates = pd.date_range("2020-01-01", periods=100, freq="D")
        values = 100 + np.cumsum(np.random.randn(100) * 0.5)
        df = pd.DataFrame({"date": dates, "value": values}).set_index("date")

        chart = FinanceLineChart(
            df,
            color=FinanceColors.CHART_BLUE,
            stroke_width=3,
            animate=True,
            run_time=2,
        )
        chart.shift(UP * 0.5)
        self.add(chart)
        self.wait(1)

        # Test 2: Lower Third
        lower = LowerThird(
            "S&P 500",
            "Real-time Level",
            "4,783.25  +0.82%",
            metric_color=FinanceColors.ACCENT_GREEN,
        )
        lower.to_edge(DOWN, buff=1)
        lower.animate_in(self, direction="bottom")
        self.wait(1)

        # Test 3: Bar Chart
        bar_chart = FinanceBarChart(
            categories=["Tech", "Healthcare", "Financials", "Energy", "Consumer"],
            values=[28.5, 13.2, 11.8, 4.1, 10.5],
            colors=[
                FinanceColors.CHART_BLUE,
                FinanceColors.CHART_GREEN,
                FinanceColors.CHART_PURPLE,
                FinanceColors.CHART_ORANGE,
                FinanceColors.CHART_TEAL,
            ],
            animate=True,
            run_time=1.5,
        )
        bar_chart.shift(DOWN * 0.5)
        self.play(FadeOut(chart), FadeOut(lower))
        self.add(bar_chart)
        self.wait(1)

        # Test 4: Table
        table = FinanceTable(
            headers=["Metric", "Value", "Change"],
            rows=[
                ["S&P 500", "4,783.25", "+0.82%"],
                ["NASDAQ", "15,123.40", "+1.15%"],
                ["VIX", "14.23", "-5.2%"],
                ["10Y Yield", "4.18%", "+3bps"],
            ],
            col_widths=[3, 2.5, 2],
        )
        table.scale(0.7)
        self.play(FadeOut(bar_chart), FadeIn(table))
        self.wait(1)

        # Test 5: Logo Reveal
        logo = Text("FINANCE DAILY", font_size=64, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)
        self.play(FadeOut(table))
        self.play(Write(logo), run_time=1)
        self.play(logo.animate.scale(1.05), run_time=0.3)
        self.play(logo.animate.scale(1/1.05), run_time=0.3)
        self.wait(0.5)

        # Watermark test
        self.add_watermark("@TestChannel")
        self.add_timestamp("December 2024")

        self.wait(1)


class QuickRenderTest(FinanceScene):
    """Minimal scene for fastest render test."""
    def construct(self):
        text = Text("Manim Works!", font_size=48, color=FinanceColors.ACCENT_GREEN)
        self.play(Write(text), run_time=1)
        self.wait(0.5)