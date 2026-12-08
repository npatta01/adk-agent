const fs=require('node:fs');
const path=require('node:path');
const {pathToFileURL}=require('node:url');
const {chromium}=require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const packageRoot=__dirname;
const root=path.join(packageRoot,'preview');
(async()=>{
 const browser=await chromium.launch({headless:true,...(process.env.BROWSER_PATH ? {executablePath:process.env.BROWSER_PATH} : {})});
 try{
  const context=await browser.newContext({viewport:{width:1328,height:824},reducedMotion:'reduce'});
  await context.setOffline(true);
  const page=await context.newPage();
  const errors=[],issues=[],network=[];
  page.on('pageerror',error=>errors.push(error.message));
  page.on('request',req=>{if(/^https?:/.test(req.url()))network.push(req.url());});
  await page.goto(pathToFileURL(path.join(root,'closing-preview.html')).href);
  await page.evaluate(()=>document.fonts.ready);
  const ids=await page.locator('.slide').evaluateAll(els=>els.map(e=>e.id));
  const go=async id=>{await page.evaluate(value=>location.hash=value,id);await page.waitForFunction(value=>document.documentElement.dataset.slide===value,id);};
  let checks=0;
  const captureRoot=path.join(packageRoot,'review','conclusion-transition');fs.mkdirSync(captureRoot,{recursive:true});
  for(const viewport of [{name:'desktop',width:1328,height:824},{name:'comment-view',width:696,height:889},{name:'phone',width:390,height:844}]){
   await page.setViewportSize(viewport);
   for(const theme of ['storybook','light','dark']){
    await page.selectOption('#theme',theme);
    for(let n=0;n<ids.length;n++){
     const id=ids[n];await go(id);checks++;
     const bad=await page.locator('#'+id).evaluate(slide=>{
      const result=[],r=slide.getBoundingClientRect();
      if(document.documentElement.scrollWidth>innerWidth+1)result.push('horizontal page overflow');
      if(slide.scrollHeight>slide.clientHeight+2)result.push('slide content overflow');
      const head=slide.querySelector('.slide-header').getBoundingClientRect();
      const body=slide.querySelector('.content').getBoundingClientRect();
      const foot=slide.querySelector('.slide-footer').getBoundingClientRect();
      if(!slide.classList.contains('closing-transition')&&head.bottom>body.top+1)result.push('header/content overlap');
      if(body.bottom>foot.top+1)result.push('content/footer overlap');
      if(slide.classList.contains('closing-transition')){
       const h=slide.querySelector('h1').getBoundingClientRect();
       const icon=slide.querySelector('.closing-transition-icon').getBoundingClientRect();
       if(Math.abs((h.top+h.bottom)/2-(r.top+r.bottom)/2)>2)result.push('transition title must be vertically centered');
       if(Math.abs((h.left+h.right)/2-(r.left+r.right)/2)>2)result.push('transition title must be horizontally centered');
       if(icon.bottom>=h.top)result.push('transition icon must be separate above title');
      }
      for(const e of slide.querySelectorAll('.content p,.content li,.content h2,.content a,.content img')){
       const b=e.getBoundingClientRect();
       if(!b.width||!b.height)continue;
       if(b.left<r.left-1||b.right>r.right+1||b.bottom>r.bottom+1)result.push('out of bounds: '+e.tagName);
      }
      for(const img of slide.querySelectorAll('img'))if(!img.complete||!img.naturalWidth)result.push('unloaded image');
      return result;
     });
     if(bad.length)issues.push({viewport:viewport.name,theme,id,problems:bad});
     if(theme==='storybook')await page.locator('#'+id).screenshot({path:path.join(captureRoot,`${viewport.name}-${n+1}.png`)});
     if(theme==='dark'&&viewport.name==='desktop'&&id==='closing-references')await page.locator('#'+id).screenshot({path:path.join(captureRoot,'desktop-dark-references.png')});
    }
   }
  }
  const links=await page.locator('#closing-references a').evaluateAll(els=>els.map(e=>({label:e.textContent,url:e.href})));
  if(links.length!==4)issues.push({links:'expected four source links'});
  const recap=await page.locator('#closing-recap .content').textContent();
  if(!recap.includes('Add simple memory for shopper preferences.'))issues.push({copy:'recap must include the simple preference-memory outcome'});
  if(!recap.includes('Build a shopping agent with Python tools.'))issues.push({copy:'recap must describe what participants learned to do'});
  if(ids.length!==4||ids[0]!=='closing-transition'||ids.includes('closing-takeaway'))issues.push({copy:'conclusion transition must precede the recap, without restoring the generic takeaway'});
  if(await page.locator('#closing-recap .teaching-icon').count()!==5)issues.push({icons:'expected five accepted agenda icons'});
  if(await page.locator('.slide img').count()!==1)issues.push({art:'only the exact approved illustration should appear'});
  const embedded=await page.locator('#closing-questions img').getAttribute('src');
  const crypto=require('node:crypto');
  const artHash=crypto.createHash('sha256').update(Buffer.from(embedded.split(',')[1],'base64')).digest('hex');
  if(artHash!=='8957c72e7a5ca541c5ffbf60a3d07aef4f3ff85309c8e190957e6104ba956bdf')issues.push({art:'approved artwork bytes do not match'});
  await page.selectOption('#theme','storybook');
  const iconColors=await page.locator('#closing-recap .teaching-icon').evaluateAll(els=>els.map(e=>getComputedStyle(e).color));
  if(new Set(iconColors).size<3)issues.push({colors:'restore the distinct approved warm, teal and purple icon colors'});
  await page.goto(pathToFileURL(path.join(root,'closing-preview.html')).href+'#closing-takeaway');
  await page.waitForFunction(()=>document.documentElement.dataset.slide==='closing-recap');
  await page.setViewportSize({width:1328,height:824});await page.selectOption('#theme','storybook');await go(ids[0]);
  await page.keyboard.press('ArrowRight');
  if(await page.locator('html').getAttribute('data-slide')!==ids[1])issues.push({navigation:'ArrowRight failed'});
  await page.getByRole('button',{name:'Slides',exact:true}).click();
  if(!await page.locator('#overview').evaluate(d=>d.open))issues.push({navigation:'slide chooser did not open'});
  await page.keyboard.press('Escape');
  await page.getByRole('button',{name:'Notes',exact:true}).click();
  if(!await page.locator('#notes').evaluate(d=>d.open))issues.push({navigation:'notes did not open'});
  await page.keyboard.press('Escape');
  const report={ok:!errors.length&&!issues.length&&!network.length,slides:ids.length,checks,errors,issues,network,links};
  fs.writeFileSync(path.join(packageRoot,'review','verification.json'),JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify(report));
  if(!report.ok)process.exitCode=1;
 }finally{await browser.close();}
})().catch(err=>{console.error(err);process.exitCode=1;});
