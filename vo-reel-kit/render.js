const { chromium } = require('playwright');
const { spawn } = require('child_process');
const FPS=30;
(async()=>{
  const [w,nw]=process.argv.slice(2).map(Number);
  const b=await chromium.launch(); const p=await b.newPage({viewport:{width:1080,height:1920},deviceScaleFactor:1});
  await p.goto('file://'+__dirname+'/reel.html'); await p.evaluate(()=>document.fonts.ready);
  const DUR=await p.evaluate(()=>window.DUR); const N=Math.round(DUR*FPS);
  const a=Math.floor(N*w/nw), z=Math.floor(N*(w+1)/nw);
  const ff=spawn('ffmpeg',['-y','-v','error','-f','image2pipe','-framerate',String(FPS),'-c:v','png','-i','-','-c:v','libx264','-preset','slow','-crf','12','-pix_fmt','yuv444p',`seg${w}.mkv`],{stdio:['pipe','inherit','inherit']});
  for(let f=a;f<z;f++){
    await p.evaluate(t=>render(t),f/FPS);
    const buf=await p.screenshot({type:'png'});
    if(!ff.stdin.write(buf)) await new Promise(r=>ff.stdin.once('drain',r));
    if((f-a)%100===0) console.log(`w${w} ${f-a}/${z-a}`);
  }
  ff.stdin.end(); await new Promise(r=>ff.on('close',r)); await b.close(); console.log(`w${w} done ${a}-${z}`);
})();
