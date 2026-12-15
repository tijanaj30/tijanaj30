const {chromium}=require('playwright');
const FPS=30, DUR=63.0, W=4, NF=Math.round(DUR*FPS);
(async()=>{const b=await chromium.launch();require('fs').mkdirSync('frames',{recursive:true});
 await Promise.all([...Array(W).keys()].map(async w=>{const p=await b.newPage({viewport:{width:1080,height:1920}});
  p.on('pageerror',e=>console.log('ERR',e.message));
  await p.goto('file://'+__dirname+'/anim.html');await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(400);
  for(let f=w;f<NF;f+=W){await p.evaluate(t=>render(t),f/FPS);await p.screenshot({path:`frames/f${String(f).padStart(5,'0')}.jpg`,type:'jpeg',quality:92});}
 }));await b.close();console.log('done',NF)})();
