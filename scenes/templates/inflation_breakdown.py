"""
Inflation Breakdown Template
Topic: "CPI Just Dropped - But Here's What the Fed Actually Watches"
Data: FRED CPIAUCSL, CPILFESL, PCEPI, PCPI
"""

from manim import *
from scenes.library import *
import pandas as pd
import numpy as np


class InflationBreakdown(FinanceScene):
    def construct(self):
        # Load data
        cpi = load_fred("cpi_all_items")
        core_cpi = load_fred("cpi_core")
        pce = load_fred("pce_price_index")
        core_pce = load_fred("pce_core")

        if cpi.empty or core_cpi.empty:
            self.show_no_data("inflation")
            return

        # Latest YoY
        def yoy(df):
            if len(df) < 12:
                return 0
            return (df.iloc[-1, 0] / df.iloc[-13, 0] - 1) * 100

        cpi_yoy = yoy(cpi)
        core_cpi_yoy = yoy(core_cpi)
        pce_yoy = yoy(pce)
        core_pce_yoy = yoy(core_pce)

        # ========== INTRO ==========
        self.show_intro(
            "Inflation: Headline vs. Core",
            "Why the Fed ignores food & energy (and you shouldn't)"
        )

        # ========== SECTION 1: Four Measures ==========
        SectionTitle("Four Inflation Measures", "Which one matters?").animate_in(self)

        measures = [
            ("Headline CPI", cpi_yoy, "All items", FinanceColors.CHART_BLUE),
            ("Core CPI", core_cpi_yoy, "Ex. Food & Energy", FinanceColors.CHART_PURPLE),
            ("Headline PCE", pce_yoy, "Fed's Preferred", FinanceColors.CHART_GREEN),
            ("Core PCE", core_pce_yoy, "Fed's Target", FinanceColors.CHART_TEAL),
        ]

        bar_chart = FinanceBarChart(
            categories=[m[0] for m in measures],
            values=[m[1] for m in measures],
            colors=[m[3] for m in measures],
            animate=True,
            run_time=2,
        )
        bar_chart.shift(UP * 0.3)
        self.add(bar_chart)

        # Subtitle labels
        subs = VGroup()
        for i, (_, _, sub, color) in enumerate(measures):
            s = Text(sub, font_size=18, color=color)
            s.next_to(bar_chart.bars[i], UP, buff=0.5)
            subs.add(s)
        self.add(subs)

        # Target line
        target_line = DashedLine(
            bar_chart.axes.c2p(-0.5, 2),
            bar_chart.axes.c2p(3.5, 2),
            color=FinanceColors.ACCENT_RED,
            stroke_width=2,
        )
        target_label = Text("Fed 2% Target", font_size=20, color=FinanceColors.ACCENT_RED)
        target_label.next_to(target_line, UP, buff=0.1).shift(RIGHT * 2)
        self.add(target_line, target_label)

        self.wait(2)
        self.play(FadeOut(bar_chart), FadeOut(subs), FadeOut(target_line), FadeOut(target_label))

        # ========== SECTION 2: CPI Components ==========
        SectionTitle("What's Driving CPI", "Shelter = ~40% weight").animate_in(self)

        # Simplified component weights (approximate)
        components = [
            ("Shelter", 34.4, 5.2),
            ("Food", 13.6, 2.1),
            ("Energy", 7.2, -3.1),
            ("Used Cars", 4.1, -1.5),
            ("Medical", 8.5, 3.8),
            ("Transport", 5.8, 4.2),
            ("Other", 26.4, 3.1),
        ]

        # Weighted contribution chart
        contrib_chart = FinanceBarChart(
            categories=[c[0] for c in components],
            values=[c[2] for c in components],
            colors=[FinanceColors.CHART_GREEN if c[2] > 0 else FinanceColors.CHART_RED for c in components],
            animate=True,
            run_time=1.5,
        )
        contrib_chart.scale(0.7)
        self.add(contrib_chart)

        # Weight labels
        weights = VGroup()
        for i, (name, weight, contrib) in enumerate(components):
            w = Text(f"{weight:.1f}% weight", font_size=16, color=FinanceColors.TEXT_SECONDARY)
            w.next_to(contrib_chart.bars[i], DOWN, buff=0.3)
            weights.add(w)
        self.add(weights)

        self.wait(2)
        self.play(FadeOut(contrib_chart), FadeOut(weights))

        # ========== SECTION 3: Trend ==========
        SectionTitle("Inflation Trend", "Month-over-month annualized").animate_in(self)

        # Calculate MoM annualized for last 12 months
        for df, name in [(cpi, "CPI"), (core_cpi, "Core CPI"), (pce, "PCE"), (core_pce, "Core PCE")]:
            if len(df) > 13:
                mom = df.pct_change().dropna()
                mom_annual = mom.tail(12) * 12 * 100

        # Plot last 12 months MoM annualized
        trend_df = pd.DataFrame({
            "CPI": cpi.pct_change().tail(12).iloc[:, 0] * 1200,
            "Core CPI": core_cpi.pct_change().tail(12).iloc[:, 0] * 1200,
            "Core PCE": core_pce.pct_change().tail(12).iloc[:, 0] * 1200,
        }).dropna()

        if not trend_df.empty:
            # Multi-line chart (simplified - use first series)
            chart = FinanceLineChart(
                trend_df[["CPI"]],
                color=FinanceColors.CHART_BLUE,
                stroke_width=2.5,
                animate=True,
                run_time=2,
            )
            chart.shift(UP * 0.3)
            self.add(chart)

            # Add other lines manually
            for col, color in [("Core CPI", FinanceColors.CHART_PURPLE), ("Core PCE", FinanceColors.CHART_TEAL)]:
                if col in trend_df.columns:
                    points = [chart.axes.c2p(i, v) for i, v in enumerate(trend_df[col].values)]
                    line = VMobject()
                    line.set_points_smoothly(points)
                    line.set_stroke(color, width=2.5)
                    chart.add(line)

            # Legend
            legend = VGroup()
            for name, color in [("CPI", FinanceColors.CHART_BLUE), ("Core CPI", FinanceColors.CHART_PURPLE), ("Core PCE", FinanceColors.CHART_TEAL)]:
                dot = Dot(radius=0.08, color=color)
                txt = Text(name, font_size=20, color=FinanceColors.TEXT_PRIMARY)
                item = VGroup(dot, txt).arrange(RIGHT, buff=0.2)
                legend.add(item)
            legend.arrange(RIGHT, buff=0.5).to_edge(UP, buff=0.5)
            self.add(legend)

            self.wait(2)
            self.play(FadeOut(chart), FadeOut(legend))

        # ========== SECTION 4: What the Fed Watches ==========
        SectionTitle("Fed's Dashboard", "Core PCE + Labor Market + Expectations").animate_in(self)

        bullets = VGroup(
            Text("1. Core PCE: Primary target (currently {:.1f}%)".format(core_pce_yoy), font_size=24, color=FinanceColors.TEXT_PRIMARY),
            Text("2. Supercore: Core services ex. housing (stickier)", font_size=24, color=FinanceColors.TEXT_PRIMARY),
            Text("3. Wage Growth: ECI, Avg Hourly Earnings", font_size=24, color=FinanceColors.TEXT_PRIMARY),
            Text("4. Inflation Expectations: 5Y breakeven, UMich survey", font_size=24, color=FinanceColors.TEXT_PRIMARY),
            Text("5. Labor Market: Unemployment, JOLTS, Quits Rate", font_size=24, color=FinanceColors.TEXT_PRIMARY),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        bullets.shift(UP * 0.3)
        self.play(LaggedStart(*[FadeIn(b, shift=RIGHT*0.3) for b in bullets], lag_ratio=0.2), run_time=2)
        self.wait(2)

        # ========== OUTRO ==========
        self.show_outro(
            "Inflation Is a Process, Not a Number",
            "Subscribe for daily finance visualizations!",
            "@YourChannel"
        )


InflationBreakdown.show_no_data = lambda self, t: self.play(Write(Text(f"No data for {t}. Run fetch_fred.py first.", font_size=36, color=FinanceColors.ACCENT_RED))) or self.wait(2)
InflationBreakdown.show_intro = lambda self, t, s: (
    self.play(Write(Text(t, font_size=48, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)), run_time=1),
    self.play(FadeIn(Text(s, font_size=28, color=FinanceColors.TEXT_SECONDARY).next_to(self.mobjects[-1], DOWN, buff=0.3), shift=UP*0.3), run_time=0.5),
    self.wait(1),
    self.play(FadeOut(self.mobjects[-1]), FadeOut(self.mobjects[-2]))
)
InflationBreakdown.show_outro = lambda self, m, c, h: (
    self.play(Write(Text(m, font_size=40, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)), run_time=1),
    self.play(FadeIn(Text(c, font_size=28, color=FinanceColors.ACCENT_BLUE).next_to(self.mobjects[-1], DOWN, buff=0.4), shift=UP*0.3), run_time=0.5),
    self.play(FadeIn(Text(h, font_size=24, color=FinanceColors.TEXT_SECONDARY).next_to(self.mobjects[-1], DOWN, buff=0.4), shift=UP*0.3), run_time=0.5),
    self.wait(2)
)