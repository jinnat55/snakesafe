import { h } from '../dom.js';
import { answer } from '../assistant/compose.js';

export function assistantView(data) {
  const t = data.guard.templates;
  const root = h('div', { class: 'ss-wrap ss-section' });
  const chat = h('div', { class: 'ss-chat', 'aria-live': 'polite', 'aria-label': 'Conversation' });
  const input = h('input', { id: 'q', type: 'text', 'aria-label': 'Your question', placeholder: 'Ask a snakebite first-aid question…', autocomplete: 'off' });
  function send(q) {
    q = q.trim(); if (!q) return;
    chat.append(h('div', { class: 'ss-msg ss-msg--u' }, q));
    const a = answer(data, q);
    chat.append(h('div', { class: 'ss-msg ss-msg--a ss-reveal' }, a.text,
      h('div', { class: 'ss-cites' }, 'Guidance used: ', a.cites.map((c) => h('span', { class: 'ss-chip', title: `${c.text} (${c.src.join(', ')})` }, c.id)))));
    input.value = '';
    chat.lastChild.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
  }
  root.append(h('span', { class: 'ss-eyebrow' }, 'Assistant demo'), h('h1', { style: 'font-size:var(--ss-fs-3)' }, 'What a guarded answer looks like'),
    h('p', { class: 'ss-lede' }, 'This demo runs entirely in your browser with no AI model and no network calls. It shows how the guard structures an answer: escalation first, WHO guidance points retrieved by keyword, fixed refusals for things it must not advise.'),
    h('p', {}, h('span', { class: 'ss-badge ss-badge--machine' }, 'Offline reference demo, not a language model')),
    h('div', { class: 'ss-card' }, h('p', {}, t.disclaimer.en),
      h('div', { class: 'ss-filter' }, t.suggested_prompts.en.map((p) => h('button', { class: 'ss-pill', type: 'button', onclick: () => send(p) }, p))),
      chat,
      h('form', { class: 'ss-input', onsubmit: (e) => { e.preventDefault(); send(input.value); } }, h('label', { class: 'ss-sr', for: 'q' }, 'Your question'), input, h('button', { class: 'ss-btn ss-btn--dark', type: 'submit' }, 'Ask'))));
  return root;
}
