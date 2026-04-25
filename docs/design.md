# Design notes

This document is the *why*. The README is the *what*.

## The POTUS-model premise

Different presidents consume the President's Daily Brief (PDB) differently:

- **Obama / Biden**: long written product, read carefully, annotated.
- **Bush 43**: oral delivery, daily, with Q&A.
- **Trump**: short, oral or visual, opinionated, 2–3 times a week.

There's no single "right" answer — each format is fitted to the consumer. But the Trump-model deserves a serious look, separated from the politics, because it's a known-good interface for someone with **low tolerance for prose and high need for signal**.

That description fits a lot of people. It particularly fits people with executive-function constraints — AuDHD, ADHD, post-burnout, chronic illness — for whom a 12-page written brief is a non-starter regardless of how good its content is.

## What we kept from the Trump model

- **Hard brevity cap**: one screen, full stop.
- **Visual primacy**: bars, sparklines, glyphs, big numbers do the work prose would otherwise do.
- **Hard item limit**: three headlines, never more. If only two are worth flagging, ship two.
- **Headline tone**: each item is what the chyron would say. State; don't argue.
- **Editorial spine**: the producer is allowed — required — to curate, not enumerate.
- **One news item, not a digest**: the single thing most likely to matter, in two lines.

## What we dropped from the Trump model

- **Political swagger.** The original was opinionated in a partisan way. The personal version is opinionated only about *what's worth your attention*, not about who's a winner or a loser.
- **Infrequency.** Trump took briefings 2–3× per week. Our brief fires daily — but tiny. Brevity is the discipline, not infrequency.
- **Oral delivery.** Trump's was largely oral. This is text. Could be wrapped in TTS easily; not the default.

## What we added (for the AuDHD / PDA reader)

- **No "next actions" block.** Standard daily briefs end with "today's priorities" or "recommended steps". This one doesn't. Information visible, autonomy intact. PDA-safe.
- **Body data is structural.** Sleep, outdoor, mood live alongside money — same tier, same screen. They're not relegated to a "wellbeing" section, because for an EF-constrained reader, body state is upstream of everything else.
- **Skip-condition logic.** If a section has nothing material, it's omitted, not padded. Standard briefs print headers anyway. This one deletes them.
- **Observation tone, never demand.** "Boots are on the bench, not the floor" is allowed. "You should wax the boots" is not. A subtle but load-bearing constraint.

## Why fixed two-level drill-down

Three reasons:

1. **Predictable navigation.** The user never wonders how deep they are. Headline or detail. Esc or back.
2. **Cheap to produce.** A two-level renderer is a weekend's worth of code. Variable-depth is a project.
3. **Sufficient.** In practice, the third level you'd want is "the actual emails" or "the actual transactions". Those should be opened in the right tool — your mail client, your bank — not viewed in the TUI. That's what `sources:` and lazy `open` cover.

If real use shows the limit chafes, the schema upgrades cleanly: add nested `items:` under any item, or add `links:` for graph-style cross-references.

## Why hybrid timing

- **Pre-render the brief and the detail** so navigation is instant. Latency in the headline view kills the format.
- **Lazy-load sources** because they're expensive (PDFs, full email threads, raw exports) and rarely opened. Pre-rendering them would slow brief generation and cache stale data you'll never look at.

## Why these five widgets

The five baked-in types each map to a distinct cognitive function the brief serves:

- **`bar_metric`** → "where do I stand?" (runway, capacity, key indicator)
- **`top3`** → "what's worth my attention today?"
- **`deadlines`** → "what's coming?"
- **`body`** → "what's the upstream signal?"
- **`one_thing`** → "what should I know?"

Add a sixth only if you can name a sixth distinct function. Don't add a sixth because you have a sixth piece of data.

## Things deliberately not in this project

- **Brief generation.** The renderer doesn't know how to produce briefs. That's your business — your data sources are personal, your filters are personal, your editorial voice is personal. We render any well-formed YAML.
- **Storage of historical briefs.** Yesterday's brief is yesterday's. If you want a log, write `cp brief.yaml ~/.config/morning-brief/log/$(date +%F).yaml` in your generator.
- **Cloud sync.** Your brief is local. If you want it on your phone, render it to a file and view it however.
- **Notifications.** This is a thing you read, not a thing that yells at you.

## Open extension points

- New widget types: subclass `Static`, register in `WIDGET_REGISTRY`.
- New keybindings: edit `BINDINGS` on the relevant `Screen`.
- Theme: Textual's CSS-like theming applies; tweak `BriefApp.CSS`.
