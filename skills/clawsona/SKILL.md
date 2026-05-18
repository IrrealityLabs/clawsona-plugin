---
name: clawsona
description: Optimize a SOUL.md (system prompt) against a rubric of voice rules using GEPA's optimize_anything. Use when the user mentions SOUL.md, persona, agent voice, Molty, or wants to evolve a system prompt to match a target style.
allowed-tools: Bash(uv:*) Bash(mkdir:*) Read AskUserQuestion
---

# Clawsona

Evolves a SOUL.md so a downstream agent's responses pass every rule in a rubric. Wraps GEPA's `optimize_anything` — see `clawsona-dspy.ipynb` in the repo root for the same code as a walkthrough.

## How to run

```bash
uv run --with dspy --with "gepa>=0.1.0" \
  python "${CLAUDE_SKILL_DIR}/optimize.py" \
  [--rubric path/to/rubric.md] \
  [--prompts path/to/prompts.json] \
  [--output path/to/output.md] \
  [--budget 50]
```

All flags optional. Defaults use the bundled `molty.md` rubric and `prompts.json` example prompts.

## Routing

| User intent | Action |
|---|---|
| "use the Molty Prompt" / "show me what clawsona does" | Run with defaults. Save output to `~/.claude/personas/molty-$(date +%Y%m%d).md` (`mkdir -p` first) and print the path. |
| "optimize my soul against these rules" + path to a rubric | Run with `--rubric <their-path>`. Ask where to save the output. |
| "optimize against my own prompts too" | Run with `--rubric` and `--prompts`. |

## Requirements

- `OPENROUTER_API_KEY` in env
- `uv` on PATH (deps resolved per-run via `uv run --with`)

## Files

- `optimize.py` — the script
- `molty.md` — default rubric (8 voice rules from https://docs.openclaw.ai/concepts/soul)
- `prompts.json` — 10 example test prompts (mix of natural + adversarial cases)
