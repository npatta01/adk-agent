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
    const url = pathToFileURL(path.join(root, 'preview/part1-preview.html')).href;
    await page.goto(url);
    await page.evaluate(() => document.fonts.ready);
    const ids = await page.locator('.slide').evaluateAll(els => els.map(el => el.id));
    if (JSON.stringify(ids) !== JSON.stringify(manifest.slides.map(s => s.id))) issues.push({manifest:'slide IDs/order differ'});
    if (ids[0]!=='part1-title' || ids[1]!=='part1-llm-agent') issues.push({sequence:'section title must precede the original comparison'});
    const duplicates = await page.locator('[id]').evaluateAll(els => els.map(e=>e.id).filter((id,n,all)=>all.indexOf(id)!==n));
    if (duplicates.length) issues.push({duplicateIds:duplicates});
    const go = async id => {
      await page.evaluate(value => {location.hash=value;}, id);
      await page.waitForFunction(value => document.documentElement.dataset.slide === value, id);
    };
    const viewports = [
      {name:'wide',width:1440,height:950},
      {name:'user-comments',width:1268,height:889},
      {name:'desktop',width:1328,height:824},
      {name:'small-desktop',width:1024,height:768},
            {name:'user-latest',width:866,height:889},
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
            for (const el of slide.querySelectorAll('.content p,.content h2,.content h3,.content strong,.p0-output-label,.p1-code span[class^="py-"],.p0-code span[class^="py-"]')) {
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
          if (theme === 'storybook' && ['wide','phone','user-comments'].includes(viewport.name)) {
            const name = `${viewport.name}-${index+1}-${id}.png`;
            await page.locator('#'+id).screenshot({path:path.join(out,name)});
            report.screenshots.push(name);
          }
          if (theme === 'dark' && viewport.name === 'desktop' && ['part1-title','part1-llm-agent','part1-tool','part0-loop','part1-framework-transition','part1-frameworks','part1-agent','part1-answer'].includes(id)) {
            const name = `dark-${id}.png`;
            await page.locator('#'+id).screenshot({path:path.join(out,name)});
            report.screenshots.push(name);
          }
        }
      }
    }

    for (const [key, expected] of Object.entries(manifest.code)) {
      const matches = await page.locator(`[data-code-key="${key}"]`).all();
      if (!matches.length) issues.push({code:key,problem:'source excerpt missing'});
      for (const code of matches) {
        if (await code.textContent() !== expected) issues.push({code:key,problem:'source changed during highlighting'});
        if (await code.locator('span').count()<4) issues.push({code:key,problem:'syntax highlighting missing'});
      }
    }
    for (const id of ['part0-agent','part0-loop']) {
      await page.goto(url+'#'+id);
      if (await page.locator('html').getAttribute('data-slide')!==id) issues.push({id,problem:'transferred frame redirected'});
    }
    const art=await page.locator('#part1-notebook img').getAttribute('src');
    if (sha(Buffer.from(art.split(',')[1],'base64'))!==manifest.art_sha256) issues.push({art:'approved bytes changed'});
    if (await page.locator('.p1-crew img').count()!==1) issues.push({art:'crew image should appear once'});
    const content=await page.locator('.slide .content').allTextContents();
    if (ids.indexOf('part0-agent')!==ids.indexOf('part1-tool')+1) issues.push({sequence:'loop overview must follow the simpler tool introduction'});
    if (ids.indexOf('part1-framework-transition')!==ids.indexOf('part1-frameworks')-1) issues.push({sequence:'transition must directly precede framework comparison'});
    if (await page.locator('#part1-tool pre').count()) issues.push({copy:'introductory tool definition should be code-free'});
    for (const text of ['A Python function','An API request','A Bash command']) if (!await page.locator('#part1-tool .content').textContent().then(t=>t.includes(text))) issues.push({copy:'missing plain-language tool example '+text});
    if (await page.locator('#part0-loop .p0-tool-cycle').count()) issues.push({density:'old four-step combined exchange remains'});
    for (const group of manifest.sequences) {
      const expectedLabels=group.steps.map(s=>s.label);
      for (const [index, step] of group.steps.entries()) {
        const progress=page.locator('#'+step.slide+' .p1-sequence');
        if (await progress.getAttribute('data-step')!==String(index+1)) issues.push({sequence:step.slide,problem:'wrong current step'});
        if (JSON.stringify(await progress.locator('li>span:last-child').allTextContents())!==JSON.stringify(expectedLabels)) issues.push({sequence:step.slide,problem:'shared route labels differ'});
        if (await progress.locator('[aria-current="step"]').count()!==1 || !await progress.locator('[aria-current="step"]').textContent().then(t=>t.includes(step.label))) issues.push({sequence:step.slide,problem:'current step is not clear'});
      }
    }
    if (ids.indexOf('part1-walkthrough')!==ids.indexOf('part1-agent')-1) issues.push({sequence:'working example overview must precede agent definition'});
    if (!await page.locator('#part1-frameworks .content').textContent().then(t=>t.includes('Agent Development Kit')&&t.includes('Google')&&t.includes('LangGraph')&&t.includes('OpenAI Agents SDK'))) issues.push({copy:'framework names or ADK expansion missing'});
    if (await page.locator('#part1-frameworks .p1-framework-options>a').count()!==5) issues.push({logos:'five other framework options required'});
    if (await page.locator('#part1-frameworks .p1-framework-columns>article:last-child .p1-key').count()!==1 || await page.locator('#part1-frameworks .p1-framework-columns>article:last-child .p1-framework-options>a').count()!==5) issues.push({layout:'framework takeaway and options must stay in the right column'});
    for (const logo of manifest.framework_logos) {
      const image=page.locator('#part1-frameworks img[data-framework-logo="'+logo.id+'"]');
      if (await image.count()!==1) {issues.push({logo:logo.id,problem:'official logo missing or duplicated'});continue;}
      const src=await image.getAttribute('src');
      if (!src.startsWith('data:image/') || sha(Buffer.from(src.split(',')[1],'base64'))!==logo.sha256) issues.push({logo:logo.id,problem:'official logo bytes changed or not embedded'});
      if (logo.id!=='adk' && await image.locator('xpath=ancestor::a').getAttribute('href')!==logo.href) issues.push({logo:logo.id,problem:'official framework link changed'});
    }
    if (await page.locator('#part1-llm-agent .p1-single-call strong .teaching-icon').count()!==1 || await page.locator('#part1-llm-agent .p1-clear-tool .teaching-icon').count()!==1) issues.push({icons:'model/tool icons missing from comparison'});
    if (content.some(t=>/thought_signature|GOOGLE_API_KEY|PHOENIX_API_KEY/.test(t))) issues.push({privacy:'unexpected sensitive fields in visible content'});
    if (!content.some(t=>t.includes('Both approaches can implement the same agent loop.'))) issues.push({copy:'framework comparison missing'});
    if (await page.locator('#part1-title .workshop-section-number').count()!==1 || await page.locator('#part1-title .workshop-section-number').textContent()!=='Part 1A') issues.push({copy:'Part 1A divider badge missing'});
    if (await page.locator('#part1-request .workshop-section-number').count()!==1 || await page.locator('#part1-request .workshop-section-number').textContent()!=='Part 1B · Agent flow') issues.push({copy:'Part 1B entry badge missing'});
    if (await page.locator('#part1-walkthrough .workshop-section-number').count()) issues.push({copy:'roadmap repeats Part 1B badge'});
    if (await page.locator('#part1-request .p1-request-message').count()!==2 || await page.locator('#part1-request .p1-request-separator').count()) issues.push({copy:'request/follow-up labels or single-turn copy missing'});
    const requestText=await page.locator('#part1-request .content').textContent();
    if (!requestText.includes('Recorded walkthrough · original user turn') || !requestText.includes('Notebook 2 · subsequent user turn') || !requestText.includes('One message')) issues.push({copy:'request turn labels missing'});
    if (await page.locator('#part0-agent .p0-map-lane').count()!==3 || !await page.locator('#part0-agent .content').textContent().then(t=>t.includes('Shopper UI')&&t.includes('Workshop app / runtime')&&t.includes('Hosted model API')&&t.includes('Subsequent model call'))) issues.push({diagram:'runtime/model/shopper boundaries missing'});
    if (!await page.locator('#part1-notebook h1').textContent().then(t=>t.includes('02_function_tools.ipynb')) || await page.locator('#part1-notebook .p0-notebook-steps>li').count()!==3 || !await page.locator('#part1-notebook .p0-notebook-next').count()) issues.push({activity:'Notebook 2 title, three steps or next action missing'});
    if (!await page.locator('#part1-details .content').textContent().then(t=>t.includes('14566603957')&&t.includes('19117160038'))) issues.push({evidence:'recorded detail-call IDs missing'});
    for (const id of ['part1-search','part1-shortlist','part1-details','part1-answer','part1-trace']) {
      if (!await page.locator('#'+id+' .p1-recorded').count()) issues.push({id,evidence:'saved output not labelled'});
    }
    await page.setViewportSize({width:1328,height:824});
    await page.selectOption('#theme','storybook');
    await go(ids[0]);
    await page.keyboard.press('ArrowRight');
    if (await page.locator('html').getAttribute('data-slide')!==ids[1]) issues.push({navigation:'right arrow failed'});
    await page.keyboard.press('End');
    if (await page.locator('html').getAttribute('data-slide')!==ids.at(-1)) issues.push({navigation:'End failed'});
    await page.keyboard.press('Home');
    await page.getByRole('button',{name:'Slides',exact:true}).click();
    if (!await page.locator('#overview').evaluate(d=>d.open)) issues.push({navigation:'chooser failed'});
    await page.locator('#overview-list button').filter({hasText:'Define the shopping agent'}).click();
    if (await page.locator('html').getAttribute('data-slide')!=='part1-agent') issues.push({navigation:'chooser selection failed'});
    await page.getByRole('button',{name:'Notes',exact:true}).click();
    if (!await page.locator('#notes').evaluate(d=>d.open)||!await page.locator('#notes-body').textContent().then(t=>t.includes('Source and preparation'))) issues.push({notes:'speaker/source notes failed'});
    await page.keyboard.press('Escape');
    await page.evaluate(()=>{window.testCopied=null;Object.defineProperty(navigator,'clipboard',{configurable:true,value:{writeText:async t=>{window.testCopied=t;}}});});
    await page.getByRole('button',{name:'Copy Python code'}).click();
    if (await page.evaluate(()=>window.testCopied)!==manifest.code.agent) issues.push({code:'copy failed'});
    await go('part1-trace');
    await page.getByRole('button',{name:'Open Turn 2 capture',exact:true}).click();
    if (!await page.locator('#capture').evaluate(d=>d.open)) issues.push({capture:'dialog failed'});
    if (!await page.locator('#capture-image').evaluate(i=>i.complete&&i.naturalWidth>0)) issues.push({capture:'image not loaded'});
    await page.keyboard.press('ArrowRight');
    if (await page.locator('html').getAttribute('data-slide')!=='part1-trace') issues.push({capture:'arrows navigated background deck'});
    await page.keyboard.press('Escape');
    await page.selectOption('#theme','system');
    await page.emulateMedia({colorScheme:'dark'});
    await page.waitForFunction(()=>document.documentElement.dataset.theme==='dark',{}, {timeout:3000});
    await page.emulateMedia({media:'print'});
    if (await page.locator('.slide:visible').count()!==ids.length) issues.push({print:'all slides must print'});
    report.ok=!issues.length&&!errors.length&&!network.length;
    fs.writeFileSync(path.join(root,'verification.json'),JSON.stringify(report,null,2)+'\n');
    console.log(JSON.stringify({ok:report.ok,frames:report.frames,checks:report.checks,issues,errors,network,screenshots:report.screenshots.length}));
    if (!report.ok) process.exitCode=1;
  } finally {await browser.close();}
})().catch(err=>{console.error(err.stack);process.exitCode=1;});
