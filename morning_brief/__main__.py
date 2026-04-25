"""Entry point for the `brief` console script."""
from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

from .app import BriefApp
from .config import load_brief, default_config_path


def main() -> int:
    parser = argparse.ArgumentParser(
        prog="brief",
        description="POTUS-model personal Morning Brief — terminal TUI.",
    )
    parser.add_argument(
        "config",
        nargs="?",
        default=None,
        help="Path to brief YAML or JSON. Defaults to $MORNING_BRIEF_CONFIG or ~/.config/morning-brief/brief.yaml.",
    )
    parser.add_argument(
        "--sample",
        action="store_true",
        help="Render the bundled sample brief instead of your config.",
    )
    args = parser.parse_args()

    if args.sample:
        path = Path(__file__).parent / "data" / "sample_brief.yaml"
    elif args.config:
        path = Path(args.config).expanduser()
    else:
        path = default_config_path()

    if not path.exists():
        print(f"brief: no config at {path}", file=sys.stderr)
        print(
            "       run `brief --sample` to see what one looks like, or copy"
            " examples/brief.example.yaml to ~/.config/morning-brief/brief.yaml",
            file=sys.stderr,
        )
        return 2

    try:
        brief = load_brief(path)
    except Exception as e:
        print(f"brief: failed to load {path}: {e}", file=sys.stderr)
        return 1

    BriefApp(brief=brief, config_path=path).run()
    return 0


if __name__ == "__main__":
    sys.exit(main())
