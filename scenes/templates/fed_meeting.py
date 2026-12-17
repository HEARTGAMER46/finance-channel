"""
Fed Meeting Preview/Recap Template
Topic: "Fed Decision Tomorrow - Here's Exactly What to Watch"
Data: FRED FEDFUNDS, futures implied rates, economic projections
"""

from manim import *
from scenes.library import *
import pandas as pd
import numpy as np


class FedMeeting(FinanceScene):
    def construct(self):
        # Load data
        fed_funds = load_fred("fed_funds_rate")

        if fed_funds.empty:
            self.show_no_data("fed funds rate")
            return

        current_rate = get_latest_value(fed_funds)

        # ========== INTRO ==========
        self.show_intro(
            "FOMC Meeting Preview",
            f"Current Rate: {current_rate:.2f}%  |  Next Decision: [DATE]"
        )

        # ========== SECTION 1: Rate Path ==========
        SectionTitle("Fed Funds Rate History", "Where we've been").animate_in(self)

        rate_chart = FinanceLineChart(
            fed_funds.tail(2520),  # ~10 years
            color=FinanceColors.CHART_BLUE,
            stroke_width=2,
            animate=True,
            run_time=2,
        )
        rate_chart.shift(UP * 0.3)
        self.add(rate_chart)

        current_label = LowerThird(
            "Current Fed Funds",
            "Effective Rate",
            f"{current_rate:.2f}%",
            FinanceColors.ACCENT_BLUE,
        )
        current_label.to_edge(DOWN, buff=0.5)
        current_label.animate_in(self, "bottom")
        self.wait(2)
        self.play(FadeOut(rate_chart), FadeOut(current_label))

        # ========== SECTION 2: Dot Plot (Simplified) ==========
        SectionTitle("Dot Plot Projection", "Where FOMC members see rates").animate_in(self)

        # Simulated dot plot data (replace with actual SEP data)
        years = ["2024", "2025", "2026", "Longer Run"]
        median_dots = [4.9, 3.9, 3.1, 2.5]  # Example
        range_dots = [
            (4.4, 5.4),
            (3.4, 4.4),
            (2.6, 3.6),
            (2.0, 3.0),
        ]

        # Create dot plot
        dot_group = VGroup()
        for i, (year, median, (low, high)) in enumerate(zip(years, median_dots, range_dots)):
            year_label = Text(year, font_size=20, color=FinanceColors.TEXT_SECONDARY)
            year_label.move_to(rate_chart.axes.c2p(i, -0.5)) if hasattr(rate_chart, 'axes') else year_label.shift(DOWN * 2 + LEFT * 4 + RIGHT * i * 2)

            # Range bar
            range_bar = Line(
                rate_chart.axes.c2p(i, low) if hasattr(rate_chart, 'axes') else DOWN * 2 + LEFT * 4 + RIGHT * i * 2 + UP * (low - 2),
                rate_chart.axes.c2p(i, high) if hasattr(rate_chart, 'axes') else DOWN * 2 + LEFT * 4 + RIGHT * i * 2 + UP * (high - 2),
                color=FinanceColors.TEXT_SECONDARY,
                stroke_width=3,
            )

            # Median dot
            median_dot = Dot(
                rate_chart.axes.c2p(i, median) if hasattr(rate_chart, 'axes') else DOWN * 2 + LEFT * 4 + RIGHT * i * 2 + UP * (median - 2),
                radius=0.1,
                color=FinanceColors.ACCENT_YELLOW,
            )
            median_label = Text(f"{median:.1f}%", font_size=16, color=FinanceColors.ACCENT_YELLOW, weight=BOLD)
            median_label.next_to(median_dot, UP, buff=0.2)

            dot_group.add(year_label, range_bar, median_dot, median_label)

        self.add(dot_group)
        self.wait(2)
        self.play(FadeOut(dot_group))

        # ========== SECTION 3: Market Implied ==========
        SectionTitle("Market Implied vs Fed Dots", "Fed funds futures pricing").animate_in(self)

        # Simplified - would need futures data
        market_implied = [4.9, 4.1, 3.5, 3.0]
        fed_dots = median_dots

        bar_chart = FinanceBarChart(
            categories=years,
            values=[m - f for m, f in zip(market_implied, fed_dots)],
            colors=[FinanceColors.CHART_GREEN if v > 0 else FinanceColors.CHART_RED for v in [m - f for m, f in zip(market_implied, fed_dots)]],
            animate=True,
            run_time=1.5,
        )
        bar_chart.scale(0.7)
        self.add(bar_chart)

        diff_label = Text("Positive = Market expects HIGHER rates than Fed", font_size=20, color=FinanceColors.TEXT_SECONDARY)
        diff_label.next_to(bar_chart, DOWN, buff=0.3)
        self.add(diff_label)

        self.wait(2)
        self.play(FadeOut(bar_chart), FadeOut(diff_label))

        # ========== SECTION 4: Key Decisions ==========
        SectionTitle("What We're Watching", "Three key questions").animate_in(self)

        questions = VGroup(
            Text("1. Will they cut? By 25 or 50 bps?", font_size=28, color=FinanceColors.TEXT_PRIMARY),
            Text("2. Updated dot plot: Higher or lower terminal rate?", font_size=28, color=FinanceColors.TEXT_PRIMARY),
            Text("3. Powell's press conference: Hawkish or dovish tone?", font_size=28, color=FinanceColors.ACCENT_BLUE, weight=BOLD),
        ).arrange(DOWN, buff=0.4, aligned_edge=LEFT)
        questions.shift(UP * 0.5)
        self.play(LaggedStart(*[FadeIn(q, shift=RIGHT*0.3) for q in questions], lag_ratio=0.3), run_time=2)
        self.wait(2)

        # ========== OUTRO ==========
        self.show_outro(
            "The Fed Is Data Dependent — So Are We",
            "Subscribe for daily finance visualizations!",
            "@YourChannel"
        )


FedMeeting.show_no_data = lambda self, t: self.play(Write(Text(f"No data for {t}. Run fetch_fred.py first.", font_size=36, color=FinanceColors.ACCENT_RED))) or self.wait(2)
FedMeeting.show_intro = lambda self, t, s: (
    self.play(Write(Text(t, font_size=48, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)), run_time=1),
    self.play(FadeIn(Text(s, font_size=28, color=FinanceColors.TEXT_SECONDARY).next_to(self.mobjects[-1], DOWN, buff=0.3), shift=UP*0.3), run_time=0.5),
    self.wait(1),
    self.play(FadeOut(self.mobjects[-1]), FadeOut(self.mobjects[-2]))
)
FedMeeting.show_outro = lambda self, m, c, h: (
    self.play(Write(Text(m, font_size=40, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)), run_time=1),
    self.play(FadeIn(Text(c, font_size=28, color=FinanceColors.ACCENT_BLUE).next_to(self.mobjects[-1], DOWN, buff=0.4), shift=UP*0.3), run_time=0.5),
    self.play(FadeIn(Text(h, font_size=24, color=FinanceColors.TEXT_SECONDARY).next_to(self.mobjects[-1], DOWN, buff=0.4), shift=UP*0.3), run_time=0.5),
    self.wait(2)
)