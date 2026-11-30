#!/usr/bin/env python3
"""Render templates/map.html with an instance's agents.json into <instance>/out/my-agent-map.html."""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from agents_lib import InstanceError, find_instance, load_agents, validate  # noqa: E402

FRAMEWORK = Path(__file__).resolve().parent.parent
TEMPLATE = FRAMEWORK / "templates" / "map.html"
PLACEHOLDER = "__AGENTS_DATA__"


def render(data: dict, template: str) -> str:
    # Escape '<' so no text in the data can close the <script> block.
    payload = json.dumps(data, ensure_ascii=False).replace("<", "\\u003c")
    if PLACEHOLDER not in template:
        raise InstanceError(f"{TEMPLATE} has no {PLACEHOLDER} placeholder")
    return template.replace(PLACEHOLDER, payload)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--instance", help="instance folder (default: $AGENTS_HOME or current folder)")
    parser.add_argument("--out", help="output file (default: <instance>/out/my-agent-map.html)")
    args = parser.parse_args(argv)
    try:
        root = find_instance(args.instance)
        data = load_agents(root)
        errors = validate(root, data)
        if errors:
            print("agents.json has problems; run check_instance.py:", file=sys.stderr)
            for e in errors:
                print(f"  - {e}", file=sys.stderr)
            return 1
        html = render(data, TEMPLATE.read_text(encoding="utf-8"))
    except InstanceError as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    out = Path(args.out) if args.out else root / "out" / "my-agent-map.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html, encoding="utf-8")
    hours = sum(t["hours_est"] for a in data["agents"] for t in a["tasks"])
    tasks = sum(len(a["tasks"]) for a in data["agents"])
    print(f"{out}: {len(data['agents'])} agents, {tasks} tasks, {hours:g} est. h/week")
    return 0


if __name__ == "__main__":
    sys.exit(main())
