// usage: node shot_cover.js "<query string without ?>" out.png   e.g. node shot_cover.js "v=light&h1=..&h2=.." cover_light.png
const { chromium } = require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
await p.goto('file://'+__dirname+'/cover-template.html?'+process.argv[2]);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);
await p.screenshot({path:process.argv[3]});await b.close();})();
