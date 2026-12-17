"""
Yield Curve Inversion Template
Topic: "The Yield Curve Just Inverted - What History Says Happens Next"
Data: FRED DGS10, DGS2, T10Y2Y
"""

from manim import *
from scenes.library import *
import pandas as pd
import numpy as np


class YieldCurveInversion(FinanceScene):
    def construct(self):
        # Load data
        dgs10 = load_fred("treasury_10y")
        dgs2 = load_fred("treasury_2y")
        spread = load_fred("yield_curve_10y2y")

        if spread.empty:
            self.show_no_data("yield curve")
            return

        # Current values
        current_spread = get_latest_value(spread)
        current_10y = get_latest_value(dgs10)
        current_2y = get_latest_value(dgs2)

        inverted = current_spread < 0

        # ========== INTRO ==========
        self.show_intro(
            "The Yield Curve Inversion Signal",
            "Every recession since 1955 was preceded by this" if inverted else "It's flashing warning signs again"
        )

        # ========== SECTION 1: Current Curve ==========
        SectionTitle("Today's Yield Curve", f"10Y: {current_10y:.2f}%  |  2Y: {current_2y:.2f}%  |  Spread: {current_spread:+.2f}%").animate_in(self)

        # Build curve points
        maturities = [0.25, 0.5, 1, 2, 3, 5, 7, 10, 20, 30]  # months/years
        # We only have 2Y and 10Y, interpolate
        yields = [
            current_2y * 0.3,   # 3M approx
            current_2y * 0.5,   # 6M
            current_2y * 0.8,   # 1Y
            current_2y,         # 2Y
            current_2y + (current_10y - current_2y) * 0.2,  # 3Y
            current_2y + (current_10y - current_2y) * 0.5,  # 5Y
            current_2y + (current_10y - current_2y) * 0.7,  # 7Y
            current_10y,        # 10Y
            current_10y + 0.3,  # 20Y
            current_10y + 0.5,  # 30Y
        ]

        curve_chart = FinanceLineChart(
            pd.DataFrame({"maturity": maturities, "yield": yields}),
            x_col="maturity",
            y_col="yield",
            x_range=[0, 30, 5],
            y_range=[min(yields) - 0.5, max(yields) + 0.5, 0.5],
            color=FinanceColors.CHART_RED if inverted else FinanceColors.CHART_GREEN,
            stroke_width=3,
            show_dots=True,
            animate=True,
            run_time=2,
        )
        curve_chart.shift(UP * 0.5)
        self.add(curve_chart)

        # Label
        label_text = "INVERTED ⚠️" if inverted else "Normal (Upward Sloping)"
        label_color = FinanceColors.ACCENT_RED if inverted else FinanceColors.ACCENT_GREEN
        label = Text(label_text, font_size=36, color=label_color, weight=BOLD)
        label.next_to(curve_chart, UP, buff=0.5)
        self.add(label)

        self.wait(2)
        self.play(FadeOut(curve_chart), FadeOut(label))

        # ========== SECTION 2: Spread History ==========
        SectionTitle("10Y-2Y Spread History", "Gray bars = Recessions").animate_in(self)

        spread_chart = FinanceLineChart(
            spread.tail(2520),  # ~10 years
            color=FinanceColors.CHART_BLUE,
            stroke_width=2,
            animate=True,
            run_time=2,
        )
        spread_chart.shift(UP * 0.3)
        self.add(spread_chart)

        # Zero line reference
        zero_line = DashedLine(
            spread_chart.axes.c2p(spread.index[0], 0),
            spread_chart.axes.c2p(spread.index[-1], 0),
            color=FinanceColors.TEXT_SECONDARY,
            stroke_width=1,
        )
        self.add(zero_line)

        # Recession shading (simplified - would need NBER dates)
        # For now, just highlight negative periods
        negative_periods = spread[spread.iloc[:, 0] < 0]
        if not negative_periods.empty:
            highlight_text = Text(
                f"Currently {'INVERTED' if inverted else 'Positive'}  |  "
                f"{len(negative_periods)} days inverted in last 10Y",
                font_size=24,
                color=FinanceColors.ACCENT_YELLOW,
            )
            highlight_text.next_to(spread_chart, DOWN, buff=0.5)
            self.add(highlight_text)

        self.wait(2)
        self.play(FadeOut(spread_chart), FadeOut(zero_line))

        # ========== SECTION 3: Recession Timeline ==========
        SectionTitle("Inversion → Recession Timeline", "Historical lead times").animate_in(self)

        # Historical data (simplified)
        recessions = [
            ("Aug 1978", "Jan 1980", 17),
            ("Sep 1980", "Jul 1981", 10),
            ("Jan 1989", "Jul 1990", 18),
            ("Feb 2000", "Mar 2001", 13),
            ("Jan 2006", "Dec 2007", 23),
            ("Aug 2019", "Feb 2020", 6),
        ]

        table = FinanceTable(
            headers=["Inversion", "Recession Start", "Lead (months)"],
            rows=[[inv, rec, f"{lead}"] for inv, rec, lead in recessions],
            col_widths=[3, 3, 2.5],
        )
        table.scale(0.7)
        self.add(table)

        avg_lead = np.mean([r[2] for r in recessions])
        avg_text = Text(f"Average Lead Time: {avg_lead:.0f} months", font_size=28, color=FinanceColors.ACCENT_YELLOW, weight=BOLD)
        avg_text.next_to(table, DOWN, buff=0.5)
        self.add(avg_text)

        self.wait(2)
        self.play(FadeOut(table), FadeOut(avg_text))

        # ========== SECTION 4: What This Time Could Mean ==========
        SectionTitle("Key Takeaways", "").animate_in(self)

        bullets = VGroup(
            Text("• Inversion ≠ Immediate Recession (6-24 month lag)", font_size=24, color=FinanceColors.TEXT_PRIMARY),
            Text("• Stock market often peaks AFTER inversion", font_size=24, color=FinanceColors.TEXT_PRIMARY),
            Text("• Fed policy response matters more than signal alone", font_size=24, color=FinanceColors.TEXT_PRIMARY),
            Text("• Watch: Unemployment, Credit Spreads, Leading Indicators", font_size=24, color=FinanceColors.ACCENT_BLUE, weight=BOLD),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        bullets.shift(UP * 0.5)
        self.play(LaggedStart(*[FadeIn(b, shift=RIGHT*0.3) for b in bullets], lag_ratio=0.3), run_time=2)
        self.wait(2)

        # ========== OUTRO ==========
        self.show_outro(
            "Don't Panic — Prepare",
            "Subscribe for daily finance visualizations!",
            "@YourChannel"
        )


# Monkey-patch helpers
YieldCurveInversion.show_no_data = lambda self, t: self.play(Write(Text(f"No data for {t}. Run fetch_fred.py first.", font_size=36, color=FinanceColors.ACCENT_RED))) or self.wait(2)
YieldCurveInversion.show_intro = lambda self, t, s: (
    self.play(Write(Text(t, font_size=48, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)), run_time=1),
    self.play(FadeIn(Text(s, font_size=28, color=FinanceColors.TEXT_SECONDARY).next_to(self.mobjects[-1], DOWN, buff=0.3), shift=UP*0.3), run_time=0.5),
    self.wait(1),
    self.play(FadeOut(self.mobjects[-1]), FadeOut(self.mobjects[-2]))
)
YieldCurveInversion.show_outro = lambda self, m, c, h: (
    self.play(Write(Text(m, font_size=40, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)), run_time=1),
    self.play(FadeIn(Text(c, font_size=28, color=FinanceColors.ACCENT_BLUE).next_to(self.mobjects[-1], DOWN, buff=0.4), shift=UP*0.3), run_time=0.5),
    self.play(FadeIn(Text(h, font_size=24, color=FinanceColors.TEXT_SECONDARY).next_to(self.mobjects[-1], DOWN, buff=0.4), shift=UP*0.3), run_time=0.5),
    self.wait(2)
)