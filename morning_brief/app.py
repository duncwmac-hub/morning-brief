"""The Textual app — HeadlineScreen and DetailScreen with fixed 2-level drill-down."""
from __future__ import annotations

import subprocess
from datetime import datetime
from pathlib import Path
from typing import Any

from rich.text import Text
from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Vertical, VerticalScroll
from textual.reactive import reactive
from textual.screen import Screen
from textual.widget import Widget
from textual.widgets import Footer, Header, Static

from .widgets import widget_for


class FocusableItem(Vertical):
    """Wraps an item widget so we can focus / select it for drill-down."""

    DEFAULT_CSS = """
    FocusableItem {
        height: auto;
        margin: 0 1;
        padding: 0;
        border: tall transparent;
    }
    FocusableItem:focus {
        border: tall $accent;
    }
    """

    can_focus = True

    def __init__(self, item: dict, index: int, **kw):
        super().__init__(**kw)
        self.item = item
        self.index = index

    def compose(self) -> ComposeResult:
        w = widget_for(self.item)
        if w is not None:
            yield w


class HeadlineScreen(Screen):
    """The default top-level view. All items rendered in compressed form."""

    BINDINGS = [
        Binding("j", "focus_next", "next", show=False),
        Binding("down", "focus_next", "next", show=False),
        Binding("k", "focus_previous", "prev", show=False),
        Binding("up", "focus_previous", "prev", show=False),
        Binding("enter", "drill", "drill in"),
        Binding("space", "drill", "drill in", show=False),
        Binding("1", "drill_index", "jump", show=False),
        Binding("2", "drill_index", "jump", show=False),
        Binding("3", "drill_index", "jump", show=False),
        Binding("4", "drill_index", "jump", show=False),
        Binding("5", "drill_index", "jump", show=False),
        Binding("6", "drill_index", "jump", show=False),
        Binding("7", "drill_index", "jump", show=False),
        Binding("8", "drill_index", "jump", show=False),
        Binding("9", "drill_index", "jump", show=False),
        Binding("r", "refresh_brief", "refresh"),
        Binding("q", "quit", "quit"),
        Binding("question_mark", "show_help", "help"),
    ]

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static(self._title_line(), id="title")
        with VerticalScroll(id="items"):
            for i, item in enumerate(self.app.brief.get("items", [])):
                yield FocusableItem(item, index=i, id=f"item-{i}")
        yield Footer()

    def on_mount(self) -> None:
        first = self.query("FocusableItem").first()
        if first is not None:
            first.focus()

    def _title_line(self) -> str:
        date = self.app.brief.get("date") or datetime.now().strftime("%a %Y-%m-%d")
        title = self.app.brief.get("title", "DUNCAN BRIEF")
        time_str = datetime.now().strftime("%H:%M")
        bar = "═" * 59
        return f"{bar}\n  {title} · {date} · {time_str}\n{bar}"

    def action_drill(self) -> None:
        focused = self.focused
        if isinstance(focused, FocusableItem):
            self.app.push_screen(DetailScreen(focused.item, focused.index))

    def action_drill_index(self) -> None:
        # 1-9 maps to first 9 items; bound by digit
        key = self.app._last_key  # set on App.on_key
        try:
            idx = int(key) - 1
        except (TypeError, ValueError):
            return
        items = self.app.brief.get("items", [])
        if 0 <= idx < len(items):
            self.app.push_screen(DetailScreen(items[idx], idx))

    def action_refresh_brief(self) -> None:
        self.app.reload_brief()
        self.refresh(recompose=True)

    def action_show_help(self) -> None:
        self.app.push_screen(HelpScreen())


class DetailScreen(Screen):
    """The drilled-in view for a single item.

    Hybrid timing: the headline + this expanded view are pre-rendered from the
    brief file. "Open source" actions (when the item carries a `sources:` list)
    fire on demand — that's the lazy-loaded layer.
    """

    BINDINGS = [
        Binding("escape", "back", "back"),
        Binding("backspace", "back", "back", show=False),
        Binding("h", "back", "back", show=False),
        Binding("left", "back", "back", show=False),
        Binding("o", "open_source", "open source"),
        Binding("q", "quit", "quit"),
    ]

    def action_back(self) -> None:
        self.app.pop_screen()

    def __init__(self, item: dict, index: int):
        super().__init__()
        self.item = item
        self.index = index

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static(self._title(), id="detail-title")
        yield VerticalScroll(Static(self._body(), id="detail-body"), id="detail-scroll")
        yield Footer()

    def _title(self) -> str:
        label = self.item.get("label") or self.item.get("type", "ITEM").upper()
        bar = "═" * 59
        return f"{bar}\n  ↩  {label}  (esc to go back)\n{bar}"

    def _body(self) -> Text:
        detail = self.item.get("detail")
        t = Text()
        if detail is None:
            t.append("\n  (no detail provided for this item)\n", style="dim")
            return t
        if isinstance(detail, str):
            for line in detail.splitlines():
                t.append(f"  {line}\n")
        elif isinstance(detail, list):
            for entry in detail:
                if isinstance(entry, dict):
                    label = entry.get("label", entry.get("id", ""))
                    text = entry.get("text", "")
                    if label:
                        t.append(f"\n  ▸ {label}\n", style="bold cyan")
                    for line in str(text).splitlines():
                        t.append(f"    {line}\n")
                else:
                    t.append(f"  {entry}\n")
        else:
            t.append(f"  {detail}\n")

        sources = self.item.get("sources", [])
        if sources:
            t.append("\n  ── sources (press 'o' to open) ──\n", style="dim")
            for s in sources:
                t.append(f"    • {s}\n", style="dim")

        return t

    def action_open_source(self) -> None:
        sources = self.item.get("sources", [])
        if not sources:
            self.app.notify("No sources on this item.", severity="warning")
            return
        # Lazy-load: actually open the first source. URLs go to browser; paths
        # go to the default app.
        target = sources[0]
        try:
            if target.startswith(("http://", "https://")):
                subprocess.Popen(["open", target])
            else:
                subprocess.Popen(["open", str(Path(target).expanduser())])
            self.app.notify(f"Opened: {target}")
        except Exception as e:
            self.app.notify(f"Failed: {e}", severity="error")


class HelpScreen(Screen):
    BINDINGS = [
        Binding("escape", "back", "close"),
        Binding("q", "back", "close", show=False),
        Binding("question_mark", "back", "close", show=False),
    ]

    def action_back(self) -> None:
        self.app.pop_screen()

    def compose(self) -> ComposeResult:
        yield Header()
        yield Static(
            Text.from_markup(
                "\n  [bold]Keys[/bold]\n\n"
                "    [cyan]j/k[/cyan] or [cyan]↑/↓[/cyan]   move between items\n"
                "    [cyan]Enter[/cyan] / [cyan]Space[/cyan] drill into focused item\n"
                "    [cyan]1–9[/cyan]            jump to nth item\n"
                "    [cyan]Esc[/cyan] / [cyan]h[/cyan]      back from detail\n"
                "    [cyan]o[/cyan]              open source attached to detail (lazy)\n"
                "    [cyan]r[/cyan]              reload the brief from disk\n"
                "    [cyan]?[/cyan]              this help\n"
                "    [cyan]q[/cyan]              quit\n\n"
                "  [dim]Esc to close.[/dim]\n"
            ),
            id="help-body",
        )
        yield Footer()


class BriefApp(App):
    """morning-brief — POTUS-model personal Morning Brief."""

    CSS = """
    Screen { background: $surface; }
    #title { padding: 1 1 0 1; color: $accent; }
    #detail-title { padding: 1 1 0 1; color: $accent; }
    #detail-body { padding: 1 2; }
    #items { padding: 1 0; }
    """

    BINDINGS = [Binding("ctrl+c", "quit", "quit", show=False)]

    def __init__(self, brief: dict, config_path: Path):
        super().__init__()
        self.brief = brief
        self.config_path = config_path
        self._last_key: str | None = None

    def on_mount(self) -> None:
        self.push_screen(HeadlineScreen())

    def on_key(self, event) -> None:
        # Capture last key so HeadlineScreen.action_drill_index can read digits.
        self._last_key = event.key

    def reload_brief(self) -> None:
        from .config import load_brief
        try:
            self.brief = load_brief(self.config_path)
            self.notify("Brief reloaded.")
        except Exception as e:
            self.notify(f"Reload failed: {e}", severity="error")
