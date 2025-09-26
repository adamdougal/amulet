#!/usr/bin/env python
"""
Script to generate and save JSON schema from amulet.config.Config
"""

import json
from pathlib import Path

from amulet.config import Config

if __name__ == "__main__":
    repo_root = (Path(__file__) / ".." / "..").resolve()

    with open(repo_root / "config.schema.json", "w") as f:
        json.dump(Config.model_json_schema(), f, indent=2)
