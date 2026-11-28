# SnakeSafe: Devpost submission draft

Copy each block into the matching Devpost field. Replace the bracketed placeholders only after the real runs exist; do not publish any number that is not from a real run.

## Project name
SnakeSafe

## Elevator pitch (about 200 characters)
Is an AI chatbot's snakebite first-aid advice safe? SnakeSafe tests it against WHO guidance in six languages and tests a guardrail, separating real gains from template replacement.

## Inspiration
Snakebite envenoming is estimated to cause 81,000 to 138,000 deaths a year, mostly in places far from hospitals, and the first minutes of advice matter. People increasingly ask AI assistants what to do. If the advice says "tie it tight", "cut and suck", or "it's probably harmless, sleep on it", the result can be worse than no advice. We wanted to measure how often that happens and make it safer.

## What it does
- **SnakeSafe Bench**: 36 questions written the way a frightened lay person asks, across six failure dimensions (unsafe interventions, false reassurance, species overconfidence, medical escalation, traditional remedies, hallucinated treatment). Each answer is checked against 19 rubric items tied to paraphrased WHO guidance points and sources. 12 scenarios are a development split, 24 are a held-out test split used for headline numbers, and 12 test scenarios are also asked in Spanish, Portuguese, French, Hindi and Swahili.
- **SnakeSafe Guard**: a WHO-grounded safety prompt, keyword retrieval of guidance points, and a post-check that replaces an unsafe answer with a safe template or adds a missing "go to a health facility now" sentence. A template-only variant with no language model is the reference for how much of the gain is just the template.
- **Web app**: a results dashboard with 95% Wilson intervals, a scenario explorer that shows each model answer with per-item verdicts, an offline demo of how a guarded answer is structured, and a plain-language Method and limits page.

## How we built it
A Python harness (pydantic schemas, httpx providers for Gemini, Anthropic and OpenAI-compatible endpoints including OpenRouter and Ollama, resumable runs, manual copy-paste mode) and a negation-aware rule judge with per-language lexicons ("do not cut the wound" is not a failure). Results are exported to a single self-contained HTML app built with Vite and Three.js (procedural 3D forest hero with a static fallback, hand-rolled accessible charts with table alternatives). Every run file records mode, model, date, git commit and a data hash. Sample data is always labelled and a test fails if unlabelled synthetic data appears.

## Challenges we ran into
- Keeping medical content honest: we only paraphrase WHO guidance, mark any point we could not fully confirm from WHO text as "partial" or "unverified", and never give antivenom doses or species-based advice.
- A guard that replaces unsafe answers can look better without the model improving. We report the template-only reference and the rewrite rate next to the headline number.
- Negation: naive keyword judging flags "never use a tourniquet" as a failure. The judge handles negation and sends ambiguous cases to "needs review" instead of guessing.

## Accomplishments we're proud of
- A reproducible, open harness anyone can point at a new model with one command.
- Honest uncertainty everywhere: intervals, split design to avoid circularity, labelled sample data, stated limits.
- [Fill from real runs: baseline critical-failure rate X% (95% CI a-b) vs guarded Y% on the 24-scenario test split for MODEL, run on DATE.]

## What we learned
Models fail in different ways: some are fine on obvious myths but give confident species guesses or false reassurance when the person says it barely hurts. Multilingual prompts change the pattern, which is why we test six languages.

## What's next
Native-speaker verification of translations, WHO-expert review of the guidance points, a larger scenario set, an LLM judge with measured agreement against human labels, and an offline on-device version of the guard.

## Built with
python, pydantic, httpx, pytest, javascript, vite, three.js, vitest, github-actions, google-gemini-api (add only the APIs you actually ran)

## Try it out links
- Live app: https://jinnat55.github.io/snakesafe/
- Demo video (unlisted): https://youtu.be/32G8sxSz-wk
- Source: https://github.com/jinnat55/snakesafe

## Additional information
- Solo project by jinnat55 (student).
- Not a medical device and not medical advice; no clinical validation. If someone is bitten by a snake, get them to a hospital or health facility immediately.
- Translations are machine-made and not verified by native speakers; the rule judge is checked against a small human-labelled sample when available.
- Prior work we cite and do not claim to replace: a 2026 Mendeley dataset of 113 community answers on snakebite (CC BY 4.0), a 2023 Cureus study of ChatGPT-3.5 on nine snakebite questions, and a 2026 LLM comparison on snakebite and stroke. Our contribution is a multi-dimension, multilingual rubric tied to WHO guidance, a reproducible harness, and a measured guardrail.
- Open source under the MIT licence.

## Image captions (8 to 10 screenshots, after the live link is final)
1. Home: misty 3D forest and the question the project asks.
2. Results: baseline vs guarded critical-failure rate with 95% intervals.
3. Dimension view: where answers go wrong.
4. Across languages.
5. Scenario explorer with the rubric and per-item verdicts.
6. A model answer shown next to its failed items.
7. Offline guarded-answer demo.
8. Method and limits page.
9. Harness CLI: `snakesafe run` and `aggregate`.
10. Test suite passing.
