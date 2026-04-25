"""Trump-model visual primitives. Each renders a brief item in compressed form."""
from __future__ import annotations

from typing import Any

from rich.console import RenderableType
from rich.table import Table
from rich.text import Text
from textual.containers import Vertical
from textual.widgets import Static


def _safe(d: dict, key: str, default: Any = "") -> Any:
    return d.get(key, default) if isinstance(d, dict) else default


def render_bar(value: float, max_value: float, width: int = 16) -> str:
    if max_value <= 0:
        return "░" * width
    filled = int(round((value / max_value) * width))
    filled = max(0, min(width, filled))
    return "█" * filled + "░" * (width - filled)


def render_sparkline(values: list[float]) -> str:
    if not values:
        return ""
    blocks = "▁▂▃▄▅▆▇█"
    lo, hi = min(values), max(values)
    span = hi - lo if hi > lo else 1
    return "".join(blocks[min(len(blocks) - 1, int((v - lo) / span * (len(blocks) - 1)))] for v in values)


class BarMetric(Static):
    """A labelled bar with current/max and a delta line. Used for runway, money, etc."""

    DEFAULT_CSS = """
    BarMetric {
        height: auto;
        padding: 0 1;
    }
    """

    def __init__(self, item: dict, **kw):
        self.item = item
        super().__init__(**kw)

    def render(self) -> RenderableType:
        label = _safe(self.item, "label", "METRIC")
        value = _safe(self.item, "value", 0)
        unit = _safe(self.item, "unit", "")
        bar = _safe(self.item, "bar", {})
        bar_str = render_bar(_safe(bar, "value", 0), _safe(bar, "max", 1))
        primary = _safe(self.item, "primary", "")
        delta = _safe(self.item, "delta", "")

        t = Text()
        t.append(f"  💰 {label:<10}", style="bold")
        t.append(f"{value}{unit}  ", style="bold yellow")
        t.append(f"{bar_str}  ", style="green")
        if primary:
            t.append(f"{primary}", style="dim")
        if delta:
            t.append(f"\n                                       {delta}", style="red")
        return t


class Top3(Static):
    """Three headline items, numbered. The drillable centerpiece."""

    DEFAULT_CSS = """
    Top3 { height: auto; padding: 0 1; }
    """

    def __init__(self, item: dict, **kw):
        self.item = item
        super().__init__(**kw)

    def render(self) -> RenderableType:
        headlines = _safe(self.item, "headlines", [])
        t = Text()
        t.append("  🔥 TOP 3 TODAY\n", style="bold red")
        for i, h in enumerate(headlines[:3], start=1):
            circle = "①②③④⑤"[i - 1]
            t.append(f"   {circle}  ", style="bold")
            t.append(f"{h}\n")
        return t


class DeadlineList(Static):
    """Countdown to the next N items with dates."""

    DEFAULT_CSS = """
    DeadlineList { height: auto; padding: 0 1; }
    """

    def __init__(self, item: dict, **kw):
        self.item = item
        super().__init__(**kw)

    def render(self) -> RenderableType:
        deadlines = _safe(self.item, "deadlines", [])
        horizon = _safe(self.item, "horizon_days", 30)
        t = Text()
        t.append(f"  ⏰ DEADLINE WATCH (next {horizon}d)\n", style="bold cyan")
        if not deadlines:
            t.append("       (clear)\n", style="dim")
            return t
        for d in deadlines:
            days = _safe(d, "days", 0)
            text = _safe(d, "text", "")
            style = "red bold" if days <= 3 else ("yellow" if days <= 7 else "white")
            t.append(f"     {days:>2}d  ", style=style)
            t.append(f"{text}\n")
        return t


class BodyIndicators(Static):
    """Sleep / outdoor / mood glyphs + a sparkline trend."""

    DEFAULT_CSS = """
    BodyIndicators { height: auto; padding: 0 1; }
    """

    def __init__(self, item: dict, **kw):
        self.item = item
        super().__init__(**kw)

    def render(self) -> RenderableType:
        sleep = _safe(self.item, "sleep", {})
        outdoor = _safe(self.item, "outdoor", {})
        mood = _safe(self.item, "mood", {})
        spark_values = _safe(self.item, "trend", [])

        def fmt(label: str, m: dict, default_unit: str) -> tuple[str, str]:
            v = _safe(m, "value", None)
            unit = _safe(m, "unit", default_unit)
            status = _safe(m, "status", "ok")
            glyph = {"warn": "⚠️ ", "alert": "🔴 ", "ok": "  "}.get(status, "  ")
            if v is None:
                return label, f"—  {glyph}"
            return label, f"{v}{unit} {glyph}"

        t = Text()
        t.append("  🫀 BODY    ", style="bold magenta")
        for label, m, unit in [("sleep", sleep, "h"), ("outdoor", outdoor, "m"), ("mood", mood, "")]:
            l, v = fmt(label, m, unit)
            t.append(f"{l} ", style="dim")
            t.append(f"{v}  ")
        if spark_values:
            t.append(f"\n            {len(spark_values)}d trend: ")
            t.append(render_sparkline(spark_values), style="bright_magenta")
        return t


class OneThing(Static):
    """The single news / insight item."""

    DEFAULT_CSS = """
    OneThing { height: auto; padding: 0 1; }
    """

    def __init__(self, item: dict, **kw):
        self.item = item
        super().__init__(**kw)

    def render(self) -> RenderableType:
        body = _safe(self.item, "body", "")
        t = Text()
        t.append("  📰 ONE THING\n", style="bold blue")
        for line in str(body).splitlines():
            t.append(f"   {line}\n")
        return t


WIDGET_REGISTRY = {
    "bar_metric": BarMetric,
    "top3": Top3,
    "deadlines": DeadlineList,
    "body": BodyIndicators,
    "one_thing": OneThing,
}


def widget_for(item: dict) -> Static | None:
    typ = _safe(item, "type")
    cls = WIDGET_REGISTRY.get(typ)
    if cls is None:
        return Static(f"  [unknown widget type: {typ}]")
    return cls(item)
