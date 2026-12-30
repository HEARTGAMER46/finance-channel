# ============================================================
# REUSABLE CHART COMPONENTS
# ============================================================

class FinanceLineChart(VGroup):
    """Reusable animated line chart."""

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
        animate: bool = False,
        run_time: float = 3,
        **kwargs
    ):
        super().__init__(**kwargs)

        if data is None or data.empty:
            raise ValueError("FinanceLineChart received empty data.")

        # Prepare X values
        if x_col and x_col in data.columns:
            x_vals = pd.to_numeric(
                data[x_col], errors="coerce"
            ).to_numpy(dtype=float)
        else:
            x_vals = np.arange(len(data), dtype=float)

        # Prepare Y values
        if y_col and y_col in data.columns:
            y_vals = pd.to_numeric(
                data[y_col], errors="coerce"
            ).to_numpy(dtype=float)
        else:
            y_vals = pd.to_numeric(
                data.iloc[:, 0], errors="coerce"
            ).to_numpy(dtype=float)

        # Remove invalid values
        mask = np.isfinite(x_vals) & np.isfinite(y_vals)
        x_vals = x_vals[mask]
        y_vals = y_vals[mask]

        if len(x_vals) < 2:
            raise ValueError("At least two valid data points are required.")

        # Calculate ranges
        x_min, x_max = float(x_vals.min()), float(x_vals.max())
        y_min, y_max = float(y_vals.min()), float(y_vals.max())

        if x_range is None:
            x_padding = max((x_max - x_min) * 0.02, 0.5)
            x_step = max((x_max - x_min) / 5, 1)
            x_range = [
                x_min - x_padding,
                x_max + x_padding,
                x_step
            ]

        if y_range is None:
            y_padding = max((y_max - y_min) * 0.1, abs(y_max) * 0.01, 1)
            y_step = max((y_max - y_min + 2 * y_padding) / 5, 1)

            y_range = [
                y_min - y_padding,
                y_max + y_padding,
                y_step
            ]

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
            tips=False,
        )

        # Create line
        points = [
            self.axes.c2p(x, y)
            for x, y in zip(x_vals, y_vals)
        ]

        self.line = VMobject()
        self.line.set_points_smoothly(points)
        self.line.set_stroke(color, width=stroke_width)

        # Optional dots
        self.dots = VGroup()

        if show_dots:
            for point in points:
                self.dots.add(
                    Dot(
                        point,
                        radius=dot_radius,
                        color=color
                    )
                )

        # Tracker
        self.tracker_dot = Dot(
            points[0],
            radius=0.08,
            color=FinanceColors.ACCENT_YELLOW
        )

        self.tracker_label = DecimalNumber(
            y_vals[0],
            num_decimal_places=2,
            color=FinanceColors.ACCENT_YELLOW,
            font_size=24
        )

        self.tracker_label.next_to(
            self.tracker_dot, UP, buff=0.1
        )

        self.add(
            self.axes,
            self.line,
            self.dots,
            self.tracker_dot,
            self.tracker_label
        )

        self._initial_y = float(y_vals[0])

        if animate:
            raise ValueError(
                "Use chart.animate_in(scene) instead of animate=True."
            )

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
    """Reusable animated bar chart."""

    def __init__(
        self,
        categories: list,
        values: list,
        colors: list = None,
        bar_width: float = 0.6,
        show_values: bool = True,
        animate: bool = False,
        run_time: float = 2,
        **kwargs
    ):
        super().__init__(**kwargs)

        if not categories or not values:
            raise ValueError("Categories and values cannot be empty.")

        if len(categories) != len(values):
            raise ValueError("Categories and values must have equal lengths.")

        if any(float(v) < 0 for v in values):
            raise ValueError("Bar chart values must be non-negative.")

        if colors is None:
            colors = [FinanceColors.CHART_BLUE] * len(values)

        if len(colors) < len(values):
            colors = colors + [FinanceColors.CHART_BLUE] * (
                len(values) - len(colors)
            )

        max_value = max(float(v) for v in values)
        max_value = max(max_value, 1)

        # Axes
        self.axes = Axes(
            x_range=[-0.5, len(categories) - 0.5, 1],
            y_range=[0, max_value * 1.2, max(max_value / 5, 1)],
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
        self.value_labels = VGroup()

        for i, (category, value, color) in enumerate(
            zip(categories, values, colors)
        ):
            value = float(value)

            bar = Rectangle(
                width=bar_width,
                height=max(value / max_value * 5.5, 0.001),
                fill_color=color,
                fill_opacity=0.8,
                stroke_color=color,
                stroke_width=1,
            )

            bar.move_to(
                self.axes.c2p(i, value / 2),
                aligned_edge=DOWN
            )

            self.bars.add(bar)

            if show_values:
                label = Text(
                    f"{value:,.0f}",
                    font_size=18,
                    color=FinanceColors.TEXT_PRIMARY
                )
                label.next_to(bar, UP, buff=0.1)
                self.value_labels.add(label)

        # Category labels
        self.cat_labels = VGroup()

        for i, category in enumerate(categories):
            label = Text(
                str(category),
                font_size=16,
                color=FinanceColors.TEXT_SECONDARY
            )

            label.next_to(
                self.axes.c2p(i, 0),
                DOWN,
                buff=0.2
            )

            self.cat_labels.add(label)

        self.add(
            self.axes,
            self.bars,
            self.cat_labels,
            self.value_labels
        )

        if animate:
            raise ValueError(
                "Use chart.animate_in(scene) instead of animate=True."
            )

    def animate_in(self, scene: Scene, run_time: float = 2):
        """Animate bars using the parent Scene."""

        scene.add(
            self.axes,
            self.cat_labels,
            self.value_labels
        )

        scene.play(
            LaggedStart(
                *[
                    GrowFromEdge(bar, DOWN)
                    for bar in self.bars
                ],
                lag_ratio=0.1
            ),
            run_time=run_time
        )

        if len(self.value_labels) > 0:
            scene.play(
                FadeIn(self.value_labels),
                run_time=0.4
            )
