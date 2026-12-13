import asyncio, sys
from playwright.async_api import async_playwright
JOBS=[(n,'prism') for n in ['xt26k','neofit','xs60k','xpod','sonik','xt40k']]
P={'thickness':.15,'depth':0,'ior':1.62,'roughness':0,'envMapIntensity':2.2,'transmission':1,'rim':.45,'logo':1,'keep':.72,'clearcoat':1,'emboss':.2,'micro':0,'sparkle':.55,'film':1,'iridescence':.55,'dispersion':11}
if len(sys.argv)>1: JOBS=[j for j in JOBS if j[0] in sys.argv[1:]]
async def main():
  async with async_playwright() as pw:
    b=await pw.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-sandbox'])
    for name,mat in JOBS:
      ctx=await b.new_context(viewport={'width':1600,'height':1200},accept_downloads=True);pg=await ctx.new_page()
      pg.on('pageerror',lambda e:print('ERR',e,flush=True))
      await pg.goto('http://127.0.0.1:8766/index.html');await pg.wait_for_timeout(2500)
      await pg.click('#objTab');await pg.wait_for_timeout(1200)
      for k in ['front','side','top','bottom','back']:
        await pg.set_input_files('#objIn-'+k,f'in_{name}/{k}.png');await pg.wait_for_timeout(2000)
      await pg.wait_for_function("!document.getElementById('objBuild').disabled",timeout=120000)
      await pg.click('#objBuild');await pg.wait_for_timeout(2000)
      await pg.wait_for_function("document.getElementById('objBusy').hidden",timeout=900000)
      await pg.evaluate("([v])=>{const e=document.getElementById('objMat');e.value=v;e.dispatchEvent(new Event('change'))}",[mat]);await pg.wait_for_timeout(2000)
      await pg.evaluate("(P)=>{for(const [k,v] of Object.entries(P)){const e=document.getElementById('objR-'+k);if(!e)continue;e.value=v;e.dispatchEvent(new Event('input'));e.dispatchEvent(new Event('change'))}}",P);await pg.wait_for_timeout(1500)
      print(await pg.evaluate("(()=>{const o={};for(const e of document.querySelectorAll('#objRanges input'))o[e.id]=e.value;return o})()"),flush=True)
      async with pg.expect_download(timeout=600000) as dl:
        await pg.click('#expGLB')
      d=await dl.value;await d.save_as(f'glb_v3/{name}.glb')
      # preview shot
      await pg.screenshot(path=f'glb_v3/{name}_ui.png')
      print('ok',name,mat,flush=True);await ctx.close()
    await b.close()
asyncio.run(main())
