# morning-brief

A POTUS-model personal morning brief, in your terminal.

Three principles:

1. **Brevity is the deliverable.** If it's longer than one screen, it failed.
2. **Visual carries the load.** Bars, sparklines, glyphs, big numbers. Words are the fallback.
3. **Curation, not balance.** Three things, picked. No "here are all your concerns".

It's a TUI — no web server, no daemon, no cloud. You generate a `brief.yaml` somewhere (cron, agent, manual edit), and `brief` renders it as a focused two-level drill-down view in your terminal.

```
═══════════════════════════════════════════════════════════
  MORNING BRIEF · Sat 2026-04-25 · 07:30
═══════════════════════════════════════════════════════════

  💰 RUNWAY    14w  ████████░░░░░░░░  £4,820 in
                                       £180 vs plan ▼

  🔥 TOP 3 TODAY
   ①  Project A: blocker reply due Mon. Silent Fri.
   ②  Boots: wax arrived. On the bench, not the floor.
   ③  Side-project: 0 commits this week.

  ⏰ DEADLINE WATCH (next 30d)
       3d  Project A reply window closes
      11d  Quarterly tax filing
      19d  Domain renewal

  🫀 BODY    sleep 5h ⚠️   outdoor 0m ⚠️   mood —
            14d trend: ▂▃▂▁▂▃▂▁▂▁▁▁▁▁

  📰 ONE THING
   DWD ICON now publishes hourly grids for all Europe.
   Free, CC-BY 4.0. Replaces ~$10k/yr from commercial providers.

═══════════════════════════════════════════════════════════
```

Press `Enter` on any item to drill in. `Esc` back. `o` to lazy-open a source.

## Why a "POTUS model"

The President of the United States receives a daily intelligence briefing — the *PDB* — produced by the entire Intelligence Community. Different administrations consume it differently. Recent ones (Obama, Biden) treated it as a long written product, read carefully, annotated. Trump consumed it differently: short, oral, visual, opinionated, two or three times a week instead of daily.

Whatever you think of the man, the *format* is interesting: aggressive curation, hard cap on items, headline-driven, charts over paragraphs, editorial spine. It's a known-good interface for someone with low tolerance for prose and high need for signal.

`morning-brief` is that format, applied to your own life. Daily, but tiny — a 60-second read. Visual. Curated to a hard limit. Editorial in tone, observational in voice.

It's especially friendly to AuDHD / executive-function constraints, because it never demands action. No "next steps" block. No "what do you want to do today?". Information visible, autonomy intact.

## Install

```bash
pip install morning-brief
```

Or from source:

```bash
git clone https://github.com/duncwmac-hub/morning-brief
cd morning-brief
pip install -e .
```

## Quick start

```bash
brief --sample                          # see what it looks like
mkdir -p ~/.config/morning-brief
cp examples/brief.example.yaml ~/.config/morning-brief/brief.yaml
$EDITOR ~/.config/morning-brief/brief.yaml
brief                                   # render your own
```

Default config path: `~/.config/morning-brief/brief.yaml`. Override with `MORNING_BRIEF_CONFIG=...` or pass a path argument.

## Keys

| Key            | Action                              |
| -------------- | ----------------------------------- |
| `j` / `↓`      | next item                           |
| `k` / `↑`      | previous item                       |
| `Enter` / `␣`  | drill into focused item             |
| `1`–`9`        | jump to nth item                    |
| `Esc` / `h`    | back from detail                    |
| `o`            | open a source attached to the item  |
| `r`            | reload the brief from disk          |
| `?`            | help                                |
| `q`            | quit                                |

## How the timing works

`morning-brief` does not generate the brief. It renders one. You produce `brief.yaml` however you like — a cron'd Python script, a Claude Code agent run from `launchd`, an LLM-driven pipeline, manual editing.

The drill-down model is **fixed two-level** (headline → detail), and timing is **hybrid**: both screens are pre-rendered from your YAML so navigation is instant, but `sources` attached to a detail page are opened *lazily* — when you press `o`, it shells out to `open` (macOS) for a URL or file. So expensive things (a surveyor PDF, a full bank export, a long email thread) only get loaded when you actually want to look at them.

If you later want variable depth or graph-linked items, the schema can extend without breaking — but two-level catches 95% of practical use.

## Item types

Five widget types ship by default. Each has a top-level rendering (compressed for the headline screen) and a `detail` field (free-form text or list of `{label, text}` for the drill-in).

- **`bar_metric`** — a number with a bar, primary line, optional delta. Use for runway, energy, anything trend-bearing.
- **`top3`** — three headline-style items, the centerpiece. Each can have its own labelled detail block.
- **`deadlines`** — a sorted countdown list (days to go), with colour cues for urgency.
- **`body`** — sleep / outdoor / mood glyphs and a 14-day sparkline trend.
- **`one_thing`** — a single news or insight item. Stop at one.

Adding your own widget type is one class in `morning_brief/widgets.py`. PRs welcome.

## Wiring it to data

The minimum loop:

```bash
# at 07:30 daily, via cron / launchd
generate-brief.py > ~/.config/morning-brief/brief.yaml
```

Where `generate-brief.py` is yours — pull from your bank export, your calendar, your task list, your gbrain, whatever. The shape of `brief.yaml` is defined by `examples/brief.example.yaml`.

## Design notes

If you want to know why each design choice is what it is — brevity cap, hard `top3` limit, no "next actions" block, the body block sitting alongside money — see [`docs/design.md`](docs/design.md).

## License

MIT. Do whatever you like.
