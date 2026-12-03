(function () {
  'use strict';
  const modal = document.querySelector('dialog');
  const content = modal.querySelector('.detail-layout');
  const closeButton = modal.querySelector('.close-detail');
  const moreButton = modal.querySelector('.more-details');
  const endLabel = modal.querySelector('.details-end');
  const preference = matchMedia('(prefers-reduced-motion: reduce)');
  const reduced = () => preference.matches || document.body.dataset.motion === 'off';
  let trigger = null, closing = false, animations = [], previousOverflow = '';
  const stopAnimations = () => { animations.forEach(animation => animation.cancel()); animations = []; };
  function updateScrollHint() {
    const more = content.scrollHeight - content.clientHeight - content.scrollTop > 2;
    moreButton.hidden = !more;
    endLabel.hidden = more;
    if (!more && document.activeElement === moreButton) closeButton.focus({preventScroll:true});
  }
  function visibleTrigger() {
    if (trigger.getBoundingClientRect().width) return trigger;
    // A resize can switch between canvas and reading mode while details are open.
    return Array.from(document.querySelectorAll('.detail-trigger')).find(button =>
      button.dataset.detail === trigger.dataset.detail && button.getBoundingClientRect().width) || trigger;
  }
  function origin() {
    const from = visibleTrigger().getBoundingClientRect(), to = modal.getBoundingClientRect();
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
    content.scrollTop = 0;
    content.scrollLeft = 0;
    updateScrollHint();
    requestAnimationFrame(updateScrollHint);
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
    visibleTrigger().focus({preventScroll:true});
    closing = false;
  }
  document.querySelectorAll('.detail-trigger').forEach(button => button.addEventListener('click', () => open(button)));
  closeButton.addEventListener('click',close);
  content.addEventListener('scroll',updateScrollHint,{passive:true});
  moreButton.addEventListener('click',()=>content.scrollBy({top:content.clientHeight*.75,behavior:reduced()?'instant':'smooth'}));
  if (typeof ResizeObserver !== 'undefined') new ResizeObserver(updateScrollHint).observe(content);
  modal.addEventListener('cancel', event => {event.preventDefault();close();});
  modal.addEventListener('click',event => {if(event.target===modal)close();});
  preference.addEventListener('change',()=>{if(reduced())animations.forEach(animation=>animation.finish());});
  window.addEventListener('resize',()=>{animations.forEach(animation=>animation.finish());updateScrollHint();});
})();
