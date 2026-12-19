(() => {
  const storageKey = 'mo.md-theme';
  const system = window.matchMedia('(prefers-color-scheme: dark)');
  let savedTheme;
  let toggle;

  try {
    savedTheme = localStorage.getItem(storageKey);
  } catch {
    // Theme switching still works when storage is unavailable.
  }

  function applyTheme() {
    const theme = savedTheme === 'light' || savedTheme === 'dark'
      ? savedTheme
      : system.matches ? 'dark' : 'light';
    document.documentElement.dataset.theme = theme;
    if (toggle) {
      const next = theme === 'dark' ? 'Light mode' : 'Dark mode';
      toggle.textContent = next;
      toggle.setAttribute('aria-label', `Switch to ${next.toLowerCase()}`);
    }
  }

  applyTheme();
  system.addEventListener('change', applyTheme);
  document.addEventListener('DOMContentLoaded', () => {
    toggle = document.querySelector('[data-theme-toggle]');
    if (!toggle) return;
    toggle.addEventListener('click', () => {
      savedTheme = document.documentElement.dataset.theme === 'dark' ? 'light' : 'dark';
      try {
        localStorage.setItem(storageKey, savedTheme);
      } catch {
        // Keep the selected theme active for this page.
      }
      applyTheme();
    });
    applyTheme();
    toggle.hidden = false;
  });
})();
