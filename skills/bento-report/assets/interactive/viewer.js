(function () {
  'use strict';
  const modal = document.querySelector('dialog');
  const content = modal.querySelector('.detail-layout');
  const closeButton = modal.querySelector('.close-detail');
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const reduced = () => preference.matches || document.body.dataset.motion === 'off';
  let trigger = null, closing = false, animations = [], previousOverflow = '';
  const stopAnimations = () => { animations.forEach(animation => animation.cancel()); animations = []; };
  function origin() {
    const from = trigger.getBoundingClientRect(), to = modal.getBoundingClientRect();
    return `translate(${from.left-to.left}px,${from.top-to.top}px) scale(${from.width/to.width},${from.height/to.height})`;
  }
  function open(button) {
    if (modal.open) return;
    trigger = button;
    modal.classList.remove('closing');
    const template = document.getElementById(button.dataset.detail);
    content.replaceChildren(template.content.cloneNode(true));
    content.classList.toggle('wide', template.dataset.wide === 'true');
    modal.setAttribute('aria-labelledby', content.querySelector('h2').id);
    for (const key of ['surface','ink','muted','accent','line','page','radius']) modal.style.setProperty('--'+key, button.style.getPropertyValue('--'+key));
    previousOverflow = document.body.style.overflow;
    document.body.style.overflow = 'hidden';
    modal.showModal();
    closeButton.focus({preventScroll:true});
    if (!reduced() && modal.animate) {
      animations.push(modal.animate([{transform:origin(),opacity:.35},{transform:'none',opacity:1}],{duration:540,easing:'cubic-bezier(.16,1,.3,1)'}));
      animations.push(content.querySelector('.detail-copy').animate([{opacity:0,transform:'translateY(14px)'},{opacity:1,transform:'none'}],{duration:320,delay:140,fill:'backwards',easing:'ease-out'}));
    }
    trigger.setAttribute('aria-expanded','true');
  }
  async function close() {
    if (!modal.open || closing) return;
    closing = true;
    modal.classList.add('closing');
    stopAnimations();
    if (!reduced() && modal.animate) {
      const animation = modal.animate([{transform:'none',opacity:1},{transform:origin(),opacity:0}],{duration:320,easing:'cubic-bezier(.4,0,.2,1)',fill:'forwards'});
      animations.push(animation);
      await animation.finished.catch(() => {});
    }
    modal.close();
    stopAnimations();
    document.body.style.overflow = previousOverflow;
    trigger.setAttribute('aria-expanded','false');
    trigger.focus({preventScroll:true});
    closing = false;
  }
  document.querySelectorAll('.detail-trigger').forEach(button => button.addEventListener('click', () => open(button)));
  closeButton.addEventListener('click',close);
  modal.addEventListener('cancel', event => {event.preventDefault();close();});
  modal.addEventListener('click',event => {if(event.target===modal)close();});
  preference.addEventListener('change',()=>{if(reduced())animations.forEach(animation=>animation.finish());});
  window.addEventListener('resize',()=>animations.forEach(animation=>animation.finish()));
})();
