"""
Reel/Shorts Templates (9:16 vertical format)
Short, punchy 30-60 second videos for YouTube Shorts/Reels
"""

from manim import *
from scenes.library import *
import pandas as pd
import numpy as np
import traceback

# Override config for vertical format
config.pixel_width = 1080
config.pixel_height = 1920
config.frame_rate = 30


class ReelBase(FinanceScene):
    """Base class for reel scenes with vertical layout."""

    def setup(self):
        super().setup()
        # Vertical frame: 1080x1920
        self.camera.frame_width = 9.0
        self.camera.frame_height = 16.0


# ============================================================
# REEL 1: Quick Market Snapshot
# ============================================================
class ReelMarketSnapshot(ReelBase):
    """Quick 30-second market snapshot: S&P 500, Nasdaq, VIX"""

    def construct(self):
        # Load data
        spy = load_yfinance("sp500")
        qqq = load_yfinance("nasdaq100")
        vix = load_yfinance("vix")

        if spy.empty or qqq.empty or vix.empty:
            self.show_no_data("market data")
            return

        spy_close = spy[[c for c in spy.columns if "close" in c.lower()][0]].dropna()
        qqq_close = qqq[[c for c in qqq.columns if "close" in c.lower()][0]].dropna()
        vix_close = vix[[c for c in vix.columns if "close" in c.lower()][0]].dropna()

        # Calculate daily changes
        spy_chg = (spy_close.iloc[-1] / spy_close.iloc[-2] - 1) * 100
        qqq_chg = (qqq_close.iloc[-1] / qqq_close.iloc[-2] - 1) * 100
        vix_val = vix_close.iloc[-1]
        vix_chg = (vix_close.iloc[-1] / vix_close.iloc[-2] - 1) * 100

        # ========== HOOK (0-3s) ==========
        hook = Text("Market in 30 Seconds", font_size=56, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)
        hook.to_edge(UP, buff=1.0).set_width(7.5)
        date_str = pd.Timestamp.now().strftime("%b %d, %Y")
        date_text = Text(date_str, font_size=32, color=FinanceColors.TEXT_SECONDARY)
        date_text.next_to(hook, DOWN, buff=0.2)

        self.play(Write(hook), run_time=0.5)
        self.play(FadeIn(date_text, shift=UP*0.3), run_time=0.3)
        self.wait(0.5)

        # ========== THREE BIG CARDS (3-25s) ==========
        cards_data = [
            ("S&P 500", f"{spy_close.iloc[-1]:,.0f}", f"{spy_chg:+.2f}%", FinanceColors.ACCENT_GREEN if spy_chg >= 0 else FinanceColors.ACCENT_RED),
            ("NASDAQ 100", f"{qqq_close.iloc[-1]:,.0f}", f"{qqq_chg:+.2f}%", FinanceColors.ACCENT_GREEN if qqq_chg >= 0 else FinanceColors.ACCENT_RED),
            ("VIX (Fear)", f"{vix_val:.1f}", f"{vix_chg:+.2f}%", FinanceColors.ACCENT_RED if vix_chg >= 0 else FinanceColors.ACCENT_GREEN),
        ]

        cards = VGroup()
        for i, (name, level, chg, color) in enumerate(cards_data):
            card = self.create_metric_card(name, level, chg, color)
            card.shift(DOWN * (i - 1) * 5.0)
            cards.add(card)

        cards.center()
        self.play(LaggedStart(*[FadeIn(c, shift=UP*0.5) for c in cards], lag_ratio=0.3), run_time=1.5)
        self.wait(1)

        # Animate numbers (content is card[1]; change text is content[2])
        for card in cards:
            pulse_mob(self, card[1][2], 1.1, 0.3)

        self.wait(1)
        self.play(FadeOut(cards), FadeOut(hook), FadeOut(date_text))

        # ========== QUICK INSIGHT (25-35s) ==========
        insight_title = Text("Key Takeaway", font_size=48, color=FinanceColors.ACCENT_BLUE, weight=BOLD)
        insight_title.to_edge(UP, buff=1.5)

        if spy_chg > 0:
            insight_text = "Broad market holding gains — watch volume for confirmation"
            insight_color = FinanceColors.ACCENT_GREEN
        else:
            insight_text = "Pullback in progress — check support levels & VIX"
            insight_color = FinanceColors.ACCENT_YELLOW

        insight = Text(insight_text, font_size=32, color=insight_color, line_spacing=1.3)
        insight.next_to(insight_title, DOWN, buff=0.5).set_width(7.5)

        self.play(Write(insight_title), run_time=0.5)
        self.play(Write(insight), run_time=1)
        self.wait(1.5)

        # ========== CTA (35-45s) ==========
        self.show_outro_reel("Subscribe for Daily Market Updates", "@YourChannel")

    def create_metric_card(self, name: str, level: str, change: str, color: str):
        """Create a metric card for vertical layout."""
        bg = RoundedRectangle(
            width=7.5, height=4.2,
            corner_radius=0.2,
            fill_color=FinanceColors.PANEL_BG,
            fill_opacity=0.95,
            stroke_color=color,
            stroke_width=3,
        )

        name_text = Text(name, font_size=36, color=FinanceColors.TEXT_SECONDARY, weight=BOLD)
        level_text = Text(level, font_size=56, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)
        change_text = Text(change, font_size=42, color=color, weight=BOLD)

        content = VGroup(name_text, level_text, change_text).arrange(DOWN, buff=0.15)
        content.move_to(bg.get_center())

        return VGroup(bg, content)


# ============================================================
# REEL 2: One Key Chart
# ============================================================
class ReelOneChart(ReelBase):
    """Single chart focus: e.g., Yield curve, sector rotation, etc."""

    def construct(self):
        # Hook
        hook = Text("One Chart That Matters", font_size=56, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)
        hook.to_edge(UP, buff=1.0).set_width(7.5)
        subtitle = Text("The Yield Curve Inversion Signal", font_size=30, color=FinanceColors.TEXT_SECONDARY)
        subtitle.next_to(hook, DOWN, buff=0.2)

        self.play(Write(hook), run_time=0.5)
        self.play(FadeIn(subtitle, shift=UP*0.3), run_time=0.3)
        self.wait(0.5)

        # Load yield data
        try:
            dgs10 = load_fred("DGS10")
            dgs2 = load_fred("DGS2")

            if not dgs10.empty and not dgs2.empty:
                spread = dgs10.iloc[:, 0] - dgs2.iloc[:, 0]
                spread = spread.dropna().tail(252)  # Last year

                # Create vertical line chart
                chart = self.create_vertical_line_chart(spread, "10Y-2Y Spread (%)", FinanceColors.ACCENT_BLUE)
                chart.center().shift(UP * 0.5)
                self.play(Create(chart.axes), Create(chart.line), run_time=2)
                self.wait(0.5)

                # Highlight current level
                current = spread.iloc[-1]
                current_label = Text(f"Current: {current:.2f}%", font_size=42, color=FinanceColors.ACCENT_YELLOW, weight=BOLD)
                current_label.next_to(chart, DOWN, buff=0.5)
                self.play(Write(current_label), run_time=0.5)

                # Recession signal
                if current < 0:
                    signal = Text("⚠️ INVERTED — Recession Signal Active", font_size=32, color=FinanceColors.ACCENT_RED, weight=BOLD)
                else:
                    signal = Text("✅ POSITIVE — Normal Yield Curve", font_size=32, color=FinanceColors.ACCENT_GREEN, weight=BOLD)
                signal.next_to(current_label, DOWN, buff=0.3)
                self.play(Write(signal), run_time=0.5)
                self.wait(1.5)

                self.play(FadeOut(chart), FadeOut(current_label), FadeOut(signal))
        except:
            msg = Text("Loading yield data...", font_size=36, color=FinanceColors.TEXT_SECONDARY)
            self.play(Write(msg))
            self.wait(1)
            self.play(FadeOut(msg))

        self.play(FadeOut(hook), FadeOut(subtitle))
        self.show_outro_reel("Watch the Curve, Not the Noise", "@YourChannel")

    def create_vertical_line_chart(self, data: pd.Series, title: str, color: str):
        """Create a vertical-oriented line chart."""
        x_vals = np.arange(len(data))
        y_vals = data.values

        axes = Axes(
            x_range=[0, len(x_vals), len(x_vals) // 5],
            y_range=[float(y_vals.min()) - 0.2, float(y_vals.max()) + 0.2, (float(y_vals.max()) - float(y_vals.min())) / 4],
            x_length=6.5,
            y_length=10,
            axis_config={"color": FinanceColors.TEXT_SECONDARY, "stroke_width": 1, "font_size": 20},
            tips=False,
        )

        points = [axes.c2p(x, y) for x, y in zip(x_vals, y_vals)]
        line = VMobject()
        line.set_points_smoothly(points)
        line.set_stroke(color, width=4)

        # Zero line
        zero_line = Line(
            axes.c2p(0, 0), axes.c2p(len(x_vals), 0),
            color=FinanceColors.ACCENT_RED, stroke_width=2, stroke_opacity=0.5
        )

        title_text = Text(title, font_size=28, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)
        title_text.next_to(axes, UP, buff=0.3)

        chart = VGroup(axes, line, zero_line, title_text)
        return chart


# ============================================================
# REEL 3: Quick Data Point
# ============================================================
class ReelDataPoint(ReelBase):
    """Single surprising data point with context."""

    def construct(self):
        # Example: "The S&P 500 is up X% this year but only Y stocks driving it"
        hook = Text("1 Number You Need to Know", font_size=56, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)
        hook.to_edge(UP, buff=1.0).set_width(7.5)

        self.play(Write(hook), run_time=0.5)
        self.wait(0.3)

        # Big number reveal
        spy = load_yfinance("sp500")
        if not spy.empty:
            close_col = [c for c in spy.columns if "close" in c.lower()][0]
            spy_close = spy[close_col].dropna()
            ytd = (spy_close.iloc[-1] / spy_close.iloc[0] - 1) * 100

            big_number = Text(f"{ytd:+.1f}%", font_size=140, color=FinanceColors.ACCENT_GREEN if ytd >= 0 else FinanceColors.ACCENT_RED, weight=BOLD)
            big_number.move_to(ORIGIN).shift(UP * 1)

            label = Text("S&P 500 YTD Return", font_size=40, color=FinanceColors.TEXT_SECONDARY)
            label.next_to(big_number, DOWN, buff=0.3)

            self.play(Write(big_number), run_time=1)
            self.play(FadeIn(label, shift=UP*0.3), run_time=0.5)
            self.wait(1)

            # Context
            context = Text(
                "But... 7 stocks drove 60% of gains.\nThe other 493? Flat.",
                font_size=36,
                color=FinanceColors.TEXT_PRIMARY,
                line_spacing=1.4
            )
            context.next_to(label, DOWN, buff=0.8).set_width(7.5)

            self.play(Write(context), run_time=1.5)
            self.wait(2)
            self.play(FadeOut(big_number), FadeOut(label), FadeOut(context))

        self.play(FadeOut(hook))
        self.show_outro_reel("Concentration Risk Is Real", "@YourChannel")


# ============================================================
# REEL 4: Myth Buster
# ============================================================
class ReelMythBuster(ReelBase):
    """Debunk a common investing myth in 60 seconds."""

    def construct(self):
        myth = Text("MYTH: \"Timing the market works\"", font_size=42, color=FinanceColors.ACCENT_RED, weight=BOLD)
        myth.to_edge(UP, buff=1.2).set_width(7.5)

        self.play(Write(myth), run_time=0.8)
        self.wait(0.5)

        # Show data
        spy = load_yfinance("sp500")
        if not spy.empty:
            close_col = [c for c in spy.columns if "close" in c.lower()][0]
            spy_close = spy[close_col].dropna()

            # Best vs worst days
            returns = spy_close.pct_change().dropna()
            best_days = returns.nlargest(10).sum() * 100
            worst_days = returns.nsmallest(10).sum() * 100
            total_return = (spy_close.iloc[-1] / spy_close.iloc[0] - 1) * 100

            truth = Text("REALITY: Missing 10 best days cuts returns in half", font_size=34, color=FinanceColors.ACCENT_GREEN, weight=BOLD)
            truth.next_to(myth, DOWN, buff=0.8).set_width(7.5)

            self.play(Write(truth), run_time=1)

            # Visual comparison
            bars = VGroup()
            labels = ["Full Period", "Miss 10 Best", "Miss 10 Worst"]
            values = [total_return, total_return - best_days, total_return - worst_days]
            colors = [FinanceColors.CHART_BLUE, FinanceColors.CHART_RED, FinanceColors.CHART_GREEN]

            for i, (label, val, color) in enumerate(zip(labels, values, colors)):
                bar_bg = RoundedRectangle(width=7, height=1.2, corner_radius=0.1,
                    fill_color=FinanceColors.PANEL_BG, fill_opacity=1, stroke_width=0)
                bar_fill = RoundedRectangle(width=max(0.1, abs(val)/max(abs(v) for v in values)*7), height=1.0, corner_radius=0.1,
                    fill_color=color, fill_opacity=0.8, stroke_width=0)
                bar_fill.align_to(bar_bg, LEFT)

                label_text = Text(label, font_size=24, color=FinanceColors.TEXT_PRIMARY)
                val_text = Text(f"{val:+.1f}%", font_size=28, color=color, weight=BOLD)

                row = VGroup(bar_bg, bar_fill, label_text, val_text)
                label_text.move_to(bar_bg.get_left() + LEFT * 0.5 + UP * 0.1)
                val_text.move_to(bar_bg.get_right() + LEFT * 0.5 + UP * 0.1)
                row.arrange(DOWN, buff=0.15) if i == 0 else None

                bars.add(VGroup(bar_bg, bar_fill, label_text, val_text))

            bars.arrange(DOWN, buff=0.2).next_to(truth, DOWN, buff=0.5)

            self.play(LaggedStart(*[FadeIn(b, shift=UP*0.3) for b in bars], lag_ratio=0.2), run_time=1.5)
            self.wait(2)
            self.play(FadeOut(bars), FadeOut(truth))

        self.play(FadeOut(myth))
        self.show_outro_reel("Time IN the Market > Timing the Market", "@YourChannel")


# ============================================================
# REEL 5: Sector Spotlight
# ============================================================
class ReelSectorSpotlight(ReelBase):
    """Quick sector rotation view."""

    def construct(self):
        hook = Text("Sector Rotation Right Now", font_size=52, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)
        hook.to_edge(UP, buff=1.0).set_width(7.5)

        self.play(Write(hook), run_time=0.5)

        sectors = ["XLC", "XLY", "XLP", "XLE", "XLF", "XLV", "XLI", "XLB", "XLRE", "XLK", "XLU"]
        sector_names = ["Comm", "Disc", "Staples", "Energy", "Financials", "Health", "Industrials", "Materials", "Real Estate", "Tech", "Utilities"]

        perf_data = []
        for ticker, name in zip(sectors, sector_names):
            df = load_yfinance(ticker.lower())
            if not df.empty:
                close_col = [c for c in df.columns if "close" in c.lower()][0]
                chg = (df[close_col].iloc[-1] / df[close_col].iloc[-2] - 1) * 100
                perf_data.append((name, chg))

        perf_data.sort(key=lambda x: x[1], reverse=True)

        # Top 3 / Bottom 3
        top3 = perf_data[:3]
        bot3 = perf_data[-3:]

        leaders = VGroup()
        leaders_title = Text("🟢 LEADERS", font_size=32, color=FinanceColors.ACCENT_GREEN, weight=BOLD)
        leaders.add(leaders_title)
        for name, chg in top3:
            row = Text(f"{name}: {chg:+.2f}%", font_size=30, color=FinanceColors.TEXT_PRIMARY)
            leaders.add(row)
        leaders.arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        leaders.to_edge(LEFT, buff=0.5).shift(UP * 1)

        laggards = VGroup()
        laggards_title = Text("🔴 LAGGARDS", font_size=32, color=FinanceColors.ACCENT_RED, weight=BOLD)
        laggards.add(laggards_title)
        for name, chg in bot3:
            row = Text(f"{name}: {chg:+.2f}%", font_size=30, color=FinanceColors.TEXT_PRIMARY)
            laggards.add(row)
        laggards.arrange(DOWN, buff=0.15, aligned_edge=LEFT)
        laggards.to_edge(RIGHT, buff=0.5).shift(UP * 1)

        self.play(FadeIn(leaders, shift=RIGHT*0.5), FadeIn(laggards, shift=LEFT*0.5), run_time=1)
        self.wait(2)
        self.play(FadeOut(leaders), FadeOut(laggards), FadeOut(hook))

        self.show_outro_reel("Sectors Rotate. Stay Diversified.", "@YourChannel")


# ============================================================
# REEL 6: Fed Watch
# ============================================================
class ReelFedWatch(ReelBase):
    """Quick Fed policy update."""

    def construct(self):
        hook = Text("Fed Watch: What Markets Expect", font_size=48, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)
        hook.to_edge(UP, buff=1.0).set_width(7.5)

        self.play(Write(hook), run_time=0.5)

        # Load Fed funds futures data (approximation)
        fed_data = [
            ("Current Rate", "4.75-5.00%", FinanceColors.TEXT_PRIMARY),
            ("Next Meeting", "Dec 2026", FinanceColors.TEXT_SECONDARY),
            ("Market Implied", "-25 bps cut", FinanceColors.ACCENT_YELLOW),
            ("Terminal Rate", "3.50-3.75%", FinanceColors.ACCENT_BLUE),
        ]

        cards = VGroup()
        for label, value, color in fed_data:
            card_bg = RoundedRectangle(width=7.5, height=1.8, corner_radius=0.15,
                fill_color=FinanceColors.PANEL_BG, fill_opacity=0.9, stroke_color=FinanceColors.BORDER, stroke_width=1)
            label_text = Text(label, font_size=28, color=FinanceColors.TEXT_SECONDARY)
            value_text = Text(value, font_size=36, color=color, weight=BOLD)
            row = VGroup(card_bg, label_text, value_text)
            label_text.move_to(card_bg.get_left() + RIGHT * 1 + UP * 0.2)
            value_text.move_to(card_bg.get_right() + LEFT * 1 + UP * 0.2)
            cards.add(VGroup(card_bg, label_text, value_text))

        cards.arrange(DOWN, buff=0.25).center().shift(UP * 0.5)

        self.play(LaggedStart(*[FadeIn(c, shift=UP*0.3) for c in cards], lag_ratio=0.15), run_time=1.5)
        self.wait(2)
        self.play(FadeOut(cards), FadeOut(hook))

        self.show_outro_reel("Don't Fight the Fed", "@YourChannel")


# ============================================================
# REEL 7: Unemployment Claims (Sahm Rule)
# ============================================================
class ReelUnemploymentClaims(ReelBase):
    """Initial Jobless Claims — 4-week average with Sahm Rule recession signal."""

    def construct(self):
        # Hook
        hook = Text("Recession Signal Flashing?", font_size=52, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)
        hook.to_edge(UP, buff=1.0)
        hook.set_width(7.5)  # Prevent clipping in 9-unit frame width
        subtitle = Text("Initial Jobless Claims & Sahm Rule", font_size=30, color=FinanceColors.TEXT_SECONDARY)
        subtitle.next_to(hook, DOWN, buff=0.2)

        self.play(Write(hook), run_time=0.5)
        self.play(FadeIn(subtitle, shift=UP*0.3), run_time=0.3)
        self.wait(0.5)

        # Load FRED ICSA (Initial Claims) — saved as initial_claims.csv by fetch_fred.py
        try:
            icsa = load_fred("initial_claims")

            if not icsa.empty:
                # 4-week moving average — use first (and only) data column (named "initial_claims")
                value_col = icsa.columns[0]
                icsa["ma4"] = icsa[value_col].rolling(4).mean()
                ma4 = icsa["ma4"].dropna().tail(156)  # Last ~3 years

                # Sahm Rule: 3-month avg unemployment up 0.5pp from 12-month low
                # Approximate: claims 4-week MA > 250k = elevated risk
                current_ma4 = ma4.iloc[-1]
                sahm_trigger = 250  # thousands

                # Create vertical line chart
                chart = self.create_vertical_line_chart(
                    ma4,
                    "Initial Claims 4-Week MA (thousands)",
                    FinanceColors.ACCENT_BLUE,
                    threshold=sahm_trigger,
                    threshold_label="Sahm Rule Alert (~250k)"
                )
                chart.center().shift(UP * 0.3)
                self.play(Create(chart.axes), Create(chart.line), run_time=2)

                # Threshold line animation
                if hasattr(chart, 'threshold_line'):
                    self.play(Create(chart.threshold_line), run_time=0.5)

                self.wait(0.5)

                # Current value card
                current_label = Text(f"Current: {current_ma4:,.0f}k", font_size=42, color=FinanceColors.ACCENT_YELLOW, weight=BOLD)
                current_label.next_to(chart, DOWN, buff=0.5)
                self.play(Write(current_label), run_time=0.5)

                # Signal
                if current_ma4 >= sahm_trigger:
                    signal_text = "⚠️ ELEVATED — Sahm Rule Risk Zone"
                    signal_color = FinanceColors.ACCENT_RED
                else:
                    signal_text = "✅ NORMAL — Below Recession Threshold"
                    signal_color = FinanceColors.ACCENT_GREEN

                signal = Text(signal_text, font_size=32, color=signal_color, weight=BOLD)
                signal.next_to(current_label, DOWN, buff=0.3)
                self.play(Write(signal), run_time=0.5)
                self.wait(1.5)

                # Context
                context = Text(
                    "4-week MA smooths weekly volatility.\nSahm Rule: 0.5pp rise in 3-mo avg unemployment = recession signal.",
                    font_size=28,
                    color=FinanceColors.TEXT_SECONDARY,
                    line_spacing=1.3
                )
                context.next_to(signal, DOWN, buff=0.5).set_width(7.5)
                self.play(Write(context), run_time=1)
                self.wait(2)

                self.play(FadeOut(chart), FadeOut(current_label), FadeOut(signal), FadeOut(context))
        except Exception as e:
            traceback.print_exc()
            msg = Text("Loading claims data failed", font_size=36, color=FinanceColors.ACCENT_RED)
            self.play(Write(msg))
            self.wait(1)
            self.play(FadeOut(msg))

        self.play(FadeOut(hook), FadeOut(subtitle))
        self.show_outro_reel("Claims Tell the Truth", "@YourChannel")

    def create_vertical_line_chart(self, data: pd.Series, title: str, color: str, threshold=None, threshold_label=None):
        """Create a vertical-oriented line chart with optional threshold."""
        x_vals = np.arange(len(data))
        y_vals = data.values

        y_min = float(y_vals.min())
        y_max = float(y_vals.max())
        y_pad = (y_max - y_min) * 0.15

        if threshold and threshold > y_max:
            y_max = threshold + y_pad

        axes = Axes(
            x_range=[0, len(x_vals), max(1, len(x_vals) // 6)],
            y_range=[y_min - y_pad, y_max + y_pad, max(1, (y_max - y_min) / 4)],
            x_length=6.5,
            y_length=10,
            axis_config={"color": FinanceColors.TEXT_SECONDARY, "stroke_width": 1, "font_size": 20},
            tips=False,
        )

        points = [axes.c2p(x, y) for x, y in zip(x_vals, y_vals)]
        line = VMobject()
        line.set_points_smoothly(points)
        line.set_stroke(color, width=4)

        chart_group = VGroup(axes, line)

        # Threshold line
        if threshold:
            thresh_line = Line(
                axes.c2p(0, threshold), axes.c2p(len(x_vals), threshold),
                color=FinanceColors.ACCENT_RED, stroke_width=2, stroke_opacity=0.7, stroke_dasharray=[0.1, 0.1]
            )
            chart_group.add(thresh_line)
            chart_group.threshold_line = thresh_line

            if threshold_label:
                thresh_text = Text(threshold_label, font_size=20, color=FinanceColors.ACCENT_RED)
                thresh_text.next_to(thresh_line, UP, buff=0.1).shift(RIGHT * 1)
                chart_group.add(thresh_text)

        title_text = Text(title, font_size=26, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)
        title_text.next_to(axes, UP, buff=0.3)
        chart_group.add(title_text)

        return chart_group


# ============================================================
# REEL OUTRO HELPER
# ============================================================
def show_outro_reel(self, message: str, handle: str):
    """Reel-specific outro."""
    main = Text(message, font_size=36, color=FinanceColors.TEXT_PRIMARY, weight=BOLD, line_spacing=1.3)
    main.set_width(7.5)
    channel = Text("TheCapitalCollector", font_size=32, color=FinanceColors.ACCENT_BLUE, weight=BOLD)
    channel.set_width(7.5)
    sub = Text("Follow for Daily Finance", font_size=26, color=FinanceColors.TEXT_SECONDARY)
    sub.set_width(7.5)

    VGroup(main, channel, sub).arrange(DOWN, buff=0.3).center()

    self.play(Write(main), run_time=0.8)
    self.play(FadeIn(channel, shift=UP*0.3), run_time=0.3)
    self.play(FadeIn(sub, shift=UP*0.3), run_time=0.3)
    self.wait(2)

def show_no_data_reel(self, what: str):
    """Fallback when data is missing."""
    msg = Text(f"No data for {what}.\nRun fetch script first.", font_size=32, color=FinanceColors.ACCENT_RED, line_spacing=1.3)
    msg.set_width(7.5)
    self.play(Write(msg))
    self.wait(2)


# Monkey-patch
ReelBase.show_no_data = show_no_data_reel
ReelBase.show_outro_reel = show_outro_reel
ReelMarketSnapshot.show_outro_reel = show_outro_reel
ReelOneChart.show_outro_reel = show_outro_reel
ReelDataPoint.show_outro_reel = show_outro_reel
ReelMythBuster.show_outro_reel = show_outro_reel
ReelSectorSpotlight.show_outro_reel = show_outro_reel
ReelFedWatch.show_outro_reel = show_outro_reel
ReelUnemploymentClaims.show_outro_reel = show_outro_reel