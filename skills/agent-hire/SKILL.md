---
name: agent-hire
description: Interview the owner about one agent's job, one question at a time, and write its "<agent>: v1" brief. Use when the owner picks an agent from the Agent Map to hire, or wants to resume an unfinished interview.
---

# Hire an agent

Step 2 of the employee-agents method. Argument: the agent `id` or name.

## Setup

1. Framework root: `FW="$(cd "$(dirname "$(realpath "<this skill's base directory>/SKILL.md")")/../.." && pwd)"`.
2. Instance: `$AGENTS_HOME`, else the current folder if it has `agents.json`.
3. Read `$FW/rules.md`, `<instance>/owner.md`, `<instance>/agents.json` and the agent's entry.
4. Run `python3 "$FW/scripts/check_instance.py" --instance <instance>`.

## Choosing the first hire

If the owner hasn't hired anyone yet, check the agent they picked against three tests and say which it passes:

1. **They do the job often:** weekly or more, so they'll use it straight away.
2. **One job with few tools:** meeting prep or a weekly summary of something they already track are good picks.
3. **Nothing breaks if it gets it wrong:** leave anything that talks to clients or touches financials for later.

If it fails one, suggest an agent from the map that passes all three, but let the owner decide.

## Start or resume

- If the agent has no `brief`, create `<instance>/briefs/<id>.md` from `$FW/templates/brief.md` with `interview: q1`, set `brief` in `agents.json`, and show both changes before writing.
- If the brief exists and `interview` is not `done`, resume at that question. Say briefly what is already answered.

## The interview

Ask **one question at a time** and wait for the answer:

1. What triggers this job, and how often?
2. How do you do it now, step by step?
3. What does a good result look like? Ask for a real example.
4. Where does it usually go wrong or take longest?
5. What must it never do without checking with you first?

Before each question, look in the agent's sources (its `tools` with a `location`, files the owner mentioned) for what you can learn. Never open `never_read` paths. If you think you already know the answer, say what you think and let the owner correct it. Don't fill gaps with guesses.

When a source contradicts an earlier answer, show the difference and ask which is right.

After each answer, write it into the brief section it belongs to and advance `interview` (`q2`, `q3`, …). This is what lets a later session resume.

## Writing the brief

- `## Job`: one sentence at the top.
- `## Tasks it takes over`, `## How it's done today`, `## What good looks like`, `## Where it goes wrong`: from answers 1 to 4.
- `## Handing work back`: answer 5, as a numbered "never without asking" list.
- `## Model`, `## Tools`, `## Context`: leave empty; `/agent-build` fills them.

Set `interview: done`, run `check_instance.py`, show the whole brief and ask what is wrong.
