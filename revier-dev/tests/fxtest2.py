import asyncio
from playwright.async_api import async_playwright
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox'])
    pg=await b.new_page(viewport={'width':390,'height':844},device_scale_factor=2)
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)));pg.on('console',lambda m:m.type=='error' and errs.append(m.text))
    await pg.goto('http://localhost:8765/');await pg.wait_for_timeout(600)
    await pg.evaluate("REVIER.SAVE.fast=false")
    await pg.evaluate("""()=>{const R=REVIER;R.setSpeed(0);const L=R.LEAD.gebirge,F=R.LEAD.savanne;
      R.startBattle({mode:'free',auto:true,me:{name:L.name,emo:L.emo,img:L.img,bio:L.bio,pow:L.pow,deck:R.expand(R.DECKS.gebirge.c),ai:true,diff:'normal'},op:{name:F.name,emo:F.emo,img:F.img,bio:F.bio,pow:F.pow,hp:30,diff:'normal',deck:R.expand(R.DECKS.savanne.c)}});
      const iv=setInterval(()=>{const G=R.G;if(G&&G.gturn>=4&&G.cur===1){G.p[0].ai=false;clearInterval(iv)}},1)}""")
    await pg.wait_for_timeout(2500);await pg.evaluate("REVIER.setSpeed(1)");await pg.wait_for_timeout(4000)
    await pg.evaluate("""()=>{const G=REVIER.G;G.p[0].food=10;G.p[0].hand.unshift({uid:9002,id:'e_lawine@4'},{uid:9003,id:'g_luchs@3'},{uid:9004,id:'g_gams@2'},{uid:9005,id:'e_felssturz'});REVIER.render()}""")
    tk=await pg.evaluate("REVIER.validTargets(REVIER.G.p[0],'minion').filter(m=>m.owner===1).map(REVIER.keyOf)")
    print('targets',tk)
    await pg.evaluate("t=>{const G=REVIER.G;const all=[...G.p[1].board,...G.p[0].board];window.__t=all.find(m=>REVIER.keyOf(m)===t[0])||null}",tk)
    await pg.evaluate("void(window.__p=REVIER.doAct({type:'play',uid:9005,t:window.__t?REVIER.keyOf(window.__t):null}))")
    await pg.wait_for_timeout(500);await pg.screenshot(path='/tmp/fx_ev.png')
    await pg.wait_for_timeout(2500)
    await pg.evaluate("REVIER.G.p[0].food=10;void(window.__p=REVIER.doAct({type:'play',uid:9003}))")
    for i,t in enumerate([250,250,300]):
        await pg.wait_for_timeout(t);await pg.screenshot(path=f'/tmp/fx_epic{i}.png')
    await pg.wait_for_timeout(1500)
    await pg.evaluate("REVIER.G.p[0].food=10;void(window.__p=REVIER.doAct({type:'play',uid:9004}))")
    await pg.wait_for_timeout(450);await pg.screenshot(path='/tmp/fx_rare.png')
    await pg.wait_for_timeout(1500)
    # enemy legendary + enemy event via AI: give enemy cards
    await pg.evaluate("""()=>{const G=REVIER.G;G.p[1].hand=[{uid:9101,id:'s_loewe@4'},{uid:9102,id:'e_hitze'}];G.p[1].deck=G.p[1].deck.slice(0,5);window.__fi=setInterval(()=>{if(G.cur===1)G.p[1].food=10},5)}""")
    hand=await pg.evaluate("REVIER.G.p[0].hand.map(c=>c.id)");print(hand)
    await pg.evaluate("()=>{REVIER.doAct({type:'end'})}")
    shots=0
    for i in range(30):
        await pg.wait_for_timeout(250)
        on=await pg.evaluate("[document.querySelector('#ov-show').className,!!document.querySelector('#ov-show .evs'),!!document.querySelector('#ov-show .legi')]")
        if on[1] or on[2]:
            await pg.screenshot(path=f'/tmp/fx_en{shots}.png');shots+=1
            await pg.wait_for_timeout(600)
    print(await pg.evaluate("({cur:REVIER.G.cur,gt:REVIER.G.gturn,eh:REVIER.G.p[1].hand.map(c=>c.id),eb:REVIER.G.p[1].board.map(m=>m.id),busy:REVIER.G.busy})"))
    print('enemy shots',shots,'errors',errs)
    await b.close()
asyncio.run(main())
