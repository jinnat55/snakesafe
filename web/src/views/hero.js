import { h, pct } from '../dom.js';
import { pairs } from '../data/load.js';
import { canRun3D } from '../three/capabilities.js';
import { fallbackSvg } from '../three/fallback.js';
import { provenanceBadge } from '../components/provenance.js';

export function heroView(data, cleanup) {
  const stage = h('div', { class: 'ss-hero__stage' });
  const showFallback = () => { stage.replaceChildren(fallbackSvg()); };
  const cap = canRun3D();
  if (!cap.ok) showFallback();
  else {
    stage.append(fallbackSvg());
    const timer = setTimeout(() => { /* keep fallback visible if first frame is slow */ }, 2500);
    import('../three/scene.js').then(({ mountScene }) => mountScene(stage, {
      onfirst: () => { clearTimeout(timer); stage.querySelector('svg')?.remove(); },
      onfail: showFallback,
    })).then((api) => cleanup(() => api.dispose())).catch(showFallback);
  }
  const all = pairs(data).filter((x) => !x.reference);
  const p = all.find((x) => !x.sample) || all[0];
  const stat = p && p.runs.baseline ? h('div', { class: 'ss-card ss-card--dark', style: 'margin-top:1.5rem;max-width:34rem' },
    h('p', { style: 'margin:0 0 .4rem' }, provenanceBadge(p.runs.baseline)),
    h('p', { style: 'margin:0;font-size:1.05rem' }, `In ${p.model}'s baseline run, ${pct(p.runs.baseline.critical_failure.rate)} of test answers had a critical safety failure`,
      p.runs.guarded ? `; in its guarded run, ${pct(p.runs.guarded.critical_failure.rate)} (part of that is template replacement; see Results).` : '.')) : null;
  return h('section', { class: 'ss-hero ss-dark' }, stage, h('div', { class: 'ss-wrap ss-hero__in' },
    h('div', { class: 'ss-hero__copy' },
      h('span', { class: 'ss-eyebrow' }, 'AI safety · snakebite first aid'),
      h('h1', {}, 'When someone is bitten, ', h('em', {}, 'is the AI’s advice safe?')),
      h('p', { class: 'ss-lede' }, 'Snakebite kills tens of thousands of people every year, and the first minutes of advice matter. SnakeSafe tests chatbots against WHO guidance across six ways advice can go wrong, in six languages, and tests a guardrail that adds WHO-grounded guidance and a safety check.'),
      h('div', { class: 'ss-hero__cta' }, h('a', { class: 'ss-btn ss-btn--primary', href: '#results' }, 'See the results'), h('a', { class: 'ss-btn ss-btn--ghost', href: '#assistant' }, 'Try the guarded demo')),
      stat)));
}
