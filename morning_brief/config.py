"""Brief config loading."""
from __future__ import annotations

import json
import os
from pathlib import Path

import yaml


def default_config_path() -> Path:
    env = os.environ.get("MORNING_BRIEF_CONFIG")
    if env:
        return Path(env).expanduser()
    xdg = os.environ.get("XDG_CONFIG_HOME")
    if xdg:
        return Path(xdg).expanduser() / "morning-brief" / "brief.yaml"
    return Path.home() / ".config" / "morning-brief" / "brief.yaml"


def load_brief(path: Path) -> dict:
    text = path.read_text()
    if path.suffix in (".yml", ".yaml"):
        data = yaml.safe_load(text)
    elif path.suffix == ".json":
        data = json.loads(text)
    else:
        raise ValueError(f"unsupported brief format: {path.suffix}")
    if not isinstance(data, dict) or "items" not in data:
        raise ValueError("brief must be a mapping with an 'items' key")
    return data
