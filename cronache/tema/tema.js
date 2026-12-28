/* Theme button: adds itself to the header and remembers the choice in the reader's browser.
   The saved theme is applied by the small inline script in the page head, before the first paint. */
(() => {
  const KEY = 'cronache-tema';
  const root = document.documentElement;
  const legends = document.getElementById('lgbtn');
  if (!legends) return;

  const icon = (name, shapes) =>
    `<svg class="${name}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${shapes}</svg>`;

  const button = document.createElement('button');
  button.type = 'button';
  button.className = 'temabtn';
  button.innerHTML =
    icon('sole', '<circle cx="12" cy="12" r="4.2"/><path d="M12 2.5v2.4M12 19.1v2.4M2.5 12h2.4M19.1 12h2.4M5.3 5.3 7 7M17 17l1.7 1.7M18.7 5.3 17 7M7 17l-1.7 1.7"/>') +
    icon('luna', '<path d="M20.2 14.3A8.4 8.4 0 0 1 9.7 3.8a8.4 8.4 0 1 0 10.5 10.5z"/>');

  const isLight = () => root.dataset.tema === 'chiaro';
  const label = () => {
    button.title = isLight() ? 'Passa al tema scuro' : 'Passa al tema chiaro';
    button.setAttribute('aria-label', button.title);
  };

  button.addEventListener('click', () => {
    if (isLight()) delete root.dataset.tema;
    else root.dataset.tema = 'chiaro';
    try { localStorage.setItem(KEY, isLight() ? 'chiaro' : 'scuro'); } catch (e) { /* storage blocked: the choice lasts for this visit */ }
    label();
  });

  label();
  legends.after(button);
})();
