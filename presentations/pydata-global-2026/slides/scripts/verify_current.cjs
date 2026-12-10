/* Verify the composed deck against its section-owned previews, entirely offline. */
const fs = require('node:fs');
const path = require('node:path');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = path.resolve(__dirname, '..');
const config = JSON.parse(fs.readFileSync(path.join(root, 'deck-config.json')));
const pendingCount=config.sections.filter(s=>s.status==='in-progress').length;
const memory=config.sections.find(s=>s.key==='part3'&&s.source);
const memoryIDs=memory?config.slides.filter(s=>s.section==='part3'&&s.kind==='section').map(s=>s.id):[];
const evaluation=config.sections.find(s=>s.key==='part4'&&s.source);
const evaluationIDs=evaluation?config.slides.filter(s=>s.section==='part4'&&s.kind==='section').map(s=>s.id):[];
const quick = process.argv.includes('--quick');
const output = path.join(root, 'review', 'current-assembly');
fs.mkdirSync(output, {recursive:true});
const check = (value, message) => { if (!value) throw new Error(message); };
const read = file => fs.readFileSync(file, 'utf8');
const errors=[], requests=[], issues=[], fidelity=[], responsiveAdjustments=[];
let browser, checks=0, comparisons=0;

async function settle(page) { await page.evaluate(() => new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)))); }
async function go(page, id, theme) {
  await page.evaluate(({id, theme}) => {
    const select=document.getElementById('theme'); select.value=theme;
    select.dispatchEvent(new Event('change'));
    location.hash=id;
  }, {id, theme});
  await settle(page);
}

async function inspect(page, id) {
  return page.locator('#'+id).evaluate(slide => {
    const rect=slide.getBoundingClientRect(), bad=[];
    for(const node of slide.querySelectorAll('*')) {
      if(node.closest('.code-block pre') && node.tagName!=='PRE') continue;
      const box=node.getBoundingClientRect();
      if(!box.width || !box.height) continue;
      if(box.right>rect.right+2 || box.left<rect.left-2 || box.bottom>rect.bottom+2 || box.top<rect.top-2)
        bad.push({kind:'outside slide',tag:node.tagName,class:String(node.className).slice(0,75),text:node.textContent.slice(0,65)});
    }
    if(slide.scrollHeight>slide.clientHeight+2) bad.push({kind:'slide vertical overflow'});
    if(document.documentElement.scrollWidth>innerWidth+1) bad.push({kind:'page horizontal overflow'});
    return bad;
  });
}

async function signature(page, id) {
  return page.locator('#'+id).evaluate(slide => {
    const frame=slide.getBoundingClientRect();
    const scale=innerWidth>=800 ? frame.width/1280 : 1;
    const copy=slide.cloneNode(true);copy.querySelectorAll('footer,template').forEach(n=>n.remove());
    const nodes=[...slide.querySelectorAll('h1,h2,h3,p,li,pre,img,figure,button,svg')].filter(n=>!n.closest('footer'));
    return {text:copy.textContent.replace(/\s+/g,' ').trim(),nodes:nodes.map(node=>{
      const r=node.getBoundingClientRect(), css=getComputedStyle(node);
      return {tag:node.tagName,text:node.tagName==='PRE'?node.textContent:node.textContent.replace(/\s+/g,' ').trim(),
        box:[(r.x-frame.x)/scale,(r.y-frame.y)/scale,r.width/scale,r.height/scale],
        font:css.fontFamily,size:css.fontSize,color:css.color,background:css.backgroundColor,
        image:node.tagName==='IMG'?node.getAttribute('src'):null};
    })};
  });
}

(async()=>{
  browser=await chromium.launch({headless:true,...(process.env.BROWSER_PATH?{executablePath:process.env.BROWSER_PATH}:{})});
  const context=await browser.newContext({viewport:{width:1440,height:900},reducedMotion:'reduce'});
  await context.setOffline(true);
  context.on('request',r=>{if(/^https?:/.test(r.url()))requests.push(r.url());});
  const page=await context.newPage();page.on('pageerror',e=>errors.push(e.message));
  await page.setContent(read(path.join(root,'pydata-shopping-agent-full.html')), {waitUntil:'load'});
  await settle(page);
  check(await page.locator('#slides > .slide').count()===config.main_slides,'Expected configured assembled frames');
  const quickIDs=['opening-title','opening-agenda','contents-part0','contents-part1','contents-part2','contents-part3','contents-part4','contents-closing','part0-code','part0-history-turn2','part0-agent','part0-loop','part1-frameworks','part1-answer','part2-implementation','part2-adk','part3-in-progress','part4-in-progress','closing-references'];
  const targets=quick?config.slides.filter(s=>quickIDs.includes(s.id)||memoryIDs.includes(s.id)||evaluationIDs.includes(s.id)):config.slides;
  const widths=quick?[813,320]:[1440,1366,813,696,390,320];
  for(const width of widths) {
    await page.setViewportSize({width,height:width<800?889:900});
    for(const theme of ['storybook','light','dark']) {
      for(const slide of targets) {
        await go(page,slide.id,theme);checks++;
        for(const issue of await inspect(page,slide.id))issues.push({id:slide.id,width,theme,...issue});
        if(theme==='storybook' && width===1440 && !quick) {
          await page.locator('#'+slide.id).screenshot({path:path.join(output,`${String(slide.number).padStart(2,'0')}-${slide.id}.png`)});
        }
      }
    }
    console.log(`Layout checked at ${width}px`);
  }
  // Compare intrinsic section geometry, text, fonts, colors, and exact embedded images.
  const reference=await context.newPage();reference.on('pageerror',e=>errors.push(e.message));
  for(const entry of config.sections.filter(s=>s.source)) {
    await reference.setContent(read(path.resolve(root,entry.source,entry.preview)),{waitUntil:'load'});
    const members=(quick?targets:config.slides).filter(s=>s.section===entry.key && s.kind!=='contents');
    for(const width of quick?[1440,390]:[1440,390,320]) {
      await page.setViewportSize({width,height:889});await reference.setViewportSize({width,height:889});
      for(const theme of ['storybook','light','dark'])for(const slide of members) {
        await go(page,slide.id,theme);await go(reference,slide.id,theme);
        const actual=await signature(page,slide.id),expected=await signature(reference,slide.id);comparisons++;
        const adjustment=config.responsive_adjustments?.[slide.id];
        const adapted=adjustment && width<=adjustment.max_width;
        if(adapted)responsiveAdjustments.push({id:slide.id,width,theme,reason:adjustment.reason});
        if(actual.text!==expected.text)fidelity.push({id:slide.id,width,theme,kind:'visible text'});
        if(actual.nodes.length!==expected.nodes.length) {fidelity.push({id:slide.id,width,theme,kind:'node count'});continue;}
        for(let i=0;i<actual.nodes.length;i++) {
          const a=actual.nodes[i], b=expected.nodes[i];
          if(a.text!==b.text || a.image!==b.image)fidelity.push({id:slide.id,width,theme,node:i,kind:'source text/image'});
          if(a.box[2]===0 && a.box[3]===0 && b.box[2]===0 && b.box[3]===0)continue;
          const error=Math.max(...a.box.map((n,j)=>Math.abs(n-b.box[j])));
          if((!adapted && (error>2.5 || a.size!==b.size)) || a.font!==b.font || a.color!==b.color || a.background!==b.background)
            fidelity.push({id:slide.id,width,theme,node:i,tag:a.tag,kind:'style/geometry',error,actual:a,expected:b});
        }
      }
    }
    console.log(`Reference compared: ${entry.key}`);
  }
  await reference.close();
  if(!quick) {
    await page.setViewportSize({width:1366,height:889});await go(page,'part2-adk','storybook');
    await page.screenshot({path:path.join(output,'desktop-part2-adk.png'),fullPage:true});
    await page.setViewportSize({width:390,height:844});await go(page,'part1-frameworks','dark');
    await page.screenshot({path:path.join(output,'phone-part1-frameworks.png'),fullPage:true});
    await go(page,'part2-adk','dark');await page.screenshot({path:path.join(output,'phone-part2-adk.png'),fullPage:true});
  }
  await page.setViewportSize({width:1440,height:900});await go(page,'opening-title','storybook');
  await page.keyboard.press('ArrowRight');check(await page.locator('html').getAttribute('data-slide')==='opening-speaker','Arrow navigation');
  await page.click('#show-overview');check(await page.locator('#overview').evaluate(e=>e.open),'Overview opens');
  check(await page.locator('#overview-list button').count()===config.main_slides,'Overview lists all slides');
  check(await page.locator('#overview-list .overview-pending').count()===pendingCount,'Only configured pending markers');await page.keyboard.press('Escape');
  const contentsSlides=config.slides.filter(s=>s.kind==='contents');
  check(contentsSlides.length===7,'Contents before all seven sections');
  for(const slide of contentsSlides) {
    await go(page,slide.id,'storybook');
    const current=page.locator('#'+slide.id+' a[aria-current="step"]');
    check(await current.count()===1,'One current topic: '+slide.id);
    check(await current.getAttribute('data-contents-key')===slide.contents_key,'Correct highlighted topic: '+slide.id);
    for(const item of config.contents.items) {
      await go(page,slide.id,'storybook');
      await page.locator('#'+slide.id+' a[data-contents-key="'+item.key+'"]').click();await settle(page);
      check(await page.locator('html').getAttribute('data-slide')===item.target,'Contents link '+slide.id+' → '+item.target);
    }
  }
  if(memory) {
    for(const id of memoryIDs) {
      await go(page,id,'storybook');
      const images=page.locator('#'+id+' img');
      for(const img of await images.all())check(await img.evaluate(e=>e.complete&&e.naturalWidth>0),'Memory image decoded: '+id);
      await page.click('#show-notes');check((await page.locator('#notes-body').innerText()).length>30,'Memory Notes: '+id);await page.keyboard.press('Escape');
    }
    check(/Illustrative comparison/.test(await page.locator('#part3-compare footer').innerText()),'Memory comparison remains illustrative');
    await go(page,'part3-in-progress','storybook');check(await page.locator('html').getAttribute('data-slide')==='part3-section','Retired memory placeholder bookmark');
    await go(page,'part3-doordash','storybook');check(await page.locator('html').getAttribute('data-slide')==='part3-persistence','Retired DoorDash bookmark');
    await go(page,'contents-part3','storybook');
    check(await page.locator('#contents-part3 a[data-contents-key="part3"] .contents-progress').count()===0,'Memory is no longer marked in progress');
  }
  if(evaluation) {
    check(evaluationIDs.length===5,'Only five main evaluation frames');
    await go(page,'part4-in-progress','storybook');check(await page.locator('html').getAttribute('data-slide')==='part4-section','Retired evaluation placeholder bookmark');
    await go(page,'part4-tests','storybook');check(await page.locator('html').getAttribute('data-slide')==='part4-criteria','Retired unit-test bookmark');
    await go(page,'contents-part4','storybook');
    check(await page.locator('#contents-part4 a[data-contents-key="part4"] .contents-progress').count()===0,'Evaluation has real section frames');
  }
  await go(page,'part1-answer','storybook');await page.click('#show-overview');
  check(await page.locator('#section-contents a[aria-current="step"]').getAttribute('data-contents-key')==='part1','Toolbar highlights current section');
  await page.locator('#section-contents a[data-contents-key="part2"]').click();await settle(page);
  check(await page.locator('html').getAttribute('data-slide')==='part2-section','Toolbar section jump');
  check(!await page.locator('#overview').evaluate(e=>e.open),'Menu closes after jump');
  await page.click('#show-overview');await page.click('#jump-to-all-slides');
  check(await page.locator('#overview-list button[aria-current="true"]').evaluate(e=>e===document.activeElement),'All slides focuses current frame');await page.keyboard.press('Escape');
  await go(page,'opening-agenda','storybook');await page.locator('#opening-agenda a[data-contents-key="part1"]').focus();await page.keyboard.press('Enter');await settle(page);
  check(await page.locator('html').getAttribute('data-slide')==='part1-title','Keyboard section jump');
  await go(page,'part0-agent','storybook');check(await page.locator('html').getAttribute('data-slide')==='part0-agent','Real transferred agent ID');
  await go(page,'part0-loop','storybook');check(await page.locator('html').getAttribute('data-slide')==='part0-loop','Real transferred result ID');
  await page.click('#show-notes');check((await page.locator('#notes-body').innerText()).length>30,'Notes populated');await page.keyboard.press('Escape');
  for(const id of ['opening-title','opening-agenda','contents-part2','part2-section',memory?memoryIDs[0]:'part3-in-progress','closing-transition']) {
    await go(page,id,'storybook');await page.click('#show-notes');
    const title=await page.locator('#notes-title').innerText();
    check(/^Slide \d+ · .+/.test(title)&&!title.includes('undefined'),'Meaningful Notes title: '+id);
    await page.keyboard.press('Escape');
  }
  await go(page,'part1-trace','storybook');await page.locator('[data-capture]').first().click();check(await page.locator('#capture').evaluate(e=>e.open),'Recorded capture dialog');await page.keyboard.press('Escape');
  await go(page,'part0-code','storybook');await page.locator('.slide:not([hidden]) .copy-code').click();
  check(/Copied|selected/.test(await page.locator('.slide:not([hidden]) .copy-code').innerText()),'Code copy/select works');
  await page.setViewportSize({width:320,height:740});await go(page,'part2-adk','storybook');
  const pre=page.locator('#part2-adk pre').first();await pre.focus();const before=await pre.evaluate(e=>e.scrollLeft);await page.keyboard.press('ArrowRight');
  await page.waitForTimeout(160);check(await page.locator('html').getAttribute('data-slide')==='part2-adk','Code arrow keeps current slide');
  check(await pre.evaluate(e=>e.scrollLeft)>before,'Phone code scrolls with keyboard');
  await page.emulateMedia({media:'print'});check(await page.locator('.slide:visible').count()===config.main_slides,'All frames print');await page.emulateMedia({media:'screen'});
  check(errors.length===0,'No runtime errors: '+errors.join('; '));check(requests.length===0,'No external requests');
  const receipt={ok:!issues.length&&!fidelity.length,slides:config.main_slides,pending:pendingCount,contents_frames:contentsSlides.length,contents_links_checked:contentsSlides.length*config.contents.items.length,layout_checks:checks,reference_comparisons:comparisons,responsive_adjustments:responsiveAdjustments,issues,fidelity,errors,requests,controls:'section contents/highlights, toolbar jump, All slides, keyboard, Notes, code copy/select, recorded captures, phone code scrolling and print checked'};
  fs.writeFileSync(path.join(output,quick?'quick-verification.json':'verification.json'),JSON.stringify(receipt,null,2)+'\n');
  console.log(JSON.stringify({ok:receipt.ok,layout_checks:checks,reference_comparisons:comparisons,issues:issues.length,fidelity:fidelity.length}));
  await browser.close();if(!receipt.ok)process.exitCode=1;
})().catch(async e=>{console.error(e.stack);if(browser)await browser.close();process.exitCode=1;});
