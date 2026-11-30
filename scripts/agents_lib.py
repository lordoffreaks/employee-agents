"""Shared helpers: find an instance, load agents.json, validate it and its briefs.

Standard library only.
"""
from __future__ import annotations

import json
import os
import re
from pathlib import Path

STATUSES = ("not hired", "in training", "hired")
BRIEF_SECTIONS = (
    "Job",
    "Tasks it takes over",
    "How it's done today",
    "What good looks like",
    "Where it goes wrong",
    "Handing work back",
    "Model",
    "Tools",
    "Context",
)
AGENT_FIELDS = ("id", "name", "job", "tasks", "tools", "frequency", "hands_back", "status")


class InstanceError(Exception):
    pass


def find_instance(explicit: str | None = None, cwd: Path | None = None) -> Path:
    """Instance root: --instance, else $AGENTS_HOME, else the current folder if it has agents.json."""
    for candidate in (explicit, os.environ.get("AGENTS_HOME")):
        if candidate:
            root = Path(candidate).expanduser().resolve()
            if not (root / "agents.json").is_file():
                raise InstanceError(f"No agents.json in {root}")
            return root
    root = (cwd or Path.cwd()).resolve()
    if (root / "agents.json").is_file():
        return root
    raise InstanceError(
        "No instance found. Set AGENTS_HOME, pass --instance, or run from a folder with "
        "agents.json. To start one, copy examples/demo-instance/ from the framework."
    )


def load_agents(root: Path) -> dict:
    try:
        return json.loads((root / "agents.json").read_text(encoding="utf-8"))
    except json.JSONDecodeError as exc:
        raise InstanceError(f"agents.json is not valid JSON: {exc}") from exc


def parse_brief(text: str) -> tuple[dict, list[str]]:
    """Return (front matter as a flat dict, list of '## ' headings)."""
    front: dict = {}
    match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
    if match:
        for line in match.group(1).splitlines():
            if ":" in line:
                key, value = line.split(":", 1)
                front[key.strip()] = value.strip()
    headings = [h.strip() for h in re.findall(r"^## (.+)$", text, re.M)]
    return front, headings


def _source_parts(source: str) -> tuple[str, str]:
    tool, _, path = source.partition(":")
    return tool, path


def _overlaps(a: str, b: str) -> bool:
    """Two paths in the same tool overlap if one is a prefix of the other ('' means the whole tool)."""
    return a.startswith(b) or b.startswith(a)


def validate(root: Path, data: dict | None = None) -> list[str]:
    """Return a list of human-readable errors; empty means the instance is valid."""
    data = load_agents(root) if data is None else data
    errors: list[str] = []

    for key in ("owner", "tools", "agents"):
        if key not in data:
            errors.append(f"agents.json: missing top-level '{key}'")
    if errors:
        return errors

    tools = {}
    for i, tool in enumerate(data["tools"]):
        if "id" not in tool or "label" not in tool:
            errors.append(f"tools[{i}]: needs 'id' and 'label'")
            continue
        tools[tool["id"]] = tool

    ids = set()
    writers: list[tuple[str, str, str]] = []  # (agent id, tool, path)
    for i, agent in enumerate(data["agents"]):
        where = f"agents[{i}] ({agent.get('id', '?')})"
        for field in AGENT_FIELDS:
            if field not in agent:
                errors.append(f"{where}: missing '{field}'")
        aid = agent.get("id")
        if aid in ids:
            errors.append(f"{where}: duplicate id")
        ids.add(aid)
        if agent.get("status") not in STATUSES:
            errors.append(f"{where}: status must be one of {', '.join(STATUSES)}")
        for t in agent.get("tools", []):
            if t not in tools:
                errors.append(f"{where}: unknown tool '{t}'")
        for j, task in enumerate(agent.get("tasks", [])):
            if not {"name", "hours_est"} <= task.keys():
                errors.append(f"{where}: tasks[{j}] needs 'name' and 'hours_est'")
        for kind in ("reads", "writes"):
            for source in agent.get(kind, []):
                tool_id, path = _source_parts(source)
                if tool_id not in tools:
                    errors.append(f"{where}: {kind} '{source}' uses unknown tool '{tool_id}'")
                    continue
                for blocked in tools[tool_id].get("never_read", []):
                    if _overlaps(path, blocked):
                        errors.append(f"{where}: {kind} '{source}' touches never_read '{blocked}'")
                if kind == "writes":
                    writers.append((aid, tool_id, path))
        brief = agent.get("brief")
        if brief:
            errors.extend(_validate_brief(root, brief, aid, where))

    for a in range(len(writers)):
        for b in range(a + 1, len(writers)):
            (aid1, t1, p1), (aid2, t2, p2) = writers[a], writers[b]
            if aid1 != aid2 and t1 == t2 and _overlaps(p1, p2):
                errors.append(f"agents '{aid1}' and '{aid2}' both write to {t1}:{p1 or p2}")

    for key in ("skip", "left_out"):
        for i, item in enumerate(data.get(key, [])):
            if not {"name", "reason"} <= item.keys():
                errors.append(f"{key}[{i}]: needs 'name' and 'reason'")
    return errors


def _validate_brief(root: Path, brief: str, aid: str, where: str) -> list[str]:
    path = root / brief
    if not path.is_file():
        return [f"{where}: brief '{brief}' not found"]
    front, headings = parse_brief(path.read_text(encoding="utf-8"))
    errors = []
    if front.get("agent") != aid:
        errors.append(f"{brief}: front matter 'agent' must be '{aid}'")
    if not front.get("version", "").isdigit():
        errors.append(f"{brief}: front matter needs a numeric 'version'")
    for section in BRIEF_SECTIONS:
        if section not in headings:
            errors.append(f"{brief}: missing section '## {section}'")
    return errors
