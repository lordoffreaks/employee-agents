#!/usr/bin/env python3
"""Validate an instance: agents.json and the briefs it points to."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agents_lib import InstanceError, find_instance, validate  # noqa: E402


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance", help="instance folder (default: $AGENTS_HOME or current folder)")
    args = parser.parse_args(argv)
    try:
        root = find_instance(args.instance)
        errors = validate(root)
    except InstanceError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    if errors:
        print(f"{root}: {len(errors)} problem(s)", file=sys.stderr)
        for e in errors:
            print(f"  - {e}", file=sys.stderr)
        return 1
    print(f"{root}: ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
