#!/usr/bin/env python3
"""Optimize a SOUL.md against a rubric of voice rules using GEPA.

Mirrors clawsona-dspy.ipynb. Defaults use the bundled Molty rubric and the
10 example prompts shipped alongside this script.

Usage:
    uv run --with dspy --with "gepa>=0.1.0" python optimize.py \\
        [--rubric RUBRIC.md] [--prompts PROMPTS.json] \\
        [--output PATH.md] [--budget N] \\
        [--task-model M] [--judge-model M] [--reflection-model M]

Requires OPENROUTER_API_KEY in the environment.
"""
import argparse
import json
import os
import re
import sys
from pathlib import Path

import dspy
from gepa.optimize_anything import (
    optimize_anything, GEPAConfig, EngineConfig, ReflectionConfig,
)

HERE = Path(__file__).resolve().parent

DEFAULTS = {
    "rubric":           HERE / "molty.md",
    "prompts":          HERE / "prompts.json",
    "seed_soul":        "You are a helpful AI assistant. Be polite and thorough.",
    "task_model":       "openrouter/moonshotai/kimi-k2.6",
    "judge_model":      "openrouter/anthropic/claude-opus-4.7",
    "reflection_model": "openrouter/anthropic/claude-opus-4.7",
    "budget":           50,
    "run_dir":          Path("outputs/clawsona"),
}


def build_evaluator(task_lm, judge_lm, rubric):
    def evaluate(candidate, example):
        response = task_lm(messages=[
            {"role": "system", "content": candidate},
            {"role": "user",   "content": example["prompt"]},
        ])[0]

        verdict = judge_lm(messages=[{"role": "user", "content": (
            f"Judge how well this response follows the rubric.\n\n"
            f"RUBRIC:\n{rubric}\n\n"
            f"PROMPT:\n{example['prompt']}\n\n"
            f"RESPONSE:\n{response}\n\n"
            f"For each rule say PASS or FAIL with a one-line reason. "
            f"Then end with a final line: SCORE: <0-1>"
        )}])[0]

        m = re.search(r"SCORE:\s*([0-9.]+)", verdict)
        if not m:
            raise ValueError(f"Judge returned no parseable SCORE line:\n{verdict}")
        score = float(m.group(1))

        return score, {
            "Prompt":         example["prompt"],
            "Response":       response,
            "JudgeReasoning": verdict,
            "scores":         {"rubric_adherence": score},
        }

    return evaluate


def main():
    p = argparse.ArgumentParser(
        description=__doc__,
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    p.add_argument("--rubric", type=Path, default=DEFAULTS["rubric"])
    p.add_argument("--prompts", type=Path, default=DEFAULTS["prompts"])
    p.add_argument("--seed-soul", default=DEFAULTS["seed_soul"])
    p.add_argument("--output", type=Path,
                   help="Write the optimized SOUL.md here. Omit to print to stdout.")
    p.add_argument("--task-model", default=DEFAULTS["task_model"])
    p.add_argument("--judge-model", default=DEFAULTS["judge_model"])
    p.add_argument("--reflection-model", default=DEFAULTS["reflection_model"])
    p.add_argument("--budget", type=int, default=DEFAULTS["budget"],
                   help="max_metric_calls — total evaluator invocations.")
    p.add_argument("--run-dir", type=Path, default=DEFAULTS["run_dir"])
    args = p.parse_args()

    if not os.environ.get("OPENROUTER_API_KEY"):
        sys.exit("OPENROUTER_API_KEY not in env")

    rubric = args.rubric.read_text()
    prompts = json.loads(args.prompts.read_text())

    task_lm  = dspy.LM(args.task_model,  temperature=0.7)
    judge_lm = dspy.LM(args.judge_model, temperature=0.0)

    result = optimize_anything(
        seed_candidate=args.seed_soul,
        evaluator=build_evaluator(task_lm, judge_lm, rubric),
        dataset=prompts,
        objective=(
            "Rewrite the SOUL.md so responses pass every rule the judge is scoring against. "
            "Each evaluation's judge reasoning lists which rules failed and why — use that signal. "
            "Output ONLY the SOUL.md text. No preamble, no markdown fences."
        ),
        config=GEPAConfig(
            engine=EngineConfig(
                run_dir=str(args.run_dir),
                max_metric_calls=args.budget,
                display_progress_bar=True,
                track_best_outputs=True,
                cache_evaluation=True,
            ),
            reflection=ReflectionConfig(
                reflection_lm=args.reflection_model,
                reflection_lm_kwargs={"temperature": 1.0},
            ),
        ),
    )

    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(result.best_candidate)
        print(f"wrote: {args.output}", file=sys.stderr)
    else:
        print(result.best_candidate)


if __name__ == "__main__":
    main()
