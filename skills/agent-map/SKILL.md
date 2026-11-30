---
name: agent-map
description: Design or update the owner's team of AI agents (the Agent Map). Use when the owner wants to turn a brain dump of tasks into agents, or add, merge, split or retire an agent on an existing map.
---

# Agent Map

Step 1 of the employee-agents method: turn the owner's tasks into a team of focused agents, stored in the instance's `agents.json`, and render the map page.

## Setup

1. Framework root: resolve the real path of this file and go two folders up: `FW="$(cd "$(dirname "$(realpath "<this skill's base directory>/SKILL.md")")/../.." && pwd)"`.
2. Instance: `$AGENTS_HOME`, else the current folder if it has `agents.json`. If neither, offer to copy `$FW/examples/demo-instance/` to a new folder and stop.
3. Read `$FW/rules.md`, `<instance>/owner.md` and `<instance>/agents.json`.
4. Run `python3 "$FW/scripts/check_instance.py" --instance <instance>`. If it fails, show the problems and fix them with the owner before anything else.

## Phase 1: brain dump

The goal is to get the owner's tasks out of their head. **Don't suggest any agents in this phase.**

Interview the owner in four rounds, one at a time, and wait for the answer before starting the next round:

1. **Calendar:** what the last two weeks contained, and what they had to prepare before or follow up after each thing.
2. **To-do list:** what's on it now, and what has been sitting there the longest.
3. **Recurring tasks:** what they do every day, every week and every month.
4. **Wish list:** where they want to be in twelve months, and what they'd be doing if they had more time or help.

If you can see their calendar, email, notes or task list (the instance's tools with a `location`, or connected tools), look there first and show what you found before you ask. Never open `never_read` paths.

In each round, push for specifics. If they say "admin", ask what the admin actually is.

When all four rounds are done, give one plain list of tasks under those four headings, in the owner's own words. No agents, no grouping and no advice. Ask what is missing or wrong, then save it to `<instance>/brain-dump.md` (show it first, rule 6). Move on to phase 2 only when the owner says so.

## Phase 2: new map

1. Work from `<instance>/brain-dump.md`.
2. If a task is too vague to group, ask for a real example first.
3. Then, without building anything:
   - Move tasks AI can't realistically help with to `left_out`, each with a one-line reason.
   - Group the rest into agents with **one focus each**.
   - Move tasks worth under `skip_under_hours` a week to `skip`, with a reason.
   - Don't rank agents and don't invent new ones.
4. For each agent fill: `id`, `name`, one-sentence `job`, `tasks` (name, detail, `hours_est`), `tools`, `frequency`, `hands_back` (what comes back for approval), `others` (does anyone else do this; `to_confirm` when unsure), `reads`, `writes`, `model: null`, `status: "not hired"`.
5. Hours are your estimates unless the owner gives real numbers. Say so.

## Changing an existing map

- Before adding an agent, check for overlap with existing ones (same trigger, same sources). Prefer extending an agent over creating a second one with the same focus, and say why.
- When an agent starts writing somewhere, add it to `writes` and check no other agent writes there.

## Finish

1. Show the change to `agents.json` and wait for the owner's OK (rule 6).
2. Write it, run `check_instance.py`, then `python3 "$FW/scripts/build_map.py" --instance <instance>`.
3. Tell the owner where the page is (`<instance>/out/my-agent-map.html`) and offer to publish it.
4. Ask the owner to read every card and rename, merge or delete anything that isn't what they need. The map isn't ranked on purpose: choosing what to build comes later.
5. Don't build any agent yet. The next step is `/agent-hire` for one first hire.
