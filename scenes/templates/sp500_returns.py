"""
S&P 500 Historical Returns Template
Topic: "What $10,000 in the S&P 500 Would Be Worth Today"
Data: FRED SP500 or Yahoo ^GSPC
"""

from manim import *
from scenes.library import *
import pandas as pd
import numpy as np


class SP500Returns(FinanceScene):
    def construct(self):
        # Load data
        spy = load_yfinance("sp500")
        if spy.empty:
            self.show_no_data("sp500")
            return

        close_col = [c for c in spy.columns if "close" in c.lower()][0]
        spy = spy[[close_col]].rename(columns={close_col: "close"}).dropna()

        # Calculate returns for different periods
        latest = spy["close"].iloc[-1]
        year_ago = spy["close"].iloc[-252] if len(spy) > 252 else spy["close"].iloc[0]
        decade_ago = spy["close"].iloc[-2520] if len(spy) > 2520 else spy["close"].iloc[0]

        ytd_return = (latest / spy["close"].iloc[-1]) - 1 if len(spy) > 1 else 0
        one_year = (latest / year_ago) - 1
        ten_year = (latest / decade_ago) - 1
        ten_year_annual = (1 + ten_year) ** (1/10) - 1

        # $10k growth
        initial = 10000
        value_1y = initial * (1 + one_year)
        value_10y = initial * (1 + ten_year)

        # ========== INTRO ==========
        self.show_intro(
            "What $10,000 in the S&P 500 Is Worth Today",
            "The power of compounding over 1, 5, 10, and 20 years"
        )

        # ========== SECTION 1: Current Level ==========
        title1 = SectionTitle("Where We Are Now", "S&P 500 Level")
        title1.to_edge(UP, buff=0.4)
        title1.animate_in(self)

        current_chart = FinanceLineChart(
    spy.tail(252),
    color=FinanceColors.CHART_BLUE,
    stroke_width=2.5,
    animate=False,
    run_time=2,
        )
        current_chart.shift(DOWN * 0.2)
        self.add(current_chart)

        # Key metrics
        metrics = VGroup(
            LowerThird("Current Level", "", f"{latest:,.2f}", FinanceColors.ACCENT_BLUE),
            LowerThird("1-Year Return", "", f"{one_year:+.2%}", FinanceColors.ACCENT_GREEN if one_year > 0 else FinanceColors.ACCENT_RED),
            LowerThird("10-Year Annualized", "", f"{ten_year_annual:+.2%}", FinanceColors.ACCENT_PURPLE),
        ).arrange(DOWN, buff=0.3).to_edge(DOWN, buff=0.5)

        for m in metrics:
            m.animate_in(self, "bottom", 0.3)

        self.wait(2)
        self.play(FadeOut(title1), FadeOut(current_chart), FadeOut(metrics))

        # ========== SECTION 2: $10K Growth ==========
        title2 = SectionTitle("The $10,000 Experiment", "How much would you have?")
        title2.to_edge(UP, buff=0.4)
        title2.animate_in(self)

        # Bar chart comparison
        periods = ["Start", "1 Year", "5 Years", "10 Years", "20 Years"]
        # Approximate values (replace with real calc if you have data)
        values = [10000, value_1y, 10000 * 1.7, value_10y, 10000 * 6.5]

        bar_chart = FinanceBarChart(
            categories=periods,
            values=values,
            colors=[FinanceColors.CHART_BLUE] + [FinanceColors.CHART_GREEN] * 4,
            show_values=False,
        )
        bar_chart.scale_to_fit_height(4.8)
        bar_chart.to_edge(DOWN, buff=0.5)
        self.add(bar_chart)
        bar_chart.animate_in(self)

        # Value labels
        labels = VGroup()
        for i, (period, val) in enumerate(zip(periods, values)):
            label = Text(f"${val:,.0f}", font_size=22, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)
            label.next_to(bar_chart.bars[i], UP, buff=0.15)
            labels.add(label)
        self.play(FadeIn(labels, shift=UP * 0.1), run_time=0.5)

        self.wait(2)
        self.play(FadeOut(title2), FadeOut(bar_chart), FadeOut(labels))

        # ========== SECTION 3: Rolling Returns ==========
        title3 = SectionTitle("Rolling Returns Matter", "Best & worst 10-year periods")
        title3.to_edge(UP, buff=0.4)
        title3.animate_in(self)

        # Calculate rolling 10-year returns
        spy["rolling_10y"] = spy["close"].pct_change(2520)
        rolling = spy["rolling_10y"].dropna() * 100

        if not rolling.empty:
            best = rolling.max()
            worst = rolling.min()
            median = rolling.median()

            # Distribution chart (simplified as bars)
            hist_data = np.histogram(rolling, bins=15)
            dist_chart = FinanceBarChart(
                categories=[f"{b:.1f}%" for b in hist_data[1][:-1]],
                values=hist_data[0].tolist(),
                colors=[FinanceColors.CHART_GREEN if b > 0 else FinanceColors.CHART_RED for b in hist_data[1][:-1]],
            )
            dist_chart.scale(0.7)
            self.add(dist_chart)
            dist_chart.animate_in(self, run_time=1.5)

            stats = VGroup(
                LowerThird("Best 10-Year", "Annualized", f"{best:.1f}%", FinanceColors.ACCENT_GREEN),
                LowerThird("Worst 10-Year", "Annualized", f"{worst:.1f}%", FinanceColors.ACCENT_RED),
                LowerThird("Median 10-Year", "Annualized", f"{median:.1f}%", FinanceColors.ACCENT_BLUE),
            ).arrange(DOWN, buff=0.2).to_edge(DOWN, buff=0.5)

            for s in stats:
                s.animate_in(self, "bottom", 0.2)

            self.wait(2)
            self.play(FadeOut(title3), FadeOut(dist_chart), FadeOut(stats))
        else:
            self.play(FadeOut(title3))

        # ========== OUTRO ==========
        self.show_outro(
            "Time in the Market > Timing the Market",
            "Subscribe for daily finance visualizations!",
            "@YourChannel"
        )


# ============================================================
# HELPER METHODS (add to FinanceScene or keep here)
# ============================================================
def show_no_data(self, ticker: str):
    msg = Text(f"No data for {ticker}. Run fetch script first.", font_size=36, color=FinanceColors.ACCENT_RED)
    self.play(Write(msg))
    self.wait(2)


def show_intro(self, title: str, subtitle: str):
    t = Text(title, font_size=48, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)
    s = Text(subtitle, font_size=28, color=FinanceColors.TEXT_SECONDARY)
    VGroup(t, s).arrange(DOWN, buff=0.3)
    self.play(Write(t), run_time=1)
    self.play(FadeIn(s, shift=UP*0.3), run_time=0.5)
    self.wait(1)
    self.play(FadeOut(VGroup(t, s)))


def show_outro(self, main: str, cta: str, handle: str):
    m = Text(main, font_size=40, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)
    c = Text(cta, font_size=28, color=FinanceColors.ACCENT_BLUE)
    h = Text(handle, font_size=24, color=FinanceColors.TEXT_SECONDARY)
    VGroup(m, c, h).arrange(DOWN, buff=0.4)
    self.play(Write(m), run_time=1)
    self.play(FadeIn(c, shift=UP*0.3), run_time=0.5)
    self.play(FadeIn(h, shift=UP*0.3), run_time=0.5)
    self.wait(2)


# Monkey-patch for this scene
SP500Returns.show_no_data = show_no_data
SP500Returns.show_intro = show_intro
SP500Returns.show_outro = show_outro