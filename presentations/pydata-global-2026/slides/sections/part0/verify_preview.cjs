// Offline verification, following the accepted section's existing Playwright harness.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const {pathToFileURL} = require('node:url');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = __dirname;
const manifest = JSON.parse(fs.readFileSync(path.join(root, 'preview-manifest.json'), 'utf8'));
const out = path.join(root, 'review');
fs.mkdirSync(out, {recursive:true});
const sha = value => crypto.createHash('sha256').update(value).digest('hex');

(async () => {
  const browser = await chromium.launch({headless:true, ...(process.env.BROWSER_PATH ? {executablePath:process.env.BROWSER_PATH} : {})});
  const issues = [], errors = [], network = [];
  const report = {ok:false, frames:manifest.slides.length, checks:0, issues, errors, network, screenshots:[]};
  try {
    const context = await browser.newContext({viewport:{width:1440,height:950}, reducedMotion:'no-preference'});
    await context.setOffline(true);
    const page = await context.newPage();
    page.on('pageerror', err => errors.push(err.message));
    page.on('request', req => {if (/^https?:/.test(req.url())) network.push(req.url());});
    const url = pathToFileURL(path.join(root, 'preview/part0-preview.html')).href;
    await page.goto(url);
    await page.evaluate(() => document.fonts.ready);
    const ids = await page.locator('.slide').evaluateAll(els => els.map(el => el.id));
    if (JSON.stringify(ids) !== JSON.stringify(manifest.slides.map(s => s.id))) issues.push({manifest:'slide IDs/order differ'});
    const duplicates = await page.locator('[id]').evaluateAll(els => els.map(e=>e.id).filter((id,n,all)=>all.indexOf(id)!==n));
    if (duplicates.length) issues.push({duplicateIds:duplicates});
    const go = async id => {
      await page.evaluate(value => {location.hash=value;}, id);
      await page.waitForFunction(value => document.documentElement.dataset.slide === value, id);
    };
    const viewports = [
      {name:'wide',width:1440,height:950},
      {name:'desktop',width:1328,height:824},
      {name:'small-desktop',width:1024,height:768},
      {name:'user-comments',width:902,height:889},
      {name:'user-latest',width:866,height:889},
      {name:'comment-view',width:696,height:889},
      {name:'phone',width:390,height:844},
    ];
    for (const viewport of viewports) {
      await page.setViewportSize({width:viewport.width,height:viewport.height});
      for (const theme of ['storybook','light','dark']) {
        await page.selectOption('#theme', theme);
        for (const [index,id] of ids.entries()) {
          await go(id);
          report.checks++;
          const found = await page.locator('#'+id).evaluate(slide => {
            const issues=[], r=slide.getBoundingClientRect();
            if (document.documentElement.scrollWidth > innerWidth+1) issues.push('horizontal page overflow');
            if (slide.scrollHeight > slide.clientHeight+2) issues.push('slide overflow');
            const header=slide.querySelector('.slide-header').getBoundingClientRect();
            const body=slide.querySelector('.content').getBoundingClientRect();
            const footer=slide.querySelector('.slide-footer').getBoundingClientRect();
            if (header.bottom > body.top+1) issues.push('header/content overlap');
            if (body.bottom > footer.top+1) issues.push('content/footer overlap');
            const items=[...slide.querySelector('.content').children].filter(e=>!e.classList.contains('sr-only') && e.getBoundingClientRect().height);
            for (let i=1;i<items.length;i++) if (items[i-1].getBoundingClientRect().bottom>items[i].getBoundingClientRect().top+1) issues.push('content items overlap');
            for (const el of slide.querySelectorAll('.content *')) {
              if (el.closest('pre') || el.closest('svg')) continue;
              const b=el.getBoundingClientRect();
              if (!b.width || !b.height) continue;
              if (b.left < r.left-1 || b.right > r.right+1 || b.bottom > footer.top+1) issues.push('out of bounds: '+el.className);
            }
            for (const img of slide.querySelectorAll('img')) if (!img.complete || !img.naturalWidth) issues.push('unloaded image');
            for (const pre of slide.querySelectorAll('pre')) {
              if (innerWidth >= 800 && pre.scrollWidth > pre.clientWidth+2) issues.push('desktop code clipped');
              if (pre.scrollHeight > pre.clientHeight+2) issues.push('code vertically clipped');
              const frame=pre.closest('figure').getBoundingClientRect(), box=pre.getBoundingClientRect();
              if (box.bottom > frame.bottom+1) issues.push('code extends below its frame');
              if (getComputedStyle(pre).userSelect === 'none') issues.push('code not selectable');
              if (!pre.hasAttribute('tabindex')) issues.push('code not keyboard-focusable');
            }
            const rgb = value => (value.match(/[\d.]+/g)||[]).map(Number);
            const luminance = values => values.slice(0,3).map(v=>v/255).map(v=>v<=.04045?v/12.92:Math.pow((v+.055)/1.055,2.4)).reduce((s,v,i)=>s+v*[.2126,.7152,.0722][i],0);
            for (const el of slide.querySelectorAll('.content p,.content h2,.content h3,.content strong,.p0-output-label,.p0-code span[class^="py-"]')) {
              if (!el.textContent.trim() || !el.getBoundingClientRect().width) continue;
              const style=getComputedStyle(el), color=rgb(style.color);
              let ancestor=el, background=[];
              while (ancestor) {
                background=rgb(getComputedStyle(ancestor).backgroundColor);
                if (background.length===3 || background[3]===1) break;
                ancestor=ancestor.parentElement;
              }
              if (!ancestor) continue;
              const a=luminance(color), b=luminance(background), ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
              const large=parseFloat(style.fontSize)>=24 || (parseFloat(style.fontSize)>=18.6667 && parseInt(style.fontWeight)>=700);
              if (ratio<(large?3:4.5)-.01) issues.push('text contrast '+ratio.toFixed(2)+': '+el.className);
            }
            const style=getComputedStyle(slide.querySelector('h1'));
            if (parseFloat(style.fontSize) < 32) issues.push('heading too small');
            return issues;
          });
          if (found.length) issues.push({viewport:viewport.name,theme,id,problems:[...new Set(found)]});
          if (theme === 'storybook' && ['wide','phone','user-comments','user-latest'].includes(viewport.name)) {
            const name = `${viewport.name}-${index+1}-${id}.png`;
            await page.locator('#'+id).screenshot({path:path.join(out,name)});
            report.screenshots.push(name);
          }
          if (theme === 'dark' && viewport.name === 'desktop' && ids.includes(id)) {
            const name = `dark-${id}.png`;
            await page.locator('#'+id).screenshot({path:path.join(out,name)});
            report.screenshots.push(name);
          }
        }
      }
    }
    for (const [id,expected] of Object.entries(manifest.code)) {
      const actual=await page.locator('#'+id+' pre code').textContent();
      if (actual !== expected) issues.push({id,code:'rendered code differs from reviewed source'});
      if (await page.locator('#'+id+' pre code span').count() < 4) issues.push({id,code:'syntax highlighting missing'});
    }
    const imageValues=await page.locator('.slide img').evaluateAll(els=>els.map(e=>e.getAttribute('src')));
    for (const value of imageValues) if (sha(Buffer.from(value.split(',')[1],'base64')) !== manifest.art_sha256) issues.push({art:'shared model portrait bytes changed'});
    if (imageValues.length !== 3 || await page.locator('#part0-notebook .p0-activity-model img').count() !== 1) issues.push({art:'show the model portrait on the two diagrams and the notebook handoff'});
    if (await page.locator('.p0-model svg').count() || await page.locator('.p0-model-face').count()!==2) issues.push({model:'replace the brain icon with a labelled model block'});
    const visibleCopy=await page.locator('.slide .content').allTextContents();
    if (visibleCopy.some(text=>/illustrative/i.test(text))) issues.push({copy:'recurring illustrative captions should be removed'});
    for (const id of ['part0-history','part0-code','part0-notebook']) if (!await page.locator('#'+id+' .content').textContent().then(t=>t.includes('You are a helpful ecommerce assistant.'))) issues.push({id,copy:'ecommerce system instruction missing'});
    if (!await page.locator('#part0-history-turn2 .p0-history-description').textContent().then(t=>t.includes('state is the conversation history'))) issues.push({state:'define conversation state before the agent overview'});
    const numbers=await page.locator('#part0-history .p0-turn-tokens strong, #part0-history-turn2 .p0-turn-tokens strong').allTextContents();
    if (JSON.stringify(numbers)!==JSON.stringify(['20','30','60'])) issues.push({tokens:'example input/output badges differ from the teaching values'});
    for (const id of ['part0-history','part0-history-turn2']) if (!await page.locator('#'+id+' .p0-example-counts').textContent().then(t=>t.includes('Example token counts'))) issues.push({id,tokens:'label the made-up counts as examples'});
    if (manifest.example_token_counts.call2.input !== manifest.example_token_counts.call1.input+manifest.example_token_counts.call1.output+manifest.example_token_counts.new_message) issues.push({tokens:'next-input arithmetic is inconsistent'});
    const expectedIds=['part0-history','part0-code','part0-history-turn2','part0-code-turn2','part0-notebook'];
    if (JSON.stringify(ids)!==JSON.stringify(expectedIds)) issues.push({boundary:'Part 0 must contain exactly four LLM/context frames and the notebook handoff'});
    if (await page.locator('#part0-agent,#part0-loop').count()) issues.push({boundary:'transferred agent/tool sections must be absent from Part 0'});
    const notebookHeadings=await page.locator('#part0-notebook .p0-notebook-steps h2').allTextContents();
    if (JSON.stringify(notebookHeadings)!==JSON.stringify(['Make an LLM call','Send a follow-up with history','Inspect tokens and traces'])) issues.push({notebook:'LLM-only activity steps differ'});
    if (!await page.locator('#part0-notebook .p0-notebook-followup').textContent().then(t=>t.includes('How does that compare with 1080p?'))) issues.push({notebook:'show the follow-up used by the history lesson'});
    if (!await page.locator('#part0-notebook .p0-notebook-steps').textContent().then(t=>t.includes('input/output token counts')) || await page.locator('#part0-notebook .p0-notebook-steps').textContent().then(t=>/ADK|agent|tools?/i.test(t))) issues.push({notebook:'activity must focus on LLM calls, history, tokens and tracing'});
    for (const name of ['part1-outline.md','part1-slides.html','part1-renderer-fragment.py','part1-styles.css']) if (!fs.existsSync(path.join(root,'transfers',name))) issues.push({transfer:'missing preserved Part 1 source '+name});
    if (await page.locator('.slide .content a').count()) issues.push({copy:'unexpected/unverified audience URL'});
    if ((await page.locator('#part0-history .p0-token-line p').textContent()) !== 'Tokens are pieces of text, often words or parts of words.') issues.push({copy:'token definition missing from the merged first call'});
    for (const [id, title] of [['part0-code','Turn 1 in Python'], ['part0-code-turn2','Turn 2 in Python']]) {
      if ((await page.locator('#'+id+' h1').textContent()) !== title) issues.push({id,copy:'the code title must identify its turn'});
    }
    const secondCode = await page.locator('#part0-code-turn2 pre code').textContent();
    const roles = Array.from(secondCode.matchAll(/"role": "(\w+)"/g), match => match[1]);
    if (JSON.stringify(roles) !== JSON.stringify(['system','user','assistant','user'])) issues.push({code:'show all four roles in request order'});
    if ((await page.locator('#part0-code-turn2 .p0-code-caption p').textContent()) !== 'For TVs, 4K typically means 3840 × 2160 pixels.') issues.push({copy:'show the example value of the first reply'});
    if (await page.locator('[data-demo], [data-demo-stage], .p0-demo-controls').count()) issues.push({motion:'rejected highlight sequences remain'});
    if (await page.locator('video,audio,.p0-history-controls,[data-history-view],img[src^="data:image/gif"]').count()) issues.push({history:'remove video, GIF and playback controls from the preview'});
    for (const id of ['part0-history','part0-history-turn2']) {
      await go(id);
      if (await page.locator('#'+id).evaluate(s=>s.getAnimations({subtree:true}).length)) issues.push({id,history:'history frames must be static'});
    }
    await go(expectedIds[0]);
    for (const id of expectedIds.slice(1)) {
      await page.keyboard.press('ArrowRight');
      if (await page.locator('html').getAttribute('data-slide')!==id) issues.push({id,navigation:'unexpected slide after advancing'});
    }
    for (const legacy of ['part0-call','part0-request']) {
      await page.goto(url+'#'+legacy);
      if (await page.locator('html').getAttribute('data-slide')!=='part0-history') issues.push({navigation:'bookmark must open the merged first turn: '+legacy});
    }
    for (const legacy of ['part0-agent','part0-loop']) {
      await page.goto(url+'#'+legacy);
      if (await page.locator('html').getAttribute('data-slide')!=='part0-notebook') issues.push({navigation:'retired bookmark should reach the current Part 0 handoff: '+legacy});
    }
    report.staticHistoryChecks={turns:2,no_media:true,no_playback_controls:true,no_animation:true,token_arithmetic:true,consecutive_navigation:true};
    report.sectionBoundaryChecks={frames:expectedIds.length,agent_tool_slides_absent:true,transfer_sources_preserved:true,llm_only_notebook:true,followup_with_history:true,tokens_and_traces:true,retired_links_redirect_to_handoff:true};
    await page.setViewportSize({width:1328,height:824});
    await page.selectOption('#theme','storybook');
    await go(ids[0]);
    await page.keyboard.press('ArrowRight');
    if (await page.locator('html').getAttribute('data-slide') !== ids[1]) issues.push({navigation:'right arrow failed'});
    await page.keyboard.press('End');
    if (await page.locator('html').getAttribute('data-slide') !== ids.at(-1)) issues.push({navigation:'End failed'});
    await page.keyboard.press('Home');
    await page.getByRole('button',{name:'Slides',exact:true}).click();
    if (!await page.locator('#overview').evaluate(d=>d.open)) issues.push({navigation:'chooser failed'});
    await page.locator('#overview-list button').nth(ids.indexOf('part0-code')).click();
    if (await page.locator('html').getAttribute('data-slide') !== 'part0-code') issues.push({navigation:'chooser selection failed'});
    await page.getByRole('button',{name:'Notes',exact:true}).click();
    if (!await page.locator('#notes').evaluate(d=>d.open) || !await page.locator('#notes-body').textContent().then(t=>t.includes('Presenter cue') && t.includes('Source and preparation'))) issues.push({notes:'speaker/source notes missing'});
    await page.keyboard.press('Escape');
    await page.evaluate(() => {window.testCopied=null; Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async text=>{window.testCopied=text;}}});});
    for (const [id, code] of Object.entries(manifest.code)) {
      await go(id);
      await page.locator('#'+id).getByRole('button',{name:'Copy Python code'}).click();
      if (await page.evaluate(()=>window.testCopied) !== code) issues.push({id,code:'copy does not preserve source'});
    }
    await page.goto(url+'#part0-history');
    if (await page.locator('html').getAttribute('data-slide') !== 'part0-history') issues.push({navigation:'deep link failed'});
    await page.selectOption('#theme','system');
    await page.emulateMedia({colorScheme:'dark'});
    await page.waitForFunction(()=>document.documentElement.dataset.theme==='dark', {}, {timeout:3000});
    if (await page.locator('html').getAttribute('data-theme') !== 'dark') issues.push({theme:'system appearance failed'});
    await page.emulateMedia({media:'print'});
    if (await page.locator('.slide:visible').count() !== ids.length) issues.push({print:'all slides must print'});
    if (!await page.locator('#part0-history').isVisible() || !await page.locator('#part0-history-turn2').isVisible()) issues.push({print:'both static turns must print'});
    await page.emulateMedia({media:'screen',colorScheme:'light'});
    report.ok = !issues.length && !errors.length && !network.length;
    fs.writeFileSync(path.join(out,'verification.json'),JSON.stringify(report,null,2)+'\n');
    console.log(JSON.stringify(report));
    if (!report.ok) process.exitCode=1;
  } finally {await browser.close();}
})().catch(err=>{console.error(err.message);process.exitCode=1;});
