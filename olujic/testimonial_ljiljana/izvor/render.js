const {chromium}=require('playwright');
const out=process.argv[2],DUR=+process.argv[3],FPS=30,W=4,NF=Math.round(DUR*FPS);
(async()=>{const b=await chromium.launch();const fs=require('fs');fs.rmSync(out,{recursive:true,force:true});fs.mkdirSync(out,{recursive:true});
 await Promise.all([...Array(W).keys()].map(async w=>{const p=await b.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto('file://'+__dirname+'/overlay.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(500);
  for(let f=w;f<NF;f+=W){await p.evaluate(t=>render(t),f/FPS);await p.screenshot({path:`${out}/f${String(f).padStart(5,'0')}.png`,omitBackground:true});}
 }));await b.close();console.log('done',NF)})();
