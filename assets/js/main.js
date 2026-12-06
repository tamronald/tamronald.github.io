/* Small progressive enhancements. All content and navigation work without JS. */
(() => {
  'use strict';

  const menuButton = document.querySelector('.nav-toggle');
  const navigation = document.querySelector('.site-nav');
  const mobileQuery = window.matchMedia('(max-width: 760px)');

  if (menuButton && navigation) {
    menuButton.hidden = false;
    navigation.classList.add('is-enhanced');

    const closeMenu = (restoreFocus = false) => {
      navigation.classList.remove('is-open');
      menuButton.setAttribute('aria-expanded', 'false');
      if (restoreFocus) menuButton.focus();
    };

    menuButton.addEventListener('click', () => {
      const isOpen = menuButton.getAttribute('aria-expanded') === 'true';
      navigation.classList.toggle('is-open', !isOpen);
      menuButton.setAttribute('aria-expanded', String(!isOpen));
    });
    navigation.addEventListener('click', (event) => {
      if (event.target.closest('a')) closeMenu();
    });
    document.addEventListener('keydown', (event) => {
      if (event.key === 'Escape' && menuButton.getAttribute('aria-expanded') === 'true') {
        closeMenu(true);
      }
    });
    document.addEventListener('click', (event) => {
      if (!event.target.closest('.nav-wrap')) closeMenu();
    });
    const syncMenu = () => {
      menuButton.hidden = !mobileQuery.matches;
      if (!mobileQuery.matches) closeMenu();
    };
    mobileQuery.addEventListener('change', syncMenu);
    syncMenu();
  }

  // Categories come from content/projects.json when the static pages are built.
  const filters = document.querySelector('.project-filters');
  const cards = [...document.querySelectorAll('.project-card')];
  const filterStatus = document.querySelector('#filter-status');
  if (filters && cards.length) {
    filters.hidden = false;
    filters.addEventListener('click', (event) => {
      const button = event.target.closest('button[data-filter]');
      if (!button) return;
      const category = button.dataset.filter;
      filters.querySelectorAll('button').forEach((filter) => {
        filter.setAttribute('aria-pressed', String(filter === button));
      });
      let visible = 0;
      cards.forEach((card) => {
        card.hidden = category !== 'all' && card.dataset.category !== category;
        if (!card.hidden) visible += 1;
      });
      filterStatus.textContent = `${visible} ${visible === 1 ? 'project' : 'projects'} shown. ${button.textContent.trim()}.`;
    });
  }

  // Update the active home-page section without changing the URL or scroll.
  const sections = [...document.querySelectorAll('main > section[id]')];
  if ('IntersectionObserver' in window && sections.length > 1) {
    const observer = new IntersectionObserver((entries) => {
      const entry = entries.find((item) => item.isIntersecting);
      if (!entry) return;
      navigation?.querySelectorAll('a').forEach((link) => {
        if (link.getAttribute('href') === `#${entry.target.id}`) {
          link.setAttribute('aria-current', 'location');
        } else {
          link.removeAttribute('aria-current');
        }
      });
    }, { rootMargin: '-20% 0px -60% 0px', threshold: 0 });
    sections.forEach((section) => observer.observe(section));
  }

  document.querySelectorAll('[data-year]').forEach((element) => {
    element.textContent = new Date().getFullYear();
  });
})();
