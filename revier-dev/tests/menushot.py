import asyncio,sys
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox'])
    errs=[]
    for name,vp in [('phone',{'width':390,'height':844}),('ipad',{'width':1024,'height':768}),('se',{'width':375,'height':667}),('land',{'width':844,'height':390})]:
      pg=await b.new_page(viewport=vp,device_scale_factor=2)
      pg.on('pageerror',lambda e:errs.append(str(e)))
      await pg.goto('http://localhost:8765/');await pg.wait_for_timeout(1500)
      await pg.evaluate("REVIER.SAVE.story=5;REVIER.SAVE.tutDone=true;REVIER.SAVE.amber=240;REVIER.renderTitle()")
      await pg.screenshot(path=f'/tmp/menu_{name}.png')
      await pg.close()
    print('errors',errs)
    await b.close()
asyncio.run(main())
