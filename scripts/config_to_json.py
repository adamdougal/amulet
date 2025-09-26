#!/usr/bin/env python
"""
Script to validate and convert config file from YAML to JSON
"""

import argparse
import sys

from amulet.config import Config

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("config_file", help="The path to the config file.", type=str)
    args = parser.parse_args()

    try:
        config = Config.from_file(args.config_file)
        print(config.model_dump_json())
    except Exception as e:
        print(str(e), file=sys.stderr)
        sys.exit(1)
