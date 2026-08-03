document.addEventListener('DOMContentLoaded', () => {
  const menuButton = document.querySelector('.menu-toggle');
  const navigation = document.querySelector('#site-nav');

  if (menuButton && navigation) {
    const closeMenu = () => {
      navigation.classList.remove('is-open');
      menuButton.setAttribute('aria-expanded', 'false');
    };

    menuButton.addEventListener('click', () => {
      const isOpen = navigation.classList.toggle('is-open');
      menuButton.setAttribute('aria-expanded', String(isOpen));
    });

    navigation.querySelectorAll('a[href^="#"]').forEach((link) => {
      link.addEventListener('click', closeMenu);
    });
  }

  const copyButton = document.querySelector('[data-copy-bibtex]');
  const bibtex = document.querySelector('#paper-bibtex');
  const status = document.querySelector('.copy-status');

  if (copyButton && bibtex && status) {
    let statusTimer;

    const showStatus = (message) => {
      window.clearTimeout(statusTimer);
      status.textContent = message;
      statusTimer = window.setTimeout(() => {
        status.textContent = '';
      }, 3000);
    };

    copyButton.addEventListener('click', async () => {
      const text = bibtex.textContent.trim();
      if (navigator.clipboard && navigator.clipboard.writeText) {
        try {
          await navigator.clipboard.writeText(text);
          showStatus('Copied to clipboard.');
          return;
        } catch (error) {
          // The manual-copy message below is the expected fallback for blocked clipboard access.
        }
      }
      showStatus('Select and copy the BibTeX manually.');
    });
  }
});
