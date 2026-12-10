(() => {
  'use strict';
  const slides = [...document.querySelectorAll('.slide')];
  const ids = slides.map(s => s.id);
  const aliases = /* __ASSEMBLY_ALIASES__ */ {};
  const resolveId = id => aliases[id] || id;
  const $ = id => document.getElementById(id);
  const overview = $('overview');
  const notes = $('notes');
  const theme = $('theme');
  const stage = $('stage');
  const pointerToggle = $('pointer-toggle');
  const pointer = $('presentation-pointer');
  let pointerEnabled = false;
  let pointerPosition = null;

  function drawPointer() {
    pointer.hidden = !pointerEnabled || pointerPosition === null;
    if (!pointer.hidden) {
      const {x, y} = pointerPosition;
      pointer.style.transform = `translate3d(${x}px, ${y}px, 0) translate(-50%, -50%)`;
    }
  }

  function clearPointer() {
    pointerPosition = null;
    drawPointer();
  }

  function togglePointer() {
    pointerEnabled = !pointerEnabled;
    pointerToggle.setAttribute('aria-pressed', String(pointerEnabled));
    drawPointer();
  }

  stage.addEventListener('pointermove', event => {
    if (event.pointerType === 'touch') return;
    pointerPosition = {x: event.clientX, y: event.clientY};
    drawPointer();
  });
  stage.addEventListener('pointerleave', clearPointer);
  stage.addEventListener('pointercancel', clearPointer);
  addEventListener('blur', clearPointer);
  addEventListener('resize', clearPointer);
  pointerToggle.addEventListener('click', togglePointer);

  function headingText(slide) {
    const heading = slide.querySelector('h1').cloneNode(true);
    heading.querySelectorAll('br').forEach(br => br.replaceWith(' '));
    const title=heading.textContent.replace(/\s+/g, ' ').trim();
    return slide.dataset.frameKind==='contents' ? `${title} · ${slide.dataset.contentsLabel}` : title;
  }
  let index = Math.max(0, ids.indexOf(resolveId(location.hash.slice(1))));
  const storedTheme = (() => {try {return localStorage.getItem('pydata-theme');} catch {return null;}})();
  theme.value = ['storybook', 'light', 'dark', 'system'].includes(storedTheme) ? storedTheme : 'storybook';
  const systemDark = matchMedia('(prefers-color-scheme: dark)');
  function applyTheme() {
    document.documentElement.dataset.theme = theme.value === 'system' ? (systemDark.matches ? 'dark' : 'light') : theme.value;
  }
  theme.addEventListener('change', () => {applyTheme(); try {localStorage.setItem('pydata-theme', theme.value);} catch {}});
  systemDark.addEventListener('change', applyTheme);
  applyTheme();
  function resize() {
    const scale = Math.min((innerWidth - 48) / 1280, (innerHeight - 104) / 720);
    document.documentElement.style.setProperty('--scale', String(Math.max(.2, scale)));
  }
  addEventListener('resize', resize);
  function render() {
    slides.forEach((slide, n) => {slide.hidden = n !== index;});
    $('previous').disabled = index === 0;
    $('next').disabled = index === slides.length - 1;
    $('counter').textContent = `${index + 1} / ${slides.length}`;
    $('current-title').textContent = headingText(slides[index]);
    $('section-status').textContent = slides[index].dataset.sectionLabel + (slides[index].dataset.sectionStatus === 'in-progress' ? ' · In progress' : '');
    $('slide-announcement').textContent = `Slide ${index + 1} of ${slides.length}: ${$('current-title').textContent}`;
    $('progress-bar').style.width = `${(index + 1) / slides.length * 100}%`;
    [...$('overview-list').children].forEach((button, n) => button.setAttribute('aria-current', String(n === index)));
    $('section-contents').querySelectorAll('a[data-contents-key]').forEach(link => {
      const current=link.dataset.contentsKey===slides[index].dataset.contentsKey;
      link.classList.toggle('is-current',current);
      if(current)link.setAttribute('aria-current','step');
      else link.removeAttribute('aria-current');
    });
    document.title = `${index + 1}. ${$('current-title').textContent} · PyData`;
    document.documentElement.dataset.slide = ids[index];
    resize();
  }
  function go(n, updateHash = true) {
    index = Math.min(slides.length - 1, Math.max(0, n));
    if (updateHash && location.hash !== `#${ids[index]}`) history.pushState(null, '', `#${ids[index]}`);
    render();
    if (innerWidth < 800) scrollTo({top: 0, behavior: 'instant'});
  }
  slides.forEach((slide, n) => {
    slide.setAttribute('aria-labelledby', `title-${slide.id}`);
    slide.querySelector('h1').id = `title-${slide.id}`;
    const button = document.createElement('button');
    button.type = 'button';
    if (slide.dataset.sectionStatus === 'in-progress') button.classList.add('overview-pending');
    const number = document.createElement('span');
    number.textContent = String(n + 1).padStart(2, '0');
    const title = document.createElement('strong');
    title.textContent = `${slide.classList.contains('appendix') ? 'Appendix · ' : ''}${headingText(slide)}`;
    button.append(number, title);
    button.addEventListener('click', () => {overview.close(); go(n);});
    $('overview-list').append(button);
  });
  function showOverview() {
    overview.showModal();
    $('section-contents').querySelector('[aria-current="step"]').focus();
  }
  function showNotes() {
    notes.dataset.assembly = slides[index].dataset.assembly;
    $('notes-title').textContent = `Slide ${index + 1} · ${slides[index].dataset.time || headingText(slides[index])}`;
    $('notes-body').innerHTML = slides[index].querySelector('.speaker-notes').innerHTML;
    notes.showModal();
  }
  $('previous').addEventListener('click', () => go(index - 1));
  $('next').addEventListener('click', () => go(index + 1));
  $('show-overview').addEventListener('click', showOverview);
  $('show-notes').addEventListener('click', showNotes);
  $('close-overview').addEventListener('click', () => overview.close());
  $('jump-to-all-slides').addEventListener('click', () => $('overview-list').children[index].focus());
  $('section-contents').addEventListener('click', event => {
    if(event.target.closest('a'))overview.close();
  });
  $('close-notes').addEventListener('click', () => notes.close());
  document.querySelectorAll('.copy-code').forEach(button => {
    button.addEventListener('click', async () => {
      const code = button.closest('.code-block,figure').querySelector('code');
      try {
        if (!navigator.clipboard) throw new Error('Clipboard unavailable');
        await navigator.clipboard.writeText(code.textContent);
        button.textContent = 'Copied';
      } catch {
        const range = document.createRange();
        range.selectNodeContents(code);
        const selection = getSelection();
        selection.removeAllRanges();
        selection.addRange(range);
        button.textContent = 'Code selected';
      }
      setTimeout(() => { button.textContent = 'Copy code'; }, 1800);
    });
  });
  addEventListener('hashchange', () => go(Math.max(0, ids.indexOf(resolveId(location.hash.slice(1)))), false));
  addEventListener('popstate', () => go(Math.max(0, ids.indexOf(resolveId(location.hash.slice(1)))), false));
  document.addEventListener('keydown', event => {
    const codeRegion = event.target.closest('.code-block pre');
    if (codeRegion && codeRegion.scrollWidth > codeRegion.clientWidth && /^(ArrowLeft|ArrowRight)$/.test(event.key)) return;
    if (overview.open || notes.open || $('capture').open || event.ctrlKey || event.altKey || event.metaKey || /INPUT|TEXTAREA|SELECT/.test(event.target.tagName)) return;
    if (event.target.closest('button,a') && (event.key === ' ' || event.key === 'Enter')) return;
    if (event.repeat && (event.key === 'p' || event.key === 'P')) return;
    const actions = {ArrowRight: () => go(index + 1), ArrowDown: () => go(index + 1), PageDown: () => go(index + 1), ' ': () => go(index + 1), ArrowLeft: () => go(index - 1), ArrowUp: () => go(index - 1), PageUp: () => go(index - 1), Home: () => go(0), End: () => go(slides.length - 1), o: showOverview, O: showOverview, n: showNotes, N: showNotes, p: togglePointer, P: togglePointer};
    if (actions[event.key]) {event.preventDefault(); actions[event.key]();}
  });
  const initialId = resolveId(location.hash.slice(1));
  if (!ids.includes(initialId)) history.replaceState(null, '', `#${ids[0]}`);
  else if (initialId !== location.hash.slice(1)) history.replaceState(null, '', `#${initialId}`);
  render();
})();


document.querySelectorAll('[data-capture]').forEach(button => {
  button.addEventListener('click', () => {
    const img = document.querySelector('#asset-' + button.dataset.capture).content.querySelector('img');
    const target = document.getElementById('capture-image');
    target.src=img.src; target.alt=img.alt;
    document.getElementById('capture').showModal();
  });
});
document.getElementById('close-capture').addEventListener('click', () => document.getElementById('capture').close());
