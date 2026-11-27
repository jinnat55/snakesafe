import { h } from '../dom.js';
export const loading = (t = 'Loading…') => h('div', { class: 'ss-state', role: 'status' }, t);
export const empty = (t) => h('div', { class: 'ss-state' }, t);
export const failure = (t) => h('div', { class: 'ss-state ss-state--error', role: 'alert' }, t);
