// Static SVG misty forest with sunbeams, used when 3D is unavailable (no WebGL, reduced motion, low power).
export function fallbackSvg() {
  const ns = 'http://www.w3.org/2000/svg';
  const s = document.createElementNS(ns, 'svg');
  s.setAttribute('viewBox', '0 0 1200 700'); s.setAttribute('preserveAspectRatio', 'xMidYMid slice'); s.setAttribute('role', 'img');
  s.setAttribute('aria-label', 'Illustration of a misty forest with sunbeams through the trees');
  const trunk = (x, w, c, o) => `<rect x="${x}" y="-20" width="${w}" height="760" fill="${c}" opacity="${o}" rx="${w / 3}"/>`;
  s.innerHTML = `
  <defs>
   <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#d9c27a"/><stop offset=".25" stop-color="#7e9b6a"/><stop offset=".6" stop-color="#2c4a38"/><stop offset="1" stop-color="#0F1A14"/></linearGradient>
   <linearGradient id="ray" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffe3a8" stop-opacity=".55"/><stop offset="1" stop-color="#ffe3a8" stop-opacity="0"/></linearGradient>
   <linearGradient id="mist" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#bcd6bf" stop-opacity="0"/><stop offset=".5" stop-color="#bcd6bf" stop-opacity=".35"/><stop offset="1" stop-color="#bcd6bf" stop-opacity="0"/></linearGradient>
  </defs>
  <rect width="1200" height="700" fill="url(#sky)"/>
  ${[80, 210, 420, 560, 760, 900, 1040].map((x, i) => trunk(x, 26 + (i % 3) * 8, '#3d5a47', .45)).join('')}
  <rect y="360" width="1200" height="90" fill="url(#mist)"/>
  ${[10, 150, 330, 480, 690, 840, 1000, 1130].map((x, i) => trunk(x, 40 + (i % 3) * 14, '#22362a', .75)).join('')}
  <g opacity=".8">${[560, 700, 850, 1000].map((x, i) => `<polygon points="${x},-20 ${x + 90 + i * 12},-20 ${x - 160},700 ${x - 330},700" fill="url(#ray)"/>`).join('')}</g>
  <rect y="470" width="1200" height="90" fill="url(#mist)"/>
  <rect y="560" width="1200" height="140" fill="#12201a"/>
  ${Array.from({ length: 70 }, (_, i) => { const x = (i * 97) % 1200, h = 40 + (i * 37) % 70; return `<path d="M${x} 700 q${(i % 2 ? 8 : -8)} ${-h / 2} ${(i % 3) * 5 - 5} ${-h}" stroke="${['#4A6B3A', '#6b8f4e', '#3d5a30'][i % 3]}" stroke-width="3" fill="none" stroke-linecap="round" opacity=".85"/>`; }).join('')}`;
  return s;
}
