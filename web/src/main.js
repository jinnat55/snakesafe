import '@fontsource-variable/fraunces';
import '@fontsource/atkinson-hyperlegible/400.css';
import '@fontsource/atkinson-hyperlegible/700.css';
import './styles/tokens.css';
import './styles/base.css';
import './styles/layout.css';
import './styles/components.css';
import { h } from './dom.js';
import { loadData } from './data/load.js';
import { currentRoute, hashFor } from './router.js';
import { nav, safetyNotice, footer } from './components/nav.js';
import { loading, failure } from './components/states.js';
import { heroView } from './views/hero.js';
import { resultsView } from './views/results.js';
import { scenariosView } from './views/scenarios.js';
import { assistantView } from './views/assistant.js';
import { methodView } from './views/method.js';
import { state } from './state.js';

const app = document.getElementById('app');
let cleanups = [];
const TITLES = { '/': 'Home', '/results': 'Results', '/scenarios': 'Scenarios', '/assistant': 'Assistant demo', '/method': 'Method' };

function render() {
  cleanups.forEach((f) => f()); cleanups = [];
  const route = currentRoute();
  const main = h('main', { id: 'main', tabindex: '-1' });
  document.title = `${TITLES[route]} · SnakeSafe`;
  try {
    const d = state.data;
    const views = { '/': () => heroView(d, (f) => cleanups.push(f)), '/results': () => resultsView(d), '/scenarios': () => scenariosView(d), '/assistant': () => assistantView(d), '/method': () => methodView(d) };
    main.append(views[route]());
    if (route === '/') main.append(home(d));
  } catch (e) { main.append(failure(`Something went wrong: ${e.message}`)); }
  const notice = state.data ? state.data.guard.templates.disclaimer.en : '';
  app.replaceChildren(nav(hashFor(route)), safetyNotice(notice), main, footer());
  if (route !== '/' || performance.now() > 1500) window.scrollTo(0, 0);
}

function home(d) {
  const card = (n, t, p) => h('div', { class: 'ss-card' }, h('span', { class: 'ss-eyebrow' }, n), h('h3', {}, t), h('p', {}, p));
  return h('section', { class: 'ss-wrap ss-section' },
    h('h2', {}, 'Three parts, one question'),
    h('div', { class: 'ss-grid ss-grid--3' },
      card('01', 'SnakeSafe Bench', '36 first-aid scenarios across six failure dimensions, 19 rubric items tied to WHO guidance, 12 of them asked in six languages.'),
      card('02', 'SnakeSafe Guard', 'A WHO-grounded prompt and a post-check that blocks unsafe answers and forces escalation to care. Measured before and after on held-out scenarios.'),
      card('03', 'Open and reproducible', 'Every run records its model, date and commit. Sample data is always labelled, and nothing here is presented as a clinical result.')));
}

(async function boot() {
  app.replaceChildren(loading('Loading SnakeSafe…'));
  try { state.data = await loadData(); } catch (e) { app.replaceChildren(failure(e.message)); return; }
  window.addEventListener('hashchange', render);
  render();
})();
