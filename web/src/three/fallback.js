// Static SVG coiled snake (no realistic species markings) used when 3D is unavailable.
export function fallbackSvg() {
  const ns = 'http://www.w3.org/2000/svg';
  const s = document.createElementNS(ns, 'svg');
  s.setAttribute('viewBox', '0 0 400 400'); s.setAttribute('role', 'img');
  s.setAttribute('aria-label', 'Illustration of a coiled snake resting on forest leaves');
  s.innerHTML = `
  <defs><radialGradient id="g" cx="50%" cy="45%" r="60%"><stop offset="0" stop-color="#2d4a36"/><stop offset="1" stop-color="#0F1A14"/></radialGradient>
  <pattern id="p" width="14" height="14" patternUnits="userSpaceOnUse"><rect width="14" height="14" fill="#5d7f48"/><path d="M7 0l7 7-7 7-7-7z" fill="#3d5a30"/></pattern></defs>
  <ellipse cx="200" cy="300" rx="170" ry="60" fill="url(#g)"/>
  ${[[90,300,18],[310,305,16],[150,330,14],[260,335,15],[200,350,12],[60,320,12],[340,325,12]].map(([x,y,r],i)=>`<ellipse cx="${x}" cy="${y}" rx="${r*1.6}" ry="${r*.7}" fill="${['#8a5a12','#a8782a','#4A6B3A','#6b5a2a'][i%4]}" opacity=".85" transform="rotate(${i*37} ${x} ${y})"/>`).join('')}
  <g fill="none" stroke-linecap="round">
   <path d="M95 285c-10-40 40-60 105-60s110 25 100 60c-8 30-70 40-100 40s-95-8-105-40z" stroke="#3d5a30" stroke-width="40"/>
   <path d="M120 255c20-35 140-35 160 0 12 22-30 36-80 36s-90-14-80-36z" stroke="#4A6B3A" stroke-width="34"/>
   <path d="M150 232c20-20 80-20 100 0 8 12-20 22-50 22s-58-10-50-22z" stroke="#5d7f48" stroke-width="28"/>
   <path d="M95 285c-10-40 40-60 105-60s110 25 100 60c-8 30-70 40-100 40s-95-8-105-40z" stroke="url(#p)" stroke-width="40" opacity=".5"/>
  </g>
  <path d="M200 205c-6-50 10-110 40-130 14-9 30-4 32 8 2 10-12 14-22 22-16 14-20 60-18 100z" fill="#5d7f48"/>
  <ellipse cx="264" cy="82" rx="20" ry="13" fill="#4A6B3A" transform="rotate(-30 264 82)"/><circle cx="270" cy="76" r="3" fill="#D9A441"/>`;
  return s;
}
