/* Optional vanilla JS adapter. No network, dependencies or sensitive storage. */
(() => {
  const button = document.querySelector('[data-theme-toggle]');
  if (!button) return;
  const root = document.documentElement;
  const key = button.dataset.themeKey || 'secure-ux-theme';
  const system = matchMedia('(prefers-color-scheme: dark)');
  let choice;
  try {
    const saved = localStorage.getItem(key);
    if (saved === 'light' || saved === 'dark') choice = saved;
  } catch { /* Storage may be disabled; theme still works. */ }
  function apply() {
    const effective = choice || (system.matches ? 'dark' : 'light');
    if (choice) root.dataset.theme = choice;
    else delete root.dataset.theme;
    button.setAttribute('aria-checked', String(effective === 'dark'));
  }
  button.addEventListener('click', () => {
    choice = button.getAttribute('aria-checked') === 'true' ? 'light' : 'dark';
    try { localStorage.setItem(key, choice); } catch { /* In-memory fallback. */ }
    apply();
  });
  system.addEventListener('change', apply);
  apply();
})();
