#!/usr/bin/env python3
"""Fail if the framework contains any term from a private list (one term per line, # for comments).

The term list belongs to the instance, never to the framework, or the list itself is the leak.
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

FRAMEWORK = Path(__file__).resolve().parent.parent
SKIP_DIRS = {".git", "__pycache__", ".venv", "node_modules"}


def load_terms(path: Path) -> list[str]:
    terms = []
    for line in path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line and not line.startswith("#"):
            terms.append(line)
    return terms


def scan(root: Path, terms: list[str], exclude: Path | None = None) -> list[str]:
    """exclude: the terms file itself, when it sits inside root."""
    if not terms:
        return []
    pattern = re.compile(r"\b(" + "|".join(re.escape(t) for t in terms) + r")\b", re.I)
    skip_file = exclude.resolve() if exclude else None
    hits = []
    for path in sorted(root.rglob("*")):
        if not path.is_file() or SKIP_DIRS & set(path.relative_to(root).parts):
            continue
        if skip_file and path.resolve() == skip_file:
            continue
        rel = path.relative_to(root)
        match = pattern.search(str(rel))
        if match:
            hits.append(f"{rel}: file name contains '{match.group(0)}'")
        try:
            text = path.read_text(encoding="utf-8")
        except (UnicodeDecodeError, OSError):
            continue
        for n, line in enumerate(text.splitlines(), 1):
            match = pattern.search(line)
            if match:
                hits.append(f"{rel}:{n}: '{match.group(0)}'")
    return hits


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--terms", required=True, help="file with the private terms, e.g. <instance>/leak-terms.txt")
    parser.add_argument("--root", default=str(FRAMEWORK), help="folder to scan (default: the framework)")
    args = parser.parse_args(argv)
    terms_file = Path(args.terms).expanduser()
    hits = scan(Path(args.root), load_terms(terms_file), exclude=terms_file)
    if hits:
        print(f"{len(hits)} private term(s) found:", file=sys.stderr)
        for h in hits:
            print(f"  {h}", file=sys.stderr)
        return 1
    print("no private terms found")
    return 0


if __name__ == "__main__":
    sys.exit(main())
