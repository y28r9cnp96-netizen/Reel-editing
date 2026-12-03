// usage: node shot_poster.js <ex> out.png   (ex = plank | row | any new key added to DATA in poster-template.html)
const { chromium } = require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
await p.goto('file://'+__dirname+'/poster-template.html?ex='+process.argv[2]);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(200);
await p.screenshot({path:process.argv[3]});await b.close();})();
