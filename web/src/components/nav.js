import { h } from '../dom.js';
const LINKS = [['#home', 'Home'], ['#results', 'Results'], ['#scenarios', 'Scenarios'], ['#assistant', 'Assistant demo'], ['#method', 'Method']];

export function nav(current) {
  return h('header', { class: 'ss-nav dark' },
    h('div', { class: 'ss-wrap ss-nav__in' },
      h('a', { class: 'ss-nav__brand', href: '#home' }, logo(), 'SnakeSafe'),
      h('nav', { class: 'ss-nav__links', 'aria-label': 'Main' },
        LINKS.map(([href, label]) => h('a', { class: 'ss-nav__link', href, 'aria-current': href === current ? 'page' : null }, label)))));
}

function logo() {
  const s = document.createElementNS('http://www.w3.org/2000/svg', 'svg');
  s.setAttribute('viewBox', '0 0 32 32'); s.setAttribute('width', '26'); s.setAttribute('height', '26'); s.setAttribute('aria-hidden', 'true');
  s.innerHTML = '<path d="M16 5c-6 0-9 4-6 7s9 1 9 5-6 5-9 3" fill="none" stroke="#D9A441" stroke-width="3" stroke-linecap="round"/>';
  return s;
}

export function safetyNotice(text) {
  return h('div', { class: 'ss-safety', role: 'note' },
    h('div', { class: 'ss-safety__in' }, h('span', { 'aria-hidden': 'true' }, '⚠'), h('p', { style: 'margin:0' },
      h('strong', {}, 'Not medical advice. '), text)));
}

export function footer() {
  return h('footer', { class: 'ss-foot' }, h('div', { class: 'ss-wrap' },
    h('p', {}, 'SnakeSafe is an open-source research project built for the Code for Change hackathon. Guidance points are our own paraphrases of WHO material; see the Method page for sources and limits.'),
    h('p', {}, h('a', { href: 'https://github.com/jinnat55/snakesafe', rel: 'noopener' }, 'Source on GitHub'), ' · MIT licence')));
}
