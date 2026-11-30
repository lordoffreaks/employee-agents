---
name: agent-first-run
description: Run a built agent's job once, supervised, following its brief, then propose the next brief version. Use when the owner wants to watch an agent work for the first time or test a new brief version.
---

# First run

Step 4 of the employee-agents method. Argument: the agent `id` or name.

## Setup

1. Framework root: `FW="$(cd "$(dirname "$(realpath "<this skill's base directory>/SKILL.md")")/../.." && pwd)"`.
2. Instance: `$AGENTS_HOME`, else the current folder if it has `agents.json`.
3. Read `$FW/rules.md`, `<instance>/owner.md`, `<instance>/agents.json` and the agent's latest brief.
4. If `## Model`, `## Tools` or `## Context` is empty, stop and suggest `/agent-build <id>` first.
5. Tell the owner which model the brief recommends, so they can set it in the model picker.

## The run

1. Ask: do you have specific steps for this run, or should I decide from the brief?
2. Do the job once, now, following the brief.
3. Before each step, say in one line what you are doing.
4. **Send nothing.** Save drafts where the brief says; if it says nothing, in `<instance>/drafts/<id>/<YYYY-MM-DD>/`.
5. Follow `## Handing work back` and `$FW/rules.md` strictly. When in doubt, stop and ask.

## After the run

1. Name the three things missing from the brief that would have made this run better.
2. Propose the next version of the brief with those changes: same file, `version` in the front matter and the `: v<n>` in the title both go up by one. Show the diff.
3. If the owner approves: write it, set `status` to `in training` in `agents.json`, run `check_instance.py` and `build_map.py`, then offer to commit in the instance repo with a message like `<id> brief v<n>: <what changed>`. Git keeps the earlier versions; never create `-v2` copies.
