"""Kimi Code entry point for the shared study broker."""
import argparse
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from core import study


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    study.register(parser.add_subparsers(required=True))
    try:
        result = study.cli(parser.parse_args(), "kimi-code")
        if result is not None:
            print(json.dumps(result, ensure_ascii=False, indent=2))
    except (ValueError, OSError, KeyError) as exc:
        parser.error(str(exc))
