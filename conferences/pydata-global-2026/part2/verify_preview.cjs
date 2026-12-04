// Offline render and interaction checks using the existing section's Playwright pattern.
const fs = require('node:fs');
const path = require('node:path');
const crypto = require('node:crypto');
const {pathToFileURL} = require('node:url');
const {chromium} = require(process.env.PLAYWRIGHT_MODULE || 'playwright');
const root = __dirname;
const manifest = JSON.parse(fs.readFileSync(path.join(root,'preview-manifest.json'),'utf8'));
const out = path.join(root,'review');
fs.mkdirSync(out,{recursive:true});
const sha = b => crypto.createHash('sha256').update(b).digest('hex');

(async()=>{
  const browser = await chromium.launch({headless:true,...(process.env.BROWSER_PATH?{executablePath:process.env.BROWSER_PATH}:{})});
  const issues=[], errors=[], network=[];
  const report={ok:false,frames:manifest.slides.length,checks:0,issues,errors,network,screenshots:[],interactions:[]};
  try {
    const context=await browser.newContext({viewport:{width:1440,height:950}});
    await context.setOffline(true);
    const page=await context.newPage();
    page.on('pageerror',e=>errors.push(e.message));
    page.on('request',r=>{if(/^https?:/.test(r.url()))network.push(r.url());});
    const url=pathToFileURL(path.join(root,'preview/part2-preview.html')).href;
    await page.goto(url);
    await page.evaluate(()=>document.fonts.ready);
    const ids=manifest.slides.map(x=>x.id);
    const actual=await page.locator('.slide').evaluateAll(es=>es.map(e=>e.id));
    if(JSON.stringify(ids)!==JSON.stringify(actual))issues.push({order:actual});
    const duplicates=await page.locator('[id]').evaluateAll(es=>es.map(e=>e.id).filter((id,i,a)=>a.indexOf(id)!==i));
    if(duplicates.length)issues.push({duplicateIds:duplicates});
    const go=async id=>{
      await page.evaluate(value=>location.hash=value,id);
      await page.waitForFunction(value=>document.documentElement.dataset.slide===value,id);
    };
    const viewports=[
      {name:'wide',width:1440,height:950},
      {name:'comments',width:1268,height:889},
      {name:'desktop',width:1328,height:824},
      {name:'small-desktop',width:1024,height:768},
      {name:'compact',width:866,height:889},
      {name:'phone',width:390,height:844}
    ];
    for(const viewport of viewports){
      await page.setViewportSize({width:viewport.width,height:viewport.height});
      for(const theme of ['storybook','light','dark']){
        await page.selectOption('#theme',theme);
        for(const id of ids){
          await go(id);
          report.checks++;
          const found=await page.locator('#'+id).evaluate(slide=>{
            const problems=[],r=slide.getBoundingClientRect();
            const header=slide.querySelector('.slide-header').getBoundingClientRect();
            const content=slide.querySelector('.content').getBoundingClientRect();
            const footer=slide.querySelector('.slide-footer').getBoundingClientRect();
            const title=slide.querySelector('h1');
            const titleRange=document.createRange();titleRange.selectNodeContents(title);
            const titleBounds=titleRange.getBoundingClientRect();
            if(titleBounds.left<r.left-1||titleBounds.right>r.right+1||titleBounds.top<r.top-1)problems.push('title out of bounds');
            if(document.documentElement.scrollWidth>innerWidth+1)problems.push('horizontal page overflow');
            if(slide.scrollHeight>slide.clientHeight+2)problems.push('slide overflow');
            if(header.bottom>content.top+1)problems.push('header/content overlap');
            if(content.bottom>footer.top+1)problems.push('content/footer overlap');
            for(const el of slide.querySelectorAll('.content *')){
              if(el.closest('svg'))continue;
              const scrollRegion=el.closest('.code-block pre');
              if(scrollRegion&&el!==scrollRegion&&scrollRegion.scrollWidth>scrollRegion.clientWidth+2)continue;
              const b=el.getBoundingClientRect();
              if(!b.width||!b.height)continue;
              if(b.left<r.left-1||b.right>r.right+1||b.bottom>footer.top+1)problems.push('out of bounds: '+el.className);
              if(el.matches('code')&&el.scrollWidth>el.clientWidth+2&&getComputedStyle(el).display!=='inline')problems.push('clipped code');
            }
            for(const img of slide.querySelectorAll('img'))if(!img.complete||!img.naturalWidth)problems.push('unloaded image');
            const rgb=v=>(v.match(/[\d.]+/g)||[]).map(Number);
            const lum=v=>v.slice(0,3).map(x=>x/255).map(x=>x<=.04045?x/12.92:Math.pow((x+.055)/1.055,2.4)).reduce((s,x,i)=>s+x*[.2126,.7152,.0722][i],0);
            for(const el of slide.querySelectorAll('.content h2,.content h3,.content p,.p2-exchange span,.p2-procedure-topics li,.p2-tool-list li,.p2-file-heading strong,.p2-tool-signature code span,.p2-flow-steps code,.p2-flow-steps strong,.p2-flow figcaption,.p2-guidance-arrow span,.p2-client-code li,.p2-service span,.p2-search-operation code span,.p2-search-decisions li,.p2-model-component strong,.p2-client-component strong,.p2-divider-skill code,.p2-divider-mcp strong,.p2-divider-server li,.code-block code span,.code-block figcaption,.p2-package-file code,.p2-skill-package li')){
              if(!el.textContent.trim())continue;
              const style=getComputedStyle(el),color=rgb(style.color);
              let parent=el,bg=[];
              while(parent){bg=rgb(getComputedStyle(parent).backgroundColor);if(bg.length===3||bg[3]===1)break;parent=parent.parentElement;}
              if(!parent)continue;
              const a=lum(color),b=lum(bg),ratio=(Math.max(a,b)+.05)/(Math.min(a,b)+.05);
              const large=parseFloat(style.fontSize)>=24||(parseFloat(style.fontSize)>=18.6667&&parseInt(style.fontWeight)>=700);
              if(ratio<(large?3:4.5)-.01)problems.push('contrast '+ratio.toFixed(2)+': '+el.className);
            }
            if(parseFloat(getComputedStyle(slide.querySelector('h1')).fontSize)<32)problems.push('heading too small');
            if(getComputedStyle(slide).userSelect==='none')problems.push('text not selectable');
            for(const pre of slide.querySelectorAll('.content .code-block pre')){
              if(pre.tabIndex!==0)problems.push('code cannot receive keyboard focus');
              if(pre.scrollWidth>pre.clientWidth+2){
                if(innerWidth>=800)problems.push('desktop code requires horizontal scroll');
                if(!['auto','scroll'].includes(getComputedStyle(pre).overflowX))problems.push('code clipped without scrolling');
              }
            }
            return [...new Set(problems)];
          });
          if(found.length)issues.push({viewport:viewport.name,theme,id,problems:found});
          if((theme==='storybook'&&['wide','comments','phone'].includes(viewport.name))||(theme==='dark'&&viewport.name==='desktop')){
            const name=`${viewport.name}-${theme}-${id}.png`;
            await page.locator('#'+id).screenshot({path:path.join(out,name)});
            report.screenshots.push(name);
          }
        }
      }
    }
    await page.setViewportSize({width:1440,height:950});
    await go(ids[0]);
    await page.keyboard.press('ArrowRight');
    if(await page.locator('html').getAttribute('data-slide')!==ids[1])issues.push({navigation:'ArrowRight failed'});
    await page.keyboard.press('End');
    if(await page.locator('html').getAttribute('data-slide')!==ids.at(-1))issues.push({navigation:'End failed'});
    await page.keyboard.press('Home');
    await page.click('#show-overview');
    if(await page.locator('#overview-list button').count()!==ids.length)issues.push({overview:'missing choices'});
    await page.locator('#overview-list button').nth(2).click();
    if(await page.locator('html').getAttribute('data-slide')!==ids[2])issues.push({overview:'selection failed'});
    for(const id of ids){
      await go(id);
      await page.click('#show-notes');
      if(!await page.locator('#notes-body').textContent().then(t=>t.includes('Sources')))issues.push({notes:id});
      await page.keyboard.press('Escape');
    }
    const code=page.locator('#part2-skill-mcp .p2-tool-signature code');
    if(JSON.stringify(await code.allTextContents())!==JSON.stringify(['search_products(query)','product_details(product_id)']))issues.push({code:'MCP interface changed'});
    if(await code.locator('.py-call').count()!==2)issues.push({code:'syntax highlighting missing'});
    if(await page.locator('.slide img').count()!==1||await page.locator('#part2-section img').count()!==1)issues.push({art:'exactly one divider image expected'});
    const art=await page.locator('#part2-section img').getAttribute('src');
    report.divider_art_matches_source=art.startsWith('data:image/png;base64,')&&sha(Buffer.from(art.split(',')[1],'base64'))==='9fbcb874a3180343286e73ff46dcd54b4043b663a2a23fb78c75d91463d69537';
    if(!report.divider_art_matches_source)issues.push({art:'divider image differs from selected source'});
    if(await page.locator('#part2-mcp img').count())issues.push({art:'image added to technical MCP diagram'});
    if(ids[0]!=='part2-section'||await page.locator('#part2-section h1').textContent()!=='MCP and Skills')issues.push({divider:'section title/order differs'});
    if(JSON.stringify(await page.locator('.p2-divider-skill h3').allTextContents())!==JSON.stringify(['Find products','Compare options','Check orders']))issues.push({divider:'three example Skill folders missing'});
    if(JSON.stringify(await page.locator('.p2-divider-skill code').allTextContents())!==JSON.stringify(['SKILL.md','SKILL.md','SKILL.md']))issues.push({divider:'editable Skill filenames missing'});
    if(await page.locator('.p2-divider-mcp strong').textContent()!=='MCP'||await page.locator('.p2-divider-server h2').textContent()!=='MCP server')issues.push({divider:'MCP connection/server labels missing'});
    if(ids[1]!=='part2-implementation')issues.push({implementation:'problem must be slide two'});
    if(JSON.stringify(await page.locator('#part2-implementation .p2-problem>h2').allTextContents())!==JSON.stringify(['Client maintenance','Building a capability']))issues.push({implementation:'both design problems must precede MCP'});
    if(JSON.stringify(await page.locator('.p2-search-decisions li').allTextContents())!==JSON.stringify(['Explore a broad request','Identify facets: budget, features','Break into smaller queries']))issues.push({guidance:'search capability decisions missing'});
    if(await page.locator('.p2-search-operation code').textContent()!=='search_products(query)')issues.push({code:'query-only interface differs'});
    if(!await page.locator('#part2-mcp .p2-definition').textContent().then(t=>t.includes('standard protocol')&&t.includes('discover and call tools')))issues.push({definition:'MCP definition missing'});
    const snippets=JSON.parse(fs.readFileSync(path.join(root,'content/snippets.json'),'utf8'));
    for(const [key,value] of Object.entries(snippets)){
      const displayed=page.locator(`.content code[data-snippet="${key}"]`);
      if(await displayed.count()&&await displayed.textContent()!==value.text)issues.push({code:'displayed source differs: '+key});
    }
    if(await page.locator('.content code[data-snippet]').count()!==3)issues.push({code:'three core code excerpts expected'});
    if(await page.locator('.content .syn-keyword').count()<5||await page.locator('.content .syn-string').count()<4)issues.push({code:'syntax highlighting missing'});
    await page.setViewportSize({width:390,height:844});
    await go('part2-mcp-python');
    const scrollingCode=page.locator('#part2-mcp-python pre');
    await scrollingCode.focus();
    await page.keyboard.press('ArrowRight');
    try {await page.waitForFunction(()=>document.querySelector('#part2-mcp-python pre').scrollLeft>0,null,{timeout:2500});}
    catch {issues.push({code:'phone ArrowRight did not scroll code'});}
    if(await page.locator('html').getAttribute('data-slide')!=='part2-mcp-python')issues.push({code:'ArrowRight navigated while code was focused'});
    if(!await page.locator('#part2-mcp-python .p2-code-scroll-hint').isVisible())issues.push({code:'phone scroll cue missing'});
    if(await page.locator('#part2-adk .p2-adk-code').count()!==1||await page.locator('#part2-skill-mcp .p2-adk-code').count())issues.push({adk:'code must have its own slide'});
    await page.setViewportSize({width:1268,height:889});
    await go('part2-adk');
    if(await page.locator('#part2-adk pre').evaluate(e=>parseFloat(getComputedStyle(e).fontSize))<24)issues.push({adk:'desktop code too small'});
    const clientText=await page.locator('code[data-snippet="mcp-client"]').textContent();
    if(!clientText.includes('print([tool.name for tool in available.tools])')||clientText.includes('async with')||clientText.includes('initialize()'))issues.push({client:'discovery should be used and setup kept in Notes'});
    if(await page.locator('#part2-mcp-python figcaption>span').first().textContent()!=='Inside an initialized MCP session')issues.push({client:'initialized-session context missing'});
    const preserved=JSON.parse(fs.readFileSync(path.join(root,'content/review-baseline.json'),'utf8'));
    const source=fs.readFileSync(path.join(root,'content/slides.html'),'utf8');
    const liked=source.match(/<figure class="p2-combined-map".*?<\/figure>/s)[0];
    report.combined_diagram_source_preserved=sha(liked)===preserved.combined_diagram_sha256;
    if(!report.combined_diagram_source_preserved)issues.push({preservation:'liked combined diagram source changed'});
    report.unchanged_sections=[];
    for(const [id,expected] of Object.entries(preserved.sections)){
      const pattern=new RegExp('<section\\b[^>]*id="'+id+'".*?<\\/section>','s');
      if(sha(source.match(pattern)[0])!==expected)issues.push({preservation:'approved section changed: '+id});
      else report.unchanged_sections.push(id);
    }
    for(const [name,expected] of Object.entries(preserved.code_sources)){
      if(sha(fs.readFileSync(path.join(root,name)))!==expected)issues.push({preservation:'approved code source changed: '+name});
    }
    await page.setViewportSize({width:1268,height:889});
    await page.selectOption('#theme','storybook');
    await go('part2-skill-mcp');
    await page.locator('#part2-skill-mcp').screenshot({path:path.join(out,'liked-slide-after.png')});
    await page.emulateMedia({colorScheme:'dark'});
    await page.selectOption('#theme','system');
    await page.waitForFunction(()=>document.documentElement.dataset.theme==='dark');
    if(await page.locator('html').getAttribute('data-theme')!=='dark')issues.push({theme:'system dark failed'});
    await page.emulateMedia({colorScheme:'light'});
    await page.waitForFunction(()=>document.documentElement.dataset.theme==='light');
    if(await page.locator('html').getAttribute('data-theme')!=='light')issues.push({theme:'system light failed'});
    await page.emulateMedia({media:'print'});
    if(await page.locator('.slide:visible').count()!==ids.length)issues.push({print:'hidden slides not printed'});
    report.interactions=['keyboard navigation','slide chooser','notes on all slides','exact selectable highlighted source excerpts','focusable horizontally scrollable phone code','divider with approved-style robot','both design problems before MCP','visible MCP definition','initialized-session excerpt displays discovered tool names','concrete Skill file','ADK code on its own slide at 24px','approved seven-section and code-source hashes match','system appearance','print all slides'];
    report.ok=!issues.length&&!errors.length&&!network.length;
  } finally {await browser.close();}
  fs.writeFileSync(path.join(root,'verification.json'),JSON.stringify(report,null,2)+'\n');
  console.log(JSON.stringify({ok:report.ok,frames:report.frames,checks:report.checks,issues,errors,network,screenshots:report.screenshots.length}));
  if(!report.ok)process.exitCode=1;
})().catch(e=>{console.error(e.message);process.exitCode=1;});
