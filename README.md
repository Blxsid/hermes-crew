# hermes-crew
A small team of [Hermes Agent](https://hermes-agent.nousresearch.com/docs) profiles that produce one daily briefing.

These are condensed, anonymized templates of a setup in daily use. They contain no memories, credentials or personal data. See [HOW_IT_WORKS.md](HOW_IT_WORKS.md) for the full description and `scripts/collect_packs.py` for the pack collector.

| Profile | Job |
|---|---|
| `chief` | Oversees delivery, profile upkeep and operations |
| `composer` | Collects packs, writes and sends the briefing |
| `planner` | Calendar, tasks and bills |
| `analyst` | Markets and watchlist |

## Flow
`planner` and `analyst` file private packs as kanban tasks -> `composer` waits for them, edits and sends -> `chief` checks it arrived.

## Use
Create a profile with `hermes profile create <name>`, then copy the matching `SOUL.md` into it. Add your own schedule, sources and delivery settings.
