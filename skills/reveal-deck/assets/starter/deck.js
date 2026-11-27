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
