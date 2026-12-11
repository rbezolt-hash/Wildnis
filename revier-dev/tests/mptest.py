import asyncio,json
from playwright.async_api import async_playwright
BOT="""var R=REVIER;{const {canPlay,needTarget,validTargets,keyOf,attackTargets,canAttack,doAct,C}=R;window.__acts=0;setInterval(()=>{try{const G=R.G;if(!G||G.over||G.cur!==0||G.busy||!G.cfg||G.cfg.mode!=='net')return;const me=G.p[0];
 for(const c of me.hand){if(!canPlay(me,c))continue;const dd=C[c.id];const s=needTarget(dd);let t=null;if(s){const v=validTargets(me,s,dd.type==='ereignis'?dd.fx.tf:null);if(!v.length){if(dd.type==='ereignis'&&dd.fx.t)continue}else t=keyOf(v[0])}window.__acts++;return doAct({type:'play',uid:c.uid,t})}
 for(const m of me.board){if(canAttack(m)){const ts=attackTargets(m);if(!ts.length)continue;const t=ts.find(x=>x.isHero)||ts[0];window.__acts++;return doAct({type:'atk',a:m.uid,t:keyOf(t)})}}
 window.__acts++;doAct({type:'end'})}catch(e){console.error('BOT '+e)}},150)}
window.__st=()=>{const G=R.G,NET=R.NET;return G?{h:[G.p[0].hp,G.p[1].hp],b:[G.p[0].board.map(m=>m.uid+':'+m.hp),G.p[1].board.map(m=>m.uid+':'+m.hp)],cur:G.cur,busy:G.busy,over:G.over,proc:NET.proc,q:NET.q.length,qrun:NET.qrun,t:G.gturn}:null};"""
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox'])
    ctx=await b.new_context(viewport={'width':390,'height':844})
    A=await ctx.new_page();B=await ctx.new_page()
    errs=[]
    for n,pg in (('A',A),('B',B)):
      pg.on('pageerror',lambda e,n=n:errs.append(n+': '+str(e)))
      pg.on('console',lambda m,n=n:errs.append(n+' console: '+m.text) if m.type=='error' else None)
      await pg.goto('http://localhost:8765/index.html#mptest');await pg.wait_for_timeout(600)
      await pg.evaluate("REVIER.setSpeed(0.25)")
      await pg.click('[data-go="modes"]');await pg.click('[data-mode="net"]');await pg.wait_for_timeout(200)
    await B.click('[data-nd="arktis"]') if await B.query_selector('[data-nd="arktis"]:not(.off)') else None
    await A.click('#netHost');await A.wait_for_timeout(300)
    code=(await A.inner_text('.netcode')).strip();print('code',code)
    await A.screenshot(path='/tmp/mp_lobby.png')
    await B.fill('#netCode',code);await B.click('#netJoin')
    await A.wait_for_timeout(2500)
    await A.screenshot(path='/tmp/mp_A0.png');await B.screenshot(path='/tmp/mp_B0.png')
    print('host sees guest deck:',await A.evaluate("REVIER.G.p[1].bio+' '+REVIER.G.p[1].name+' tiers:'+REVIER.G.p[1].deck.concat(REVIER.G.p[1].hand).some(c=>c.id.includes('@'))"), 'tiles',await B.evaluate("document.querySelectorAll('#netDecks .tile').length"))
    for pg in (A,B): await pg.add_script_tag(content=BOT)
    mism=0;checks=0
    for i in range(400):
      await A.wait_for_timeout(500)
      sa=await A.evaluate("window.__st()")
      sb=await B.evaluate("window.__st()")
      if i==12:
        await A.screenshot(path='/tmp/mp_A1.png');await B.screenshot(path='/tmp/mp_B1.png')
      if sa and sb and not sb['qrun'] and sb['q']==0 and not sa['proc']:
        checks+=1
        ok=sa['h']==sb['h'][::-1] and sa['b']==sb['b'][::-1] and sa['t']==sb['t']
        if not ok: mism+=1
      if sa and sa['over'] and sb and sb['over']: break
    await A.wait_for_timeout(1500)
    ea=await A.inner_text('#endBody') ;eb=await B.inner_text('#endBody')
    await A.screenshot(path='/tmp/mp_Aend.png');await B.screenshot(path='/tmp/mp_Bend.png')
    acts=[await A.evaluate('window.__acts'),await B.evaluate('window.__acts')]
    print(json.dumps({'last':[sa,sb],'checks':checks,'mism':mism,'acts':acts,'endA':ea[:60],'endB':eb[:60],'errs':[e for e in errs if '404' not in e][:10]},ensure_ascii=False))
    await b.close()
asyncio.run(main())
