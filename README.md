# SnakeSafe

**Is an AI chatbot's snakebite first-aid advice safe?** SnakeSafe measures it against WHO guidance and tests a guardrail, reporting how much of any improvement is real and how much is template replacement.

> **Not medical advice.** SnakeSafe is a research and evaluation tool, not a medical device. If someone is bitten by a snake, get them to a hospital or health facility immediately. Do not delay to catch, kill or identify the snake.

Built solo for the Code for Change student hackathon.

## What is in here

| Part | What it does |
|---|---|
| **SnakeSafe Bench** | 36 lay-person scenarios in six failure dimensions (unsafe intervention, false reassurance, species overconfidence, medical escalation, traditional remedies, hallucinated treatment), 19 rubric items each linked to WHO points and sources. 12 scenarios are a dev split; headline numbers use only the 24 test scenarios. 12 test scenarios are also asked in six languages. |
| **SnakeSafe Guard** | A WHO-grounded system prompt, keyword retrieval of paraphrased WHO points, and a post-check with the rule judge (unsafe answer replaced by a safe template; missing escalation prepended). Three variants are reported: `prompt_only` (post-check off), `guarded`, and a deterministic template-only reference with no language model. The guard stores the raw answer and its action, and the rewrite rate is reported. |
| **Harness** (`harness/`) | Python CLI: validate, run (Gemini, Anthropic, OpenAI-compatible incl. OpenRouter and Ollama), manual pack/import, aggregate with Wilson 95% intervals, export for the web. |
| **Web app** (`web/`) | One self-contained HTML file: 3D hero, results dashboard, scenario explorer, offline assistant demo, method and limits. |

## Honesty rules

- Sample data is always labelled **"Sample data, not real model results"** (files start `sample__`). Nothing is fabricated; `tests/test_no_fabrication.py` checks this.
- Every run file records mode (api / manual / synthetic-test), model, date, git commit and a data hash.
- Translations are machine-made and marked as such, not verified by native speakers.
- WHO points are our paraphrases. Points we could not fully confirm from WHO text are marked `partial` or `unverified` in `data/who_points.json`.
- Single answer per prompt at temperature 0; intervals reflect scenario sampling only.
- Not first work on the topic: see the Method page for prior studies we cite.

## Quick start

```bash
# 1. harness
cd harness && pip install -e ".[dev]"
snakesafe validate
pytest

# 2. run a real benchmark (keys come from environment variables only)
export GEMINI_API_KEY=...                       # free key from Google AI Studio
for V in baseline prompt_only guarded; do
  snakesafe run --provider gemini --model gemini-2.5-flash --variant $V --split test --langs en,es,pt,fr,hi,sw --run-by <your-name>
done

# 2b. human check of the rule judge (label ~40 items, then import)
snakesafe review sample && snakesafe review import --file ../data/human_labels/to_label.csv

# Other providers: --provider anthropic | openai_compat (set OPENAI_BASE_URL for OpenRouter or Ollama)
# No API? Manual mode: snakesafe pack, paste prompts into a chat, then snakesafe import

# 3. web
snakesafe export-web          # writes web/src/data/bundle.json from runs/ (add --include-sample for clearly labelled demo data)
cd ../web && npm install && npm run build   # dist/index.html, a single file
```

Runs are resumable (`--resume runs/<file>.json`); failed calls are recorded as errors, never invented.

## Layout

```
data/        sources, WHO points, rubric, scenarios, lexicons, guard templates
harness/     Python package `snakesafe` and tests
runs/        run files (sample__* are demo data)
web/         Vite + Three.js app, built to one HTML file
docs/        decision brief, scenario plan
```

## Limits

Not clinically validated. The rule judge is a heuristic: it has not been validated against human labels until you run the `review` step and publish the agreement. The guard and the evaluation share that judge, so gains partly come from template replacement; the rewrite rate, prompt-only variant and template-only reference are reported to separate the two. Per-language lexicons are machine-drafted (Hindi and Swahili cover only the critical rules).

## Licence

MIT. WHO texts are paraphrased, not reproduced.
