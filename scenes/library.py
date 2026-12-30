"""
Reusable Manim scenes and components for finance videos.
Import from scenes.library import *
"""

from manim import *
import pandas as pd
import numpy as np
from pathlib import Path

DATA_DIR = Path(__file__).parent.parent / "data"


# ============================================================
# COLOR PALETTE (US Finance theme)
# ============================================================
class FinanceColors:
    # Primary
    DARK_BG = "#0D1117"           # GitHub dark background
    PANEL_BG = "#161B22"          # Panel background
    TEXT_PRIMARY = "#E6EDF3"      # Primary text
    TEXT_SECONDARY = "#8B949E"    # Secondary text
    ACCENT_BLUE = "#58A6FF"       # Links, highlights
    ACCENT_GREEN = "#3FB950"      # Positive, up
    ACCENT_RED = "#F85149"        # Negative, down
    ACCENT_YELLOW = "#D29922"     # Warnings, highlights
    ACCENT_PURPLE = "#A371F7"     # Special metrics
    ACCENT_ORANGE = "#F0883E"     # Callouts

    # Chart colors
    CHART_BLUE = "#58A6FF"
    CHART_GREEN = "#3FB950"
    CHART_RED = "#F85149"
    CHART_YELLOW = "#D29922"
    CHART_PURPLE = "#A371F7"
    CHART_ORANGE = "#F0883E"
    CHART_TEAL = "#39C5CF"
    CHART_PINK = "#F778BA"

    # Gradients
    GRADIENT_UP = [ACCENT_GREEN, "#238636"]
    GRADIENT_DOWN = [ACCENT_RED, "#DA3633"]
    GRADIENT_NEUTRAL = [ACCENT_BLUE, "#1F6FEB"]


# ============================================================
# DATA LOADING HELPERS
# ============================================================
def load_fred(series_name: str) -> pd.DataFrame:
    """Load FRED data from CSV."""
    path = DATA_DIR / f"{series_name}.csv"
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path, index_col=0, parse_dates=True)
    return df


def load_yfinance(ticker_name: str) -> pd.DataFrame:
    """Load Yahoo Finance data from CSV."""
    path = DATA_DIR / f"{ticker_name}.csv"
    if not path.exists():
        return pd.DataFrame()
    df = pd.read_csv(path, index_col=0, parse_dates=True)
    return df


def get_latest_value(df: pd.DataFrame, col: str = None) -> float:
    """Get most recent non-null value."""
    if df.empty:
        return 0.0
    if col:
        return df[col].dropna().iloc[-1]
    return df.iloc[:, 0].dropna().iloc[-1]


def pct_change_str(current: float, previous: float) -> str:
    """Format percentage change with sign."""
    if previous == 0:
        return "N/A"
    pct = ((current - previous) / abs(previous)) * 100
    sign = "+" if pct > 0 else ""
    return f"{sign}{pct:.2f}%"


# ============================================================
# REUSABLE CHART COMPONENTS
# ============================================================
class FinanceLineChart(VGroup):
    """Animated line chart with axes, labels, and value tracker."""

    def __init__(
        self,
        data: pd.DataFrame,
        x_col: str = None,
        y_col: str = None,
        x_range: list = None,
        y_range: list = None,
        color: str = FinanceColors.CHART_BLUE,
        stroke_width: float = 3,
        show_dots: bool = False,
        dot_radius: float = 0.04,
        animate: bool = True,
        run_time: float = 3,
        **kwargs
    ):
        super().__init__(**kwargs)

        if data.empty:
            return

        # Prepare data
        if x_col is None:
            x_vals = np.arange(len(data))
        else:
            x_vals = data[x_col].values if x_col in data.columns else np.arange(len(data))

        if y_col is None:
            y_vals = data.iloc[:, 0].values
        else:
            y_vals = data[y_col].values

        # Clean NaN
        mask = ~(np.isnan(x_vals) | np.isnan(y_vals))
        x_vals = x_vals[mask]
        y_vals = y_vals[mask]

        if len(x_vals) < 2:
            return

        # Store initial y for animate_in
        self._initial_y = float(y_vals[0])

        # Determine ranges
        if x_range is None:
            x_range = [float(x_vals.min()), float(x_vals.max()), (float(x_vals.max()) - float(x_vals.min())) / 5]
        if y_range is None:
            y_min, y_max = float(y_vals.min()), float(y_vals.max())
            padding = (y_max - y_min) * 0.1
            y_range = [y_min - padding, y_max + padding, (y_max - y_min) / 5]

        # Create axes
        self.axes = Axes(
            x_range=x_range,
            y_range=y_range,
            x_length=10,
            y_length=5.5,
            axis_config={
                "color": FinanceColors.TEXT_SECONDARY,
                "stroke_width": 1,
                "include_tip": False,
                "font_size": 20,
            },
            x_axis_config={
                "decimal_number_config": {"num_decimal_places": 0},
            },
            y_axis_config={
                "decimal_number_config": {"num_decimal_places": 1},
            },
            tips=False,
        )

        # Create line
        points = [self.axes.c2p(x, y) for x, y in zip(x_vals, y_vals)]
        self.line = VMobject()
        self.line.set_points_smoothly(points)
        self.line.set_stroke(color, width=stroke_width)

        # Optional dots
        self.dots = VGroup()
        if show_dots:
            for point in points:
                dot = Dot(point, radius=dot_radius, color=color, fill_opacity=1)
                self.dots.add(dot)

        # Value tracker dot (for animation)
        self.tracker_dot = Dot(points[0], radius=0.08, color=FinanceColors.ACCENT_YELLOW, fill_opacity=1)
        self.tracker_label = DecimalNumber(
            y_vals[0], num_decimal_places=2, color=FinanceColors.ACCENT_YELLOW, font_size=24
        ).next_to(self.tracker_dot, UP, buff=0.1)

        self.add(self.axes, self.line, self.dots, self.tracker_dot, self.tracker_label)

    def animate_in(self, scene: Scene, run_time: float = 3):
        """Animate the chart using its parent Scene."""

        scene.add(
            self.axes,
            self.dots,
            self.tracker_dot,
            self.tracker_label
        )

        self.tracker_label.set_value(self._initial_y)

        def update_label(mob):
            point = self.tracker_dot.get_center()
            _, y = self.axes.p2c(point)
            mob.set_value(y)
            mob.next_to(self.tracker_dot, UP, buff=0.1)

        self.tracker_label.add_updater(update_label)

        scene.play(
            Create(self.line),
            run_time=run_time,
            rate_func=linear
        )

        scene.play(
            MoveAlongPath(self.tracker_dot, self.line),
            run_time=run_time,
            rate_func=linear
        )

        self.tracker_label.remove_updater(update_label)


class FinanceBarChart(VGroup):
    """Animated bar chart for categorical data."""

    def __init__(
        self,
        categories: list,
        values: list,
        colors: list = None,
        bar_width: float = 0.6,
        show_values: bool = True,
        **kwargs
    ):
        super().__init__(**kwargs)

        if colors is None:
            colors = [FinanceColors.CHART_BLUE] * len(values)

        # Axes
        self.axes = Axes(
            x_range=[-0.5, len(categories) - 0.5, 1],
            y_range=[0, max(values) * 1.2, max(values) / 5],
            x_length=10,
            y_length=5.5,
            axis_config={
                "color": FinanceColors.TEXT_SECONDARY,
                "stroke_width": 1,
                "include_tip": False,
                "font_size": 20,
            },
            tips=False,
        )

        # Bars
        self.bars = VGroup()
        for i, (cat, val, color) in enumerate(zip(categories, values, colors)):
            bar = Rectangle(
                width=bar_width,
                height=val / max(values) * 5.5,
                fill_color=color,
                fill_opacity=0.8,
                stroke_color=color,
                stroke_width=1,
            )
            bar.move_to(self.axes.c2p(i, val / 2), aligned_edge=DOWN)
            self.bars.add(bar)

            if show_values:
                label = Text(f"{val:,.0f}", font_size=18, color=FinanceColors.TEXT_PRIMARY)
                label.next_to(bar, UP, buff=0.1)
                self.add(label)

        # Category labels
        self.cat_labels = VGroup()
        for i, cat in enumerate(categories):
            label = Text(str(cat), font_size=16, color=FinanceColors.TEXT_SECONDARY)
            label.next_to(self.axes.c2p(i, 0), DOWN, buff=0.2)
            self.cat_labels.add(label)

        self.add(self.axes, self.bars, self.cat_labels)

    def animate_in(self, scene: Scene, run_time: float = 2):
        """Animate the bar chart using its parent Scene."""
        scene.play(
            LaggedStart(*[GrowFromEdge(bar, DOWN) for bar in self.bars], lag_ratio=0.1),
            run_time=run_time,
        )


class FinanceTable(VGroup):
    """Clean data table for financial metrics."""

    def __init__(
        self,
        headers: list,
        rows: list[list],
        col_widths: list = None,
        header_color: str = FinanceColors.ACCENT_BLUE,
        row_colors: list = None,
        font_size: int = 20,
        **kwargs
    ):
        super().__init__(**kwargs)

        if row_colors is None:
            row_colors = [FinanceColors.PANEL_BG, FinanceColors.DARK_BG]

        # Build table data
        table_data = [headers] + rows

        if col_widths is None:
            col_widths = [2.5] * len(headers)

        self.table = Table(
            *table_data,
            col_widths=col_widths,
            include_outer_lines=True,
            line_config={"stroke_color": FinanceColors.TEXT_SECONDARY, "stroke_width": 1},
            element_to_mobject=lambda s: Text(str(s), font_size=font_size, color=FinanceColors.TEXT_PRIMARY),
        )

        # Style header
        for i in range(len(headers)):
            cell = self.table.get_entries((0, i))
            cell.set_color(header_color)
            cell.set_font_size(font_size + 2)

        # Alternate row colors
        for row_idx in range(1, len(table_data)):
            bg_color = row_colors[(row_idx - 1) % 2]
            for col_idx in range(len(headers)):
                cell = self.table.get_entries((row_idx, col_idx))
                cell.set_fill(bg_color, opacity=1)

        self.add(self.table)


# ============================================================
# UI COMPONENTS
# ============================================================
class TickerTape(VGroup):
    """Scrolling ticker tape at bottom of screen."""

    def __init__(
        self,
        items: list[tuple[str, float, float]],  # (symbol, price, change_pct)
        width: float = 14,
        height: float = 0.8,
        speed: float = 30,  # pixels per second
        **kwargs
    ):
        super().__init__(**kwargs)

        self.speed = speed
        self.items = items

        # Background
        bg = Rectangle(
            width=width,
            height=height,
            fill_color=FinanceColors.PANEL_BG,
            fill_opacity=1,
            stroke_color=FinanceColors.TEXT_SECONDARY,
            stroke_width=1,
        )

        # Content
        content = VGroup()
        for symbol, price, change in items:
            color = FinanceColors.ACCENT_GREEN if change >= 0 else FinanceColors.ACCENT_RED
            sign = "+" if change >= 0 else ""

            item = VGroup(
                Text(symbol, font_size=20, color=FinanceColors.TEXT_PRIMARY, weight=BOLD),
                Text(f"${price:,.2f}", font_size=20, color=FinanceColors.TEXT_PRIMARY),
                Text(f"{sign}{change:.2f}%", font_size=20, color=color, weight=BOLD),
            ).arrange(RIGHT, buff=0.3)

            content.add(item)

        content.arrange(RIGHT, buff=1.5)
        content.move_to(bg.get_center())

        self.add(bg, content)
        self.content = content
        self.bg = bg

    def start_scrolling(self, scene: Scene, duration: float = 10):
        """Start continuous scrolling animation."""
        total_width = self.content.width + self.bg.width

        def update(mob, dt):
            mob.content.shift(LEFT * self.speed * dt)
            # Wrap around
            if mob.content.get_right()[0] < mob.bg.get_left()[0]:
                mob.content.shift(RIGHT * total_width)

        self.add_updater(update)
        scene.wait(duration)
        self.remove_updater(update)


class LowerThird(VGroup):
    """Lower third graphic for speaker names, metrics, etc."""

    def __init__(
        self,
        title: str,
        subtitle: str = "",
        metric: str = "",
        metric_color: str = FinanceColors.ACCENT_BLUE,
        width: float = 12,
        height: float = 1.2,
        **kwargs
    ):
        super().__init__(**kwargs)

        # Background with gradient
        bg = RoundedRectangle(
            width=width,
            height=height,
            corner_radius=0.15,
            fill_color=FinanceColors.PANEL_BG,
            fill_opacity=0.95,
            stroke_color=FinanceColors.ACCENT_BLUE,
            stroke_width=2,
        )

        # Content
        content = VGroup()
        title_text = Text(title, font_size=28, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)
        content.add(title_text)

        if subtitle:
            sub_text = Text(subtitle, font_size=20, color=FinanceColors.TEXT_SECONDARY)
            content.add(sub_text)

        if metric:
            metric_text = Text(metric, font_size=32, color=metric_color, weight=BOLD)
            content.add(metric_text)

        content.arrange(DOWN, buff=0.05, aligned_edge=LEFT)
        content.move_to(bg.get_center()).shift(LEFT * 0.5)

        self.add(bg, content)

    def animate_in(self, scene: Scene, direction: str = "left", run_time: float = 0.5):
        """Animate lower third entering."""
        if direction == "left":
            self.shift(LEFT * 14)
            scene.play(self.animate.shift(RIGHT * 14), run_time=run_time, rate_func=rate_functions.ease_out_quart)
        elif direction == "bottom":
            self.shift(DOWN * 5)
            scene.play(self.animate.shift(UP * 5), run_time=run_time, rate_func=rate_functions.ease_out_quart)


class LogoReveal(Animation):
    """Animated logo/channel name reveal."""

    def __init__(self, text: str, font_size: int = 72, **kwargs):
        self.text_mob = Text(text, font_size=font_size, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)
        super().__init__(self.text_mob, **kwargs)

    def interpolate_mobject(self, alpha: float):
        if alpha < 0.5:
            # Scale up
            scale = alpha * 2
            self.text_mob.scale(scale)
            self.text_mob.set_opacity(alpha * 2)
        else:
            # Pulse
            scale = 1 + (alpha - 0.5) * 0.1
            self.text_mob.scale(scale / self.text_mob.get_scale())


class SectionTitle(VGroup):
    """Animated section divider."""

    def __init__(self, text: str, subtitle: str = "", **kwargs):
        super().__init__(**kwargs)

        main = Text(text, font_size=48, color=FinanceColors.TEXT_PRIMARY, weight=BOLD)
        line = Line(LEFT * 3, RIGHT * 3, color=FinanceColors.ACCENT_BLUE, stroke_width=3)
        line.next_to(main, DOWN, buff=0.3)

        self.add(main, line)

        if subtitle:
            sub = Text(subtitle, font_size=24, color=FinanceColors.TEXT_SECONDARY)
            sub.next_to(line, DOWN, buff=0.3)
            self.add(sub)

    def animate_in(self, scene: Scene, run_time: float = 1):
        scene.play(
            Write(self[0]),
            GrowFromCenter(self[1]),
            run_time=run_time,
        )
        if len(self) > 2:
            scene.play(FadeIn(self[2], shift=UP * 0.3), run_time=0.5)


# ============================================================
# ANIMATION HELPERS
# ============================================================
def number_count_up(scene: Scene, decimal_mob: DecimalNumber, target: float, run_time: float = 2):
    """Animate a DecimalNumber counting up to target."""
    scene.play(
        decimal_mob.animate.set_value(target),
        run_time=run_time,
        rate_func=rate_functions.ease_out_quart,
    )


def highlight_text(scene: Scene, text_mob: Text, color: str = FinanceColors.ACCENT_YELLOW, run_time: float = 0.5):
    """Briefly highlight text."""
    original_color = text_mob.color
    scene.play(text_mob.animate.set_color(color), run_time=run_time)
    scene.play(text_mob.animate.set_color(original_color), run_time=run_time)


def pulse_mob(scene: Scene, mob: VMobject, scale_factor: float = 1.1, run_time: float = 0.5):
    """Quick pulse animation."""
    scene.play(mob.animate.scale(scale_factor), run_time=run_time / 2)
    scene.play(mob.animate.scale(1 / scale_factor), run_time=run_time / 2)


# ============================================================
# BASE SCENE CLASS
# ============================================================
class FinanceScene(Scene):
    """Base scene with common setup for finance videos."""

    def setup(self):
        self.camera.background_color = FinanceColors.DARK_BG
        self.default_font = "JetBrains Mono"  # Install or change to system font

    def add_watermark(self, text: str = "@YourChannel", opacity: float = 0.3):
        """Add channel watermark."""
        watermark = Text(text, font_size=24, color=FinanceColors.TEXT_SECONDARY, opacity=opacity)
        watermark.to_corner(DR, buff=0.5)
        self.add(watermark)
        return watermark

    def add_timestamp(self, date_str: str = None):
        """Add date timestamp."""
        if date_str is None:
            from datetime import datetime
            date_str = datetime.now().strftime("%B %d, %Y")
        stamp = Text(date_str, font_size=20, color=FinanceColors.TEXT_SECONDARY)
        stamp.to_corner(DL, buff=0.5)
        self.add(stamp)
        return stamp

    def wait_beat(self, beats: float = 1):
        """Wait for narrative beat."""
        self.wait(beats * 0.8)


# ============================================================
# EXPORTS
# ============================================================
__all__ = [
    # Colors
    "FinanceColors",
    # Data
    "load_fred",
    "load_yfinance",
    "get_latest_value",
    "pct_change_str",
    # Charts
    "FinanceLineChart",
    "FinanceBarChart",
    "FinanceTable",
    # UI
    "TickerTape",
    "LowerThird",
    "LogoReveal",
    "SectionTitle",
    # Helpers
    "number_count_up",
    "highlight_text",
    "pulse_mob",
    # Base
    "FinanceScene",
]