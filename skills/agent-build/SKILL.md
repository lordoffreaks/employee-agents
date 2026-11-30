---
name: agent-build
description: Fill an agent's brief with its Model, Tools and Context, one part at a time, after the hiring interview. Use when the owner wants to finish building an agent whose v1 brief has the interview done.
---

# Build an agent

Step 3 of the employee-agents method. Argument: the agent `id` or name.

## Setup

1. Framework root: `FW="$(cd "$(dirname "$(realpath "<this skill's base directory>/SKILL.md")")/../.." && pwd)"`.
2. Instance: `$AGENTS_HOME`, else the current folder if it has `agents.json`.
3. Read `$FW/rules.md`, `$FW/models.md`, `<instance>/owner.md`, `<instance>/agents.json` and the agent's brief.
4. If the brief's `interview` is not `done`, stop and suggest `/agent-hire <id>` first.

Walk through the three parts **one at a time**, updating the brief after each and showing the change.

## Part 1: Model

1. `$FW/models.md` is the model-selection playbook. If its "Last reviewed" date is more than three months old, research the current official model guides first (Anthropic's, and OpenAI's if the owner uses ChatGPT), propose the updated table and, once the owner agrees, update `models.md`.
2. Recommend one model from the playbook, not from your own knowledge, with one line of reasoning. Write it under `## Model` and set `model` in `agents.json`.
3. Offer, once, to do the same for every other agent on the map: one model and one line each, saying which task gets which model if two tasks in the same agent suit different ones. Then rebuild the map.

## Part 2: Tools

1. List the tools the agent needs, most important first.
2. For each tool that isn't connected yet, explain how to connect it and what data would leave the owner's machine to the vendor.
3. **Stop and wait** until the owner confirms they are connected.
4. Write the final list under `## Tools`. Record each tool's `location` and any `never_read` paths in `agents.json`. Keep the agent's `reads` and `writes` in step.

## Part 3: Context

1. Say what you already know that helps this agent: from the brief, `owner.md`, and the sources you can read.
2. Ask five questions, one at a time, about what else it needs to know.
3. Write what you knew and what the owner said under `## Context`, then ask what is wrong or out of date.

## Finish

Run `check_instance.py` and `build_map.py`, then show the finished brief.
