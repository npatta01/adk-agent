(() => {
  'use strict';
  const slides = [...document.querySelectorAll('.slide')];
  const ids = slides.map(s => s.id);
  const aliases = {start:'part4-section', eval:'part4-evaluation', tools:'part4-invocation', judge:'part4-judge-input', recovery:'part4-recovery', results:'part4-results', 'part4-tests':'part4-criteria'};
  const resolveId = id => aliases[id] || id;
  const supportingIds = new Set(['part4-invocation','part4-judge-input','part4-judge-verdict','part4-cases','part4-recovery','part4-judge-check','part4-result-states','part4-results']);
  const mainIds = new Set(['part4-section','part4-evaluation','part4-variation','part4-evidence','part4-criteria']);
  function routeOtherPreview(id) {
    if (ids.includes(id)) return false;
    const path = supportingIds.has(id) ? 'supporting-walkthrough.html' : mainIds.has(id) ? 'part4-preview.html' : null;
    if (!path) return false;
    location.replace(`${path}#${id}`);
    return true;
  }
  if (routeOtherPreview(resolveId(location.hash.slice(1)))) return;
  const $ = id => document.getElementById(id);
  const overview = $('overview');
  const notes = $('notes');
  const theme = $('theme');
  function headingText(slide) {
    const heading = slide.querySelector('h1').cloneNode(true);
    heading.querySelectorAll('br').forEach(br => br.replaceWith(' '));
    return heading.textContent.replace(/\s+/g, ' ').trim();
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
    $('slide-announcement').textContent = `Slide ${index + 1} of ${slides.length}: ${$('current-title').textContent}`;
    $('progress-bar').style.width = `${(index + 1) / slides.length * 100}%`;
    [...$('overview-list').children].forEach((button, n) => button.setAttribute('aria-current', String(n === index)));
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
    $('overview-list').children[index].focus();
  }
  function showNotes() {
    $('notes-title').textContent = `Slide ${index + 1} · ${headingText(slides[index])}`;
    $('notes-body').innerHTML = slides[index].querySelector('.speaker-notes').innerHTML;
    notes.showModal();
  }
  $('previous').addEventListener('click', () => go(index - 1));
  $('next').addEventListener('click', () => go(index + 1));
  $('show-overview').addEventListener('click', showOverview);
  $('show-notes').addEventListener('click', showNotes);
  $('close-overview').addEventListener('click', () => overview.close());
  $('close-notes').addEventListener('click', () => notes.close());
  document.querySelectorAll('.copy-code').forEach(button => {
    button.addEventListener('click', async () => {
      const code = button.closest('figure').querySelector('code');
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
  function followHash() {
    const id = resolveId(location.hash.slice(1));
    if (!routeOtherPreview(id)) go(Math.max(0, ids.indexOf(id)), false);
  }
  addEventListener('hashchange', followHash);
  addEventListener('popstate', followHash);
  document.addEventListener('keydown', event => {
    const codeRegion = event.target.closest('.code-block pre');
    if (codeRegion && codeRegion.scrollWidth > codeRegion.clientWidth && /^(ArrowLeft|ArrowRight)$/.test(event.key)) return;
    if (overview.open || notes.open || event.ctrlKey || event.altKey || event.metaKey || /INPUT|TEXTAREA|SELECT/.test(event.target.tagName)) return;
    if (event.target.closest('button,a') && (event.key === ' ' || event.key === 'Enter')) return;
    const actions = {ArrowRight: () => go(index + 1), ArrowDown: () => go(index + 1), PageDown: () => go(index + 1), ' ': () => go(index + 1), ArrowLeft: () => go(index - 1), ArrowUp: () => go(index - 1), PageUp: () => go(index - 1), Home: () => go(0), End: () => go(slides.length - 1), o: showOverview, O: showOverview, n: showNotes, N: showNotes};
    if (actions[event.key]) {event.preventDefault(); actions[event.key]();}
  });
  const initialId = resolveId(location.hash.slice(1));
  if (!ids.includes(initialId)) history.replaceState(null, '', `#${ids[0]}`);
  else if (initialId !== location.hash.slice(1)) history.replaceState(null, '', `#${initialId}`);
  render();
})();
