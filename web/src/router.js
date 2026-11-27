export const ROUTES = ['/', '/results', '/scenarios', '/assistant', '/method'];
export function currentRoute() {
  const r = (location.hash.replace(/^#/, '') || '/').split('?')[0];
  return ROUTES.includes(r) ? r : '/';
}
