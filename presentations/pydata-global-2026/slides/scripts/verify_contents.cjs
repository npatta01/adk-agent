/* Focused feedback-viewport and phone checks for section navigation. */
const fs=require('node:fs'), path=require('node:path');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE||'playwright');
const root=path.resolve(__dirname,'..'), out=path.join(root,'review/current-assembly');
const config=JSON.parse(fs.readFileSync(path.join(root,'deck-config.json'),'utf8'));
const evaluationTarget=config.contents.items.find(s=>s.key==='part4').target;
const assert=(ok,why)=>{if(!ok)throw Error(why);};
let browser;
(async()=>{
  browser=await chromium.launch({headless:true,executablePath:process.env.BROWSER_PATH});
  const context=await browser.newContext({reducedMotion:'reduce'});await context.setOffline(true);
  const page=await context.newPage();const errors=[];page.on('pageerror',e=>errors.push(e.message));
  await page.setContent(fs.readFileSync(path.join(root,'pydata-shopping-agent-full.html'),'utf8'));
  const go=async(id,theme)=>{await page.evaluate(({id,theme})=>{
    const select=document.getElementById('theme');select.value=theme;select.dispatchEvent(new Event('change'));location.hash=id;
  },{id,theme});await page.evaluate(()=>new Promise(r=>requestAnimationFrame(()=>requestAnimationFrame(r))));};
  let checks=0;
  for(const width of [813,390,320])for(const theme of ['storybook','light','dark']){
    await page.setViewportSize({width,height:889});await go('opening-agenda',theme);
    assert(await page.locator('#opening-agenda a').count()===7,'Seven initial sections');
    assert(await page.locator('#opening-agenda a[aria-current="step"]').getAttribute('href')==='#setup','Initial Setup highlight');
    if(theme==='storybook')await page.screenshot({path:path.join(out,`contents-${width}.png`),fullPage:true});
    await go('contents-part2',theme);
    assert(await page.locator('#contents-part2 a[aria-current="step"]').getAttribute('href')==='#part2-section','Part 2 highlight');
    if(width===813&&theme==='storybook')await page.screenshot({path:path.join(out,'contents-part2-813.png'),fullPage:true});
    await go('part1-answer',theme);await page.click('#show-overview');
    assert(await page.locator('#section-contents a[aria-current="step"]').getAttribute('data-contents-key')==='part1','Menu follows current section');
    const overflow=await page.locator('#overview').evaluate(d=>d.scrollWidth>d.clientWidth+1);
    assert(!overflow,'No dialog horizontal overflow at '+width);
    if(theme==='storybook'||(width===320&&theme==='dark'))await page.screenshot({path:path.join(out,`contents-menu-${width}-${theme}.png`)});
    await page.locator('#section-contents a[data-contents-key="part4"]').click();
    await page.evaluate(()=>new Promise(r=>requestAnimationFrame(r)));
    assert(await page.locator('html').getAttribute('data-slide')===evaluationTarget,'Phone menu reaches current evaluation section');
    assert(!await page.locator('#overview').evaluate(d=>d.open),'Phone menu closes');checks++;
  }
  assert(!errors.length,errors.join('; '));
  const receipt={ok:true,checks,widths:[813,390,320],themes:['storybook','light','dark'],errors};
  fs.writeFileSync(path.join(out,'contents-verification.json'),JSON.stringify(receipt,null,2)+'\n');console.log(JSON.stringify(receipt));
  await browser.close();
})().catch(async e=>{console.error(e.stack);if(browser)await browser.close();process.exitCode=1;});
