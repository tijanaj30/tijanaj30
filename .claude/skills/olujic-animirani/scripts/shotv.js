const {chromium}=require('playwright');
(async()=>{const b=await chromium.launch();const p=await b.newPage({viewport:{width:1080,height:1920}});
 p.on('pageerror',e=>console.log('ERR',e.message));
 const v=process.argv[2];await p.goto('file://'+__dirname+'/comp.html?v='+v);await p.evaluate(()=>document.fonts.ready);await p.waitForTimeout(800);
 const ts=process.argv.slice(3).map(Number);
 for(const t of ts){await p.evaluate(t=>renderV(t),t);await p.waitForTimeout(60);await p.screenshot({path:`shots/${v}_${t}.jpg`,type:'jpeg',quality:80});}
 await b.close();})();
