/* Local, classic scripts deliberately support file://. */
(function () {
  'use strict';
  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  const config = window.DECK_CONFIG;
  function motionSettings() {
    return {
      transition: motion.matches ? 'none' : 'fade',
      backgroundTransition: motion.matches ? 'none' : 'fade',
      autoAnimate: !motion.matches,
      autoAnimateDuration: motion.matches ? 0 : config.autoAnimateDuration
    };
  }
  // Local file presentation works; the separate speaker window needs HTTP origin.
  const plugins = location.protocol === 'file:' ? [] : [RevealNotes];
  const deck = new Reveal({
    width: config.width, height: config.height, margin: 0.04,
    minScale: 0.1, maxScale: 2, center: false,
    hash: true, controls: true, controlsTutorial: false,
    progress: true, slideNumber: 'c/t', showSlideNumber: 'speaker',
    view: 'slide', scrollActivationWidth: null,
    autoAnimateEasing: config.autoAnimateEasing,
    autoAnimateUnmatched: true, transitionSpeed: 'fast',
    pdfSeparateFragments: false, pdfMaxPagesPerSlide: 1,
    ...motionSettings(), plugins
  });
  window.deck = deck;
  // Declarative brand components; no network, libraries or per-slide scripting.
  const staticView = () => motion.matches || /(?:^|[?&])print-pdf(?:[=&]|$)/.test(location.search);
  const day = 86400000;
  function dateValue(value) {
    if (!/^\d{4}-\d{2}-\d{2}$/.test(value || '')) return NaN;
    const stamp = Date.parse(value + 'T00:00:00Z');
    return Number.isFinite(stamp) && new Date(stamp).toISOString().slice(0, 10) === value ? stamp : NaN;
  }
  const components = [];
  document.querySelectorAll('[data-count-to]').forEach(node => {
    const target = Number(node.dataset.countTo);
    const decimals = Number(node.dataset.countDecimals || 0);
    if (!Number.isFinite(target) || !Number.isInteger(decimals) || decimals < 0 || decimals > 6) {
      console.warn('Invalid count-up', node); return;
    }
    const format = new Intl.NumberFormat('en-US', {minimumFractionDigits: decimals, maximumFractionDigits: decimals});
    const label = value => (node.dataset.countPrefix || '') + format.format(value) + (node.dataset.countSuffix || '');
    // Stable accessible value; intermediate digits are visual only.
    node.setAttribute('aria-label', label(target));
    node.setAttribute('role', 'img');
    const digits = document.createElement('span');
    digits.setAttribute('aria-hidden', 'true');
    node.replaceChildren(digits);
    components.push({slide: node.closest('section'), duration: 900,
      draw: progress => { digits.textContent = label(target * (1 - Math.pow(1 - progress, 3))); }});
  });
  document.querySelectorAll('[data-year-timeline]').forEach(node => {
    const year = node.dataset.yearTimeline;
    const start = dateValue(year + '-01-01'), end = dateValue(year + '-12-31');
    const through = Number(node.dataset.yearThrough || 12);
    const stepped = node.dataset.yearThrough !== undefined;
    const from = stepped && through > 1 ? Date.UTC(Number(year), through - 1, 0) : start;
    const until = stepped ? Date.UTC(Number(year), through, 0) : end;
    const duration = Number(node.dataset.yearDuration || (stepped ? 1600 : 12000));
    const events = Array.from(node.querySelectorAll('[data-event-date]'));
    const dates = events.map(event => dateValue(event.dataset.eventDate));
    if (!Number.isInteger(through) || through < 1 || through > 12 || !Number.isFinite(start) || !Number.isFinite(end) || !Number.isFinite(duration) || duration <= 0 || dates.some(date => !Number.isFinite(date) || date < start || date > end)) {
      console.warn('Invalid year timeline; leaving content visible', node); return;
    }
    const bar = node.querySelector('.year-bar-fill'), current = node.querySelector('.year-current');
    if (!bar || !current) return;
    components.push({slide: node.closest('section'), duration, draw: progress => {
      const date = from + Math.floor(progress * ((until - from) / day)) * day;
      bar.style.transform = 'scaleX(' + ((date - start) / (end - start)) + ')';
      const calendar = new Date(date);
      current.textContent = calendar.getUTCDate() + '.' + (calendar.getUTCMonth() + 1) + '.';
      events.forEach((event, i) => {
        event.classList.toggle('year-event-pending', dates[i] > date);
        event.setAttribute('aria-hidden', String(dates[i] > date));
      });
    }});
  });
  let frame = 0, elapsed = 0, previous = null;
  function finishAll() {
    cancelAnimationFrame(frame);
    components.forEach(component => component.draw(1));
  }
  function playComponents() {
    cancelAnimationFrame(frame); elapsed = 0; previous = null;
    if (staticView()) { finishAll(); return; }
    const active = components.filter(component => component.slide === deck.getCurrentSlide());
    active.forEach(component => component.draw(0));
    function tick(now) {
      if (!document.hidden && !deck.isOverview() && !deck.isPaused()) {
        if (previous !== null) elapsed += now - previous;
        active.forEach(component => component.draw(Math.min(1, elapsed / component.duration)));
        previous = now;
      } else previous = null;
      if (active.some(component => elapsed < component.duration)) frame = requestAnimationFrame(tick);
    }
    if (active.length) frame = requestAnimationFrame(tick);
  }
  document.addEventListener('visibilitychange', () => { previous = null; });
  ['overviewshown', 'overviewhidden', 'paused', 'resumed'].forEach(event =>
    deck.on(event, () => { previous = null; }));
  // Static content remains complete until the current slide begins its animation.
  finishAll();
  deck.on('ready', playComponents);
  deck.on('slidechanged', playComponents);
  window.addEventListener('beforeprint', finishAll);
  window.addEventListener('afterprint', playComponents);
  motion.addEventListener('change', playComponents);

  // Wait for local fonts before reveal computes dimensions and animation geometry.
  const fonts = (config.fonts || []).flatMap(name => [
    document.fonts.load('400 32px "' + name + '"'),
    document.fonts.load('500 32px "' + name + '"')
  ]);
  Promise.all(fonts).then(() => deck.initialize()).then(() => {
    document.documentElement.dataset.deckReady = 'true';
  }).catch(error => {
    console.error('Deck initialization failed:', error);
    document.body.textContent = 'Unable to load this deck. Keep index.html beside its assets and consult the browser console.';
  });
  motion.addEventListener('change', () => deck.configure(motionSettings()));
})();
