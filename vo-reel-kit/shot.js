const { chromium } = require('playwright');
(async()=>{
  const ts=process.argv.slice(2).map(Number);
  const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
  const errs=[]; p.on('pageerror',e=>errs.push(e.message)); p.on('console',m=>{if(m.type()==='error')errs.push(m.text())});
  await p.goto('file://'+__dirname+'/reel.html'); await p.evaluate(()=>document.fonts.ready);
  console.log('DUR',await p.evaluate(()=>window.DUR));
  for(const t of ts){await p.evaluate(t=>render(t),t); await p.screenshot({path:`${process.env.OUT}/t${t.toFixed(2)}.png`});}
  console.log(errs.join('\n')||'no errors'); await b.close();
})();
