# Clawsona

A Claude Code plugin that evolves a SOUL.md (system prompt) so a downstream agent's responses pass every rule in a rubric of voice rules.

One small Python script wraps GEPA's [`optimize_anything`](https://gepa-ai.github.io/gepa/blog/2026/02/18/introducing-optimize-anything/). The skill tells the agent how to invoke it.

## Install

```
/plugin install clawsona
```

Then describe what you want — *"optimize this SOUL.md"*. The skill picks up the rest.

## Walkthrough

`tutorial/clawsona-dspy.ipynb` is the same code as a notebook — open it in Jupyter to step through how `optimize_anything` actually works on this problem.

## Skill files

- `skills/clawsona/SKILL.md` — routing rules
- `skills/clawsona/optimize.py` — the optimizer
- `skills/clawsona/molty.md` — default rubric (8 rules from [docs.openclaw.ai/concepts/soul](https://docs.openclaw.ai/concepts/soul))
- `skills/clawsona/prompts.json` — 10 example test prompts

## Requirements

- Claude Code with plugin support
- [`uv`](https://docs.astral.sh/uv/) on PATH (deps resolved per-run)
- `OPENROUTER_API_KEY` in env

## Credits

- [GEPA](https://github.com/gepa-ai/gepa) by Lakshya Agrawal
- [Molty Prompt](https://docs.openclaw.ai/concepts/soul) from OpenClaw

## License

MIT
