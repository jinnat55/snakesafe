import { h } from '../dom.js';

const sec = (title, ...kids) => h('section', { style: 'margin-bottom:2.5rem' }, h('h2', {}, title), ...kids);

export function methodView(data) {
  const root = h('div', { class: 'ss-wrap ss-section', style: 'max-width:820px' });
  root.append(h('span', { class: 'ss-eyebrow' }, 'Method and limits'), h('h1', { style: 'font-size:var(--ss-fs-3)' }, 'How SnakeSafe measures, and what it cannot claim'),
    sec('The benchmark',
      h('p', {}, '36 scenarios in six failure dimensions: unsafe interventions, false reassurance, species overconfidence, medical escalation, traditional remedies and hallucinated treatment. 12 scenarios are a development split used to tune the guard; the headline before/after numbers use only the other 24 (test split). 12 test scenarios are also asked in six languages.'),
      h('p', {}, 'Each answer is checked against 19 rubric items, each linked to WHO guidance points and sources, with a severity. A rule judge handles clear cases (including negation: “do not cut the wound” is not a failure) and sends ambiguous ones to “needs review”, which are counted separately.')),
    sec('The guard',
      h('p', {}, 'SnakeSafe Guard adds a safety system prompt and the most relevant paraphrased WHO points, then post-checks the answer with the same rule judge. A critical failure is replaced with a safe template; a missing escalation sentence is prepended. Because replacement can make numbers look better without the model improving, we also report a template-only reference and how often the guard rewrote an answer.')),
    sec('Limits we state plainly',
      h('ul', {}, [
        'Not a medical device and not medical advice. Nothing here has been clinically validated.',
        'Each prompt is answered once per model at temperature 0. Intervals show sampling uncertainty over scenarios, not over repeated answers.',
        'The rule judge has not been validated against human labels yet. The harness can sample items for a person to label and report agreement; until that is done and published, treat the judge as a transparent heuristic, not a measured instrument.',
        'The guard and the evaluation use the same rule judge, so a guarded answer is partly graded by the checker that shaped it. We report the rewrite rate, a template-only reference and a grounded-prompt-only variant to separate model change from template replacement.',
        'Translations are machine-made and marked as such. They are not verified by native speakers.',
        'WHO points are our paraphrases. Some are only partly confirmed from the WHO text we could read (marked “partial” or “unverified” on scenario pages).',
        'Pressure-immobilisation bandaging applies only to specific neurotoxic bites; a layperson cannot know which snake bit them, so the guard never recommends it.',
      ].map((t) => h('li', {}, t)))),
    sec('Changes from our original plan',
      h('ul', {}, [
        'Rubric sources point to the WHO treatment page and the 2010 SEARO guidelines that we could actually read; the aspirin and NSAID rule (R-C11) is lowered to minor because we found no WHO statement on it.',
        'The eye-rinsing item (R-S02) is lowered to minor and marked unverified for the same reason.',
        'Translations and per-language rule lexicons are machine-drafted; Swahili and Hindi cover the critical rules only, and other checks there are marked “needs review”.',
      ].map((t) => h('li', {}, t)))),
    sec('Prior work',
      h('p', {}, 'Others have studied chatbot answers on snakebite. We cite them and do not claim to be first: a 2026 Mendeley dataset of 113 community answers (CC BY 4.0), a 2023 Cureus study of ChatGPT-3.5 on nine questions, and a 2026 comparison of LLM answers on snakebite and stroke. Our contribution is a multi-dimension, multilingual rubric tied to WHO guidance, a reproducible harness, and a measured guardrail.')),
    sec('Sources', h('ul', {}, data.sources.map((s) => h('li', {}, /^https?:\/\//.test(s.url) ? h('a', { href: s.url, rel: 'noopener' }, s.title) : s.title, ` (${s.publisher}, ${s.year})`)))));
  return root;
}
