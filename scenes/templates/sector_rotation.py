"""
Sector Rotation Template
Topic: "Money Is Rotating Out of Tech Into These 3 Sectors"
Data: Yahoo Finance sector ETFs (XLF, XLK, XLE, etc.)
"""

from manim import *
from scenes.library import *
import pandas as pd
import numpy as np


class SectorRotation(FinanceScene):
    def construct(self):
        # Load sector ETFs
        sectors = {}
        for etf in ["financials", "technology", "energy", "healthcare", "industrials",
                    "consumer_staples", "consumer_disc", "utilities", "materials",
                    "real_estate", "communication"]:
            df = load_yfinance(etf)
            if not df.empty:
                close_col = [c for c in df.columns if "close" in c.lower()][0]
                sectors[etf] = df[[close_col]].rename(columns={close_col: "close"}).dropna()

        if len(sectors) < 5:
            self.show_no_data("sector ETFs")
            return

        # Calculate returns
        periods = {
            "1M": 21,
            "3M": 63,
            "YTD": None,  # from Jan 1
            "1Y": 252,
        }

        returns_data = {}
        for name, df in sectors.items():
            returns_data[name] = {}
            latest = df["close"].iloc[-1]
            for period, days in periods.items():
                if days and len(df) > days:
                    past = df["close"].iloc[-days-1]
                elif period == "YTD":
                    # Find first trading day of year
                    year_start = df[df.index.year == df.index[-1].year].iloc[0]
                    past = year_start["close"]
                else:
                    past = df["close"].iloc[0]
                returns_data[name][period] = (latest / past - 1) * 100

        # ========== INTRO ==========
        self.show_intro(
            "Sector Rotation: Where the Money Is Moving",
            "Relative strength analysis across 11 sectors"
        )

        # ========== SECTION 1: Performance Heatmap ==========
        SectionTitle("Sector Performance Heatmap", "Green = Outperforming, Red = Lagging").animate_in(self)

        # Build matrix
        period_order = ["1M", "3M", "YTD", "1Y"]
        sector_names = list(returns_data.keys())

        # Create table
        headers = ["Sector"] + period_order
        rows = []
        for sector in sector_names:
            row = [sector.replace("_", " ").title()]
            for p in period_order:
                val = returns_data[sector].get(p, 0)
                row.append(f"{val:+.1f}%")
            rows.append(row)

        table = FinanceTable(headers=headers, rows=rows, col_widths=[2.5, 1.5, 1.5, 1.5, 1.5])
        table.scale(0.65)
        self.add(table)

        # Color code cells (simplified - would need cell access)
        self.wait(2)
        self.play(FadeOut(table))

        # ========== SECTION 2: Relative to S&P ==========
        SectionTitle("Relative Performance vs S&P 500", "Positive = Beating the Market").animate_in(self)

        spy = load_yfinance("sp500")
        if not spy.empty:
            spy_close = [c for c in spy.columns if "close" in c.lower()][0]
            spy_latest = spy[spy_close].iloc[-1]
            spy_ytd = spy[spy.index.year == spy.index[-1].year].iloc[0][spy_close]
            spy_ytd_ret = (spy_latest / spy_ytd - 1) * 100
        else:
            spy_ytd_ret = 0

        rel_returns = {}
        for sector, data in returns_data.items():
            rel_returns[sector] = data.get("YTD", 0) - spy_ytd_ret

        # Sort by relative performance
        sorted_sectors = sorted(rel_returns.items(), key=lambda x: x[1], reverse=True)

        bar_chart = FinanceBarChart(
            categories=[s[0].replace("_", " ").title() for s in sorted_sectors],
            values=[s[1] for s in sorted_sectors],
            colors=[FinanceColors.CHART_GREEN if v > 0 else FinanceColors.CHART_RED for v in [s[1] for s in sorted_sectors]],
            animate=True,
            run_time=2,
        )
        bar_chart.shift(UP * 0.2)
        self.add(bar_chart)

        # Zero reference
        zero_line = DashedLine(
            bar_chart.axes.c2p(-0.5, 0),
            bar_chart.axes.c2p(len(sorted_sectors) - 0.5, 0),
            color=FinanceColors.TEXT_SECONDARY,
            stroke_width=1,
        )
        self.add(zero_line)

        spy_label = Text(f"S&P 500 YTD: {spy_ytd_ret:+.1f}%", font_size=20, color=FinanceColors.TEXT_SECONDARY)
        spy_label.next_to(bar_chart, DOWN, buff=0.3)
        self.add(spy_label)

        self.wait(2)
        self.play(FadeOut(bar_chart), FadeOut(zero_line), FadeOut(spy_label))

        # ========== SECTION 3: Rotation Signals ==========
        SectionTitle("Rotation Signals to Watch", "").animate_in(self)

        signals = VGroup(
            Text("1. Financials (XLF) ↑ when yields rise + curve steepens", font_size=24, color=FinanceColors.TEXT_PRIMARY),
            Text("2. Energy (XLE) ↑ with oil + inflation expectations", font_size=24, color=FinanceColors.TEXT_PRIMARY),
            Text("3. Staples/Utilities (XLP/XLU) ↑ in risk-off", font_size=24, color=FinanceColors.TEXT_PRIMARY),
            Text("4. Tech (XLK) leads in liquidity-driven rallies", font_size=24, color=FinanceColors.TEXT_PRIMARY),
            Text("5. Watch: Relative volume, earnings revisions, macro surprises", font_size=24, color=FinanceColors.ACCENT_BLUE, weight=BOLD),
        ).arrange(DOWN, buff=0.3, aligned_edge=LEFT)
        signals.shift(UP * 0.5)
        self.play(LaggedStart(*[FadeIn(s, shift=RIGHT*0.3) for s in signals], lag_ratio=0.2), run_time=2)
        self.wait(2)

        # ========== SECTION 4: Current Setup ==========
        SectionTitle("Current Setup", "What the data says now").animate_in(self)

        # Top 3 outperforming / underperforming
        top3 = sorted_sectors[:3]
        bottom3 = sorted_sectors[-3:]

        top_text = VGroup(
            Text("Outperforming:", font_size=28, color=FinanceColors.ACCENT_GREEN, weight=BOLD),
            *[Text(f"  {s[0].replace('_', ' ').title()}: {s[1]:+.1f}% vs SPY", font_size=24, color=FinanceColors.TEXT_PRIMARY) for s in top3],
        ).arrange(DOWN, buff=0.2, aligned_edge=LEFT)

        bottom_text = VGroup(
            Text("Underperforming:", font_size=28, color=FinanceColors.ACCENT_RED, weight=BOLD),
            *[Text(f"  {s[0].replace('_', ' ').title()}: {s[1]:+.1f}% vs SPY", font_size=24, color=FinanceColors.TEXT_PRIMARY) for s in bottom3],
        ).arrange(DOWN, buff=0.2, aligned_edge=LEFT)

        setup_group = VGroup(top_text, bottom_text).arrange(RIGHT, buff=2)
        self.play(FadeIn(setup_group, shift=UP*0.3))
        self.wait(2)

        # ========== OUTRO ==========
        self.show_outro(
            "Rotation Happens Before You Read About It",
            "Subscribe for daily finance visualizations!",
            "@YourChannel"
        )


SectorRotation.show_no_data = lambda self, t: self.play(Write(Text(f"No data for {t}. Run fetch_yfinance.py first.", font_size=36, color=FinanceColors.ACCENT_RED))) or self.wait(2)
SectorRotation.show_intro = lambda self, t, s: (
    self.play(Write(Text(t, font_size=48, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)), run_time=1),
    self.play(FadeIn(Text(s, font_size=28, color=FinanceColors.TEXT_SECONDARY).next_to(self.mobjects[-1], DOWN, buff=0.3), shift=UP*0.3), run_time=0.5),
    self.wait(1),
    self.play(FadeOut(self.mobjects[-1]), FadeOut(self.mobjects[-2]))
)
SectorRotation.show_outro = lambda self, m, c, h: (
    self.play(Write(Text(m, font_size=40, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)), run_time=1),
    self.play(FadeIn(Text(c, font_size=28, color=FinanceColors.ACCENT_BLUE).next_to(self.mobjects[-1], DOWN, buff=0.4), shift=UP*0.3), run_time=0.5),
    self.play(FadeIn(Text(h, font_size=24, color=FinanceColors.TEXT_SECONDARY).next_to(self.mobjects[-1], DOWN, buff=0.4), shift=UP*0.3), run_time=0.5),
    self.wait(2)
)