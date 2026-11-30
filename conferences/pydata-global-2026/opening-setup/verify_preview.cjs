const fs = require('node:fs');
const path = require('node:path');
const {pathToFileURL} = require('node:url');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');

const root = __dirname;
const out = path.join(root,'review');
fs.mkdirSync(out,{recursive:true});
const assert = (ok,text) => {if(!ok) throw new Error(text)};

(async () => {
 const browser = await chromium.launch({headless:true,executablePath:process.env.BROWSER_PATH || undefined});
 const context = await browser.newContext({viewport:{width:1440,height:900},reducedMotion:'reduce'});
 await context.setOffline(true);
 const page = await context.newPage();
 const errors = [], requests = [], issues = [];
 page.on('pageerror',error => errors.push(error.message));
 page.on('console',message => {if(message.type() === 'error') errors.push(message.text())});
 page.on('request',request => {if(/^https?:/.test(request.url())) requests.push(request.url())});
 const url = pathToFileURL(path.join(root,'preview/opening-setup-preview.html')).href;
 try {
  await page.goto(url);
  await page.evaluate(() => document.fonts.ready);
  const ids = await page.locator('.slide').evaluateAll(nodes => nodes.map(node => node.id));
  const renderIds = process.argv.includes('--cover-only') ? ['opening-title'] : ids;
  assert(ids.length === 10,'Ten opening/setup frames including prerequisites reminder');
  assert(await page.locator('#opening-title h1').textContent() === 'Build, Trace, and Evaluate a Personalized Shopping Agent','Submitted title');
  assert(!await page.locator('#opening-title').textContent().then(text => text.includes('Nidhin')),'No duplicate name on title slide');
  assert(await page.locator('#opening-title .byline').textContent() === 'PyData Global 2026','Event retained on title slide');
  assert(await page.locator('#opening-title .byline').evaluate(node => Boolean(node.closest('footer'))),'Event label is in the bottom footer');
  assert(await page.locator('#opening-title .eyebrow, #opening-speaker .eyebrow, #opening-outcomes .eyebrow, #opening-agenda .eyebrow').count() === 0,'No repeated Welcome label');
  assert(!await page.locator('body').textContent().then(text => text.includes('A guided notebook tutorial')),'Subtitle removed');
  assert(await page.locator('#opening-speaker .speaker-role').textContent() === 'ML engineer, Search · Walmart','User-supplied short bio');
  assert(await page.locator('#opening-speaker h1').textContent() === 'Nidhin Pattaniyil','Name appears once as the speaker heading');
  assert(await page.locator('#opening-speaker').textContent().then(text => (text.match(/Nidhin/g)||[]).length === 1),'No repeated name within speaker slide');
  assert(await page.locator('#opening-speaker .speaker-photo img').getAttribute('src').then(src=>src.startsWith('data:image/jpeg;base64,')),'Original speaker JPEG is embedded');
  assert(await page.locator('#opening-speaker .speaker-photo img').evaluate(node=>node.naturalWidth===250 && node.naturalHeight===250),'Speaker photo matches the extracted source dimensions');
  assert(await page.locator('#opening-audience').textContent().then(text => text.includes('Beginner to intermediate') && text.includes('May be too introductory if') && text.includes('basic LLM calls')),'Audience level, prerequisites and advanced-attendee fit');
  assert(await page.locator('#opening-audience .audience-advanced').textContent().then(text => text.includes('build agents and deploy them to production') && !text.includes('advanced production techniques')),'Audience note describes existing production experience');
  assert(await page.locator('#opening-outcomes .caption').count() === 0,'Audience guidance has its own slide');
  assert(await page.locator('#opening-outcomes .outcome-lead').count() === 0,'Redundant outcomes lead-in removed');
  assert(await page.locator('#opening-outcomes li').nth(2).textContent().then(text => text.includes('Use simple memory to personalize a shopping recommendation')),'Memory is an explicit learning outcome');
  assert(await page.locator('#opening-agenda .opening-route>li>.teaching-icon').count() === 7,'Every agenda item has an icon');
  assert(await page.locator('#opening-agenda').textContent().then(text => !text.includes('Tracing stays on throughout')),'Tracing caption removed from agenda');
  assert(await page.locator('#setup h1').textContent() === 'Setup','Short Setup transition title');
  assert(await page.locator('#setup .transition-text').textContent().then(text=>text.trim()==='Setup'),'Setup transition has no duplicate subtitle');
  assert(await page.locator('#part0-transition .transition-text').textContent().then(text=>text.trim()==='Part 0 — LLM calls and agents'),'Part 0 transition has no filler subtitle');
  assert(await page.locator('#part0-transition .transition-art .lucide-messages-square').count()===1,'Conversation icon represents prompt and response');
  assert(await page.locator('#part0-transition .transition-art .lucide-brain-circuit').count()===0,'Generic brain icon removed from Part 0 transition');
  assert(await page.locator('#setup').evaluate(node => node.nextElementSibling.id === 'setup-open'),'Workshop instructions immediately follow Setup transition');
  assert(await page.locator('#basics-prerequisites').evaluate(node => node.nextElementSibling.id === 'part0-transition'),'Basics/prerequisites immediately precedes Part 0');
  assert(await page.locator('button').filter({hasText:/Notes/}).count() === 0,'No notes view required');
  assert(await page.locator('#setup-ready').textContent().then(text => !text.includes('Workshop ready')),'No fabricated validation output');
  assert(await page.locator('img').evaluateAll(nodes => nodes.every(node => node.complete && node.naturalWidth > 0)),'Embedded illustration loaded');
  const go = async id => {
   await page.evaluate(id => {location.hash=id},id);
   await page.waitForFunction(id => document.documentElement.dataset.slide === id,id);
  };
  let checks = 0;
  for(const viewport of [{width:1440,height:900},{width:1366,height:768},{width:696,height:889},{width:390,height:844},{width:320,height:740}]) {
   await page.setViewportSize(viewport);
   // Wait for the resize handler's scale update before measuring the same slide.
   await page.waitForFunction(() => Math.abs(Number.parseFloat(document.documentElement.style.getPropertyValue('--scale')) - Math.max(.2,Math.min((innerWidth-48)/1280,(innerHeight-119)/720))) < 0.000001);
   for(const theme of ['storybook','light','dark']) {
    await page.selectOption('#theme',theme);
    for(const id of renderIds) {
     await go(id);
     checks++;
     if(id === 'setup') assert(await page.locator('.setup-flow').evaluate(node => getComputedStyle(node).flexDirection === 'row'),'Setup transition remains horizontal at '+viewport.width);
     if(id==='opening-title') {
      const picture=await page.locator('#opening-title').evaluate(slide=>{
       const s=slide.getBoundingClientRect(),art=slide.querySelector('.lesson-art').getBoundingClientRect(),header=slide.querySelector('.slide-header').getBoundingClientRect();
       return {x:Math.abs((art.left+art.right-s.left-s.right)/2),y:Math.abs((art.top+art.bottom-s.top-s.bottom)/2),headerGap:art.top-header.bottom};
      });
      assert(picture.x<3 && picture.y<3,'Cover illustration centered at '+viewport.width);
      assert(picture.headerGap>=-2,'Title remains above centered cover illustration at '+viewport.width);
     }
     if(['setup','part0-transition'].includes(id)) {
      const position=await page.locator('#'+id).evaluate(slide=>{
       const s=slide.getBoundingClientRect(),text=slide.querySelector('.transition-text').getBoundingClientRect(),art=slide.querySelector('.transition-art').getBoundingClientRect();
       return {y:Math.abs((text.top+text.bottom-s.top-s.bottom)/2),x:Math.abs((text.left+text.right-s.left-s.right)/2),iconGap:text.top-art.bottom};
      });
      assert(position.y<3 && position.x<3,'Transition wording centered: '+id+' at '+viewport.width);
      assert(position.iconGap>=8,'Transition icons above the wording: '+id+' at '+viewport.width);
     }
     const bad = await page.locator('#'+id).evaluate(slide => {
      const bounds = slide.getBoundingClientRect();
      const result = [];
      for(const node of slide.querySelectorAll('*')) {
       if(node instanceof SVGElement) continue;
       const box = node.getBoundingClientRect();
       if(!box.width || !box.height) continue;
       if(box.left < bounds.left-2 || box.right > bounds.right+2 || box.top < bounds.top-2 || box.bottom > bounds.bottom+2) result.push({kind:'outside-slide',className:String(node.className),text:node.textContent.slice(0,70)});
      }
      if(document.documentElement.scrollWidth > innerWidth+1) result.push({kind:'horizontal-page-overflow'});
      if(innerWidth>=800) {
       const content = slide.querySelector('.content').getBoundingClientRect();
       for(const node of slide.querySelector('.content').querySelectorAll('*')) {
        if(node instanceof SVGElement) continue;
        const box = node.getBoundingClientRect();
        if(box.width && box.height && box.bottom > content.bottom+2) result.push({kind:'outside-content',className:String(node.className),text:node.textContent.slice(0,70)});
       }
      }
      return result;
     });
     bad.forEach(issue => issues.push({id,width:viewport.width,theme,...issue}));
     if(viewport.width === 1440 && theme === 'storybook') await page.locator('#stage').screenshot({path:path.join(out,id+'.png')});
     if(viewport.width === 390 && theme === 'storybook' && ['opening-speaker','opening-audience','opening-outcomes','setup','setup-open','basics-prerequisites','part0-transition'].includes(id)) await page.screenshot({path:path.join(out,'phone-'+id+'.png'),fullPage:true});
     if(viewport.width === 696 && theme === 'storybook' && ['opening-title','setup','part0-transition'].includes(id)) await page.screenshot({path:path.join(out,'narrow-'+id+'.png'),fullPage:true});
     if(viewport.width === 1440 && theme === 'dark' && id === 'setup-open') await page.locator('#stage').screenshot({path:path.join(out,'dark-'+id+'.png')});
    }
   }
  }
  await page.setViewportSize({width:1440,height:900});
  await page.selectOption('#theme','storybook');
  await page.locator('body').click({position:{x:3,y:75}});
  await page.keyboard.press('Home');
  assert(await page.locator('html').getAttribute('data-slide') === ids[0],'Home navigation');
  await page.keyboard.press('ArrowRight');
  assert(await page.locator('html').getAttribute('data-slide') === ids[1],'Arrow navigation');
  await page.keyboard.press('o');
  assert(await page.locator('#overview').evaluate(dialog => dialog.open),'Overview opens');
  assert(await page.locator('#overview-list button').count() === ids.length,'All slides in overview');
  await page.locator('#overview-list button').filter({hasText:'Open the workshop'}).click();
  assert(await page.locator('html').getAttribute('data-slide') === 'setup-open','Overview selection');
  await page.reload();
  assert(await page.locator('html').getAttribute('data-slide') === 'setup-open','Deep link reload');
  await page.emulateMedia({media:'print'});
  assert(await page.locator('.slide').evaluateAll(nodes => nodes.every(node => getComputedStyle(node).display !== 'none')),'All frames print');
  const allIds = await page.locator('[id]').evaluateAll(nodes => nodes.map(node => node.id));
  assert(new Set(allIds).size === allIds.length,'No duplicate document IDs');
  const result = {ok:issues.length===0 && errors.length===0 && requests.length===0,slides:ids.length,checkedSlides:renderIds,checks,issues,runtimeErrors:errors,externalRequests:requests,offline:true,navigation:'arrows, Home, overview, reloadable deep links',viewports:[1440,1366,696,390,320],themes:['storybook','light','dark']};
  fs.writeFileSync(path.join(out,'verification.json'),JSON.stringify(result,null,2)+'\n');
  console.log(JSON.stringify(result,null,2));
  if(!result.ok) process.exitCode=1;
 } finally {await browser.close()}
})().catch(error => {console.error(error);process.exitCode=1});
