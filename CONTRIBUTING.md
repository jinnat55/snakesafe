# Contributing

- Run `snakesafe validate` and `pytest` (in `harness/`) and `npm test` (in `web/`) before opening a PR.
- Never commit API keys; keys are read from environment variables only.
- Never add results you did not run. Sample data must keep the `sample__` prefix and label.
- Medical content: paraphrase WHO guidance, cite the source id, and mark evidence as `checked`, `partial` or `unverified`.
