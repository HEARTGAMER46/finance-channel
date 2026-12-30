"""
S&P 500 Historical Returns
Compatible with Manim Community v0.18.1

Scene: SP500Returns
Data source: Existing load_yfinance("sp500")
"""

from manim import *
import pandas as pd
import numpy as np

from scenes.library import load_yfinance


# ============================================================
# CONFIGURATION
# ============================================================

BG = "#0B1120"
WHITE_TEXT = "#F8FAFC"
MUTED = "#94A3B8"
BLUE = "#38BDF8"
GREEN = "#22C55E"
RED = "#EF4444"
GOLD = "#FACC15"

INITIAL_INVESTMENT = 10000


class SP500Returns(Scene):

    def construct(self):

        self.camera.background_color = BG

        # ----------------------------------------------------
        # LOAD DATA
        # ----------------------------------------------------

        try:
            spy = load_yfinance("sp500")

            if spy is None or spy.empty:
                self.show_error("S&P 500 data unavailable")
                return

            # Flatten MultiIndex columns if necessary
            if isinstance(spy.columns, pd.MultiIndex):
                spy.columns = [
                    str(c[0]) for c in spy.columns
                ]

            close_columns = [
                c for c in spy.columns
                if "close" in str(c).lower()
            ]

            if not close_columns:
                self.show_error("Closing price column missing")
                return

            close_col = close_columns[0]

            spy = spy[[close_col]].copy()
            spy.columns = ["close"]

            spy["close"] = pd.to_numeric(
                spy["close"],
                errors="coerce"
            )

            spy = spy.dropna()

            if spy.empty:
                self.show_error("No valid closing prices")
                return

            # Prepare historical dates
            spy.index = pd.to_datetime(
                spy.index,
                errors="coerce",
                utc=True
            )

            spy = spy[~spy.index.isna()]
            spy = spy.sort_index()
            spy = spy[~spy.index.duplicated(keep="last")]

            spy = spy[spy["close"] > 0]

            if len(spy) < 2:
                self.show_error("Insufficient historical data")
                return

        except Exception as error:

            self.show_error(
                "Unable to load S&P 500 data"
            )

            print("DATA ERROR:", str(error))
            return

        # ----------------------------------------------------
        # CALCULATE RETURNS
        # ----------------------------------------------------

        latest = float(spy["close"].iloc[-1])
        latest_date = spy.index[-1]

        def historical_value(years):

            target = latest_date - pd.DateOffset(
                years=years
            )

            # Require enough historical data
            if spy.index[0] > target:
                return None

            previous = spy.loc[
                spy.index <= target, "close"
            ]

            if previous.empty:
                return None

            start_value = float(previous.iloc[-1])

            if start_value <= 0:
                return None

            return INITIAL_INVESTMENT * (
                latest / start_value
            )

        periods = [1, 5, 10, 20]

        values = {
            0: float(INITIAL_INVESTMENT)
        }

        for years in periods:

            result = historical_value(years)

            if result is not None:
                values[years] = result

        # ----------------------------------------------------
        # INTRO
        # ----------------------------------------------------

        title = Text(
            "S&P 500 INVESTMENT RETURNS",
            font_size=42,
            color=WHITE_TEXT,
            weight=BOLD
        )

        subtitle = Text(
            "What would $10,000 be worth today?",
            font_size=28,
            color=BLUE
        )

        intro = VGroup(
            title,
            subtitle
        ).arrange(
            DOWN,
            buff=0.35
        )

        self.play(
            Write(title),
            run_time=1.5
        )

        self.play(
            FadeIn(
                subtitle,
                shift=UP * 0.3
            ),
            run_time=1
        )

        self.wait(1)

        self.play(
            FadeOut(intro),
            run_time=0.7
        )

        # ----------------------------------------------------
        # CURRENT S&P 500 LEVEL
        # ----------------------------------------------------

        heading = Text(
            "S&P 500 MARKET OVERVIEW",
            font_size=34,
            color=WHITE_TEXT,
            weight=BOLD
        ).to_edge(UP)

        current_label = Text(
            "Latest Available Closing Level",
            font_size=24,
            color=MUTED
        )

        current_value = Text(
            f"{latest:,.2f}",
            font_size=60,
            color=GREEN,
            weight=BOLD
        )

        date_label = Text(
            latest_date.strftime("%d %b %Y"),
            font_size=22,
            color=MUTED
        )

        overview = VGroup(
            current_label,
            current_value,
            date_label
        ).arrange(
            DOWN,
            buff=0.25
        )

        overview.move_to(ORIGIN)

        self.play(
            FadeIn(heading),
            run_time=0.6
        )

        self.play(
            FadeIn(overview),
            run_time=1
        )

        self.wait(1.5)

        self.play(
            FadeOut(heading),
            FadeOut(overview)
        )

        # ----------------------------------------------------
        # HISTORICAL LINE CHART
        # ----------------------------------------------------

        heading = Text(
            "S&P 500 HISTORICAL PERFORMANCE",
            font_size=32,
            color=WHITE_TEXT,
            weight=BOLD
        ).to_edge(UP)

        # Last 252 trading observations
        chart_data = 
