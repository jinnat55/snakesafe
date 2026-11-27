export const ROUTES = ['/', '/results', '/scenarios', '/assistant', '/method'];
// Plain hash names (#results) so the page also works inside hosted frames.
export const hashFor = (route) => (route === '/' ? '#home' : '#' + route.slice(1));
export function currentRoute() {
  const n = location.hash.replace(/^#\/?/, '').split('?')[0];
  const r = n === '' || n === 'home' ? '/' : '/' + n;
  return ROUTES.includes(r) ? r : '/';
}
