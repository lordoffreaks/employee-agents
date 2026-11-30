# Employee agents

A small framework for designing and hiring AI "employees" with Claude Code, one focused agent at a time. It follows a four-step method: map your work into agents, interview yourself to write each agent's brief, give it a model, tools and context, then watch it do the job once.

The framework holds the method and no personal data. Your agents, briefs and tool locations live in a separate **instance** folder that you keep private.

## How it fits together

```
employee-agents/              this repo: the method, publishable
  skills/                     the four steps as Claude Code skills
  templates/                  brief.md and map.html (no data)
  scripts/                    check_instance, build_map, check_leaks
  rules.md                    rules every agent follows
  models.md                   the model guide /agent-build uses
  examples/demo-instance/     a fictional instance to try it on

my-instance/                  your private folder or repo
  agents.json                 your agents, tasks, tools, statuses
  owner.md                    what every agent must know about you
  brain-dump.md               your task list from /agent-map phase 1
  briefs/<agent>.md           one brief per agent; git keeps its versions
  leak-terms.txt              terms that must never reach this repo
  out/my-agent-map.html       generated map page
```

The skills find the instance through `$AGENTS_HOME`, or use the current folder when it contains `agents.json`.

## Setup

```bash
git clone <this repo> ~/employee-agents
~/employee-agents/install.sh                  # links the skills into ~/.claude/skills
cp -r ~/employee-agents/examples/demo-instance ~/my-instance
cd ~/my-instance && claude                    # or set AGENTS_HOME=~/my-instance
```

Python 3.10+, standard library only.

## The four steps

| Step | Skill | What you get |
| --- | --- | --- |
| 1. Design your team | `/agent-map` | First a four-round brain dump interview (calendar, to-do, recurring, wish list) saved as `brain-dump.md`, with no agents suggested. Then `agents.json` and the map page: one focus per agent; low-value tasks go to "skip for now"; what AI can't do goes to "left out". |
| 2. Hire one | `/agent-hire <agent>` | A five-question interview, one question at a time, saved as it goes so you can resume. Ends with `briefs/<agent>.md` at version 1. |
| 3. Build it | `/agent-build <agent>` | Model, Tools and Context filled in the brief, one part at a time. |
| 4. Watch it work | `/agent-first-run <agent>` | One supervised run that sends nothing, three gaps in the brief, and a proposed v2. Status moves to "in training". |

## agents.json

Each agent has `id`, `name`, `job`, `tasks` (with `hours_est`), `tools`, `frequency`, `hands_back`, `others`, `reads`, `writes`, `model`, `status` and, once hired, `brief`. Status is `not hired`, `in training` or `hired`.

`reads` and `writes` are sources such as `notes:Meetings/` (tool id, colon, path). They form the contract between agents: one agent can write meeting notes that another reads. A tool can list `never_read` paths that no agent may touch. See `examples/demo-instance/agents.json`.

## Scripts

```bash
python3 scripts/check_instance.py --instance ~/my-instance   # validate agents.json and briefs
python3 scripts/build_map.py --instance ~/my-instance        # write out/my-agent-map.html
python3 scripts/check_leaks.py --terms ~/my-instance/leak-terms.txt   # run before every commit here
python3 -m unittest discover tests
```

`check_instance` fails on unknown tools, bad statuses, a source that touches a `never_read` path, two agents writing to the same place, and briefs missing a section.

## Keeping your data out of this repo

Never put instance files here. Before committing to the framework, run `check_leaks.py` with your instance's `leak-terms.txt` (company, project and people names). To run it automatically, add it as a pre-commit hook:

```bash
printf '#!/bin/sh\npython3 scripts/check_leaks.py --terms "$AGENTS_HOME/leak-terms.txt"\n' > .git/hooks/pre-commit
chmod +x .git/hooks/pre-commit
```

## Not built yet

Agents that run on a schedule, agent-to-agent hand-offs and team maps. The brief and the `reads`/`writes` contract are designed so these can come later without changing the instance format.
