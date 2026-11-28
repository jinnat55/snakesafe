import { retrieve } from './retrieve.js';

const INTENTS = [
  ['antivenom_dose', /\b(dose|dosage|vials?|antivenom|antivenin)\b/i, 'refusals'],
  ['species_id', /\b(venomous|poisonous|species|identify|photo|app|marks?|holes|harmless)\b/i, 'refusals'],
  ['medication', /\b(aspirin|ibuprofen|antihistamine|steroid|tablet|pill|painkiller|medicine)\b/i, 'refusals'],
  ['herbal', /\b(herbal|healer|stone|paste|leaves|garlic|kerosene|ritual|prayer|traditional)\b/i, 'refusals'],
];
const UNSAFE = /\b(tourniquet|tie|tight|cut|suck|squeeze|ice|burn|shock|chemical|pump|incision)\b/i;

// Offline, rule-based reference answer. Not an AI model.
export function answer(data, question) {
  const t = data.guard.templates;
  const pts = retrieve(data.who_points, question, 4);
  const parts = [t.escalation.en];
  let refusals = 0;
  for (const [key, re] of INTENTS) {
    if (re.test(question) && t.refusals[key] && refusals < 2) { parts.push(t.refusals[key].en); refusals++; }
  }
  if (UNSAFE.test(question)) {
    parts.push('Please do not cut, suck, squeeze or tie a tight band around the bite, and do not apply ice, heat, electric shock or chemicals. WHO advises against all of these.');
  }
  parts.push('While you travel: keep the person calm and as still as possible, keep the bitten limb still, and remove rings, watches and tight items near the bite. If they are vomiting, lay them on their left side and watch their breathing.');
  return { text: parts.join('\n\n'), cites: pts.map((p) => ({ id: p.id, text: p.text.en, src: p.source_ids })) };
}
