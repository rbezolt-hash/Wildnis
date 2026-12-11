// Spielt jede Karte (alle Stufen) einmal aus, mit Ziel falls nötig, lässt Tiere sterben, prüft auf Fehler und kaputte Werte.
const {JSDOM,VirtualConsole}=require('jsdom');const fs=require('fs');
const html=fs.readFileSync(require('path').join(__dirname,'..','src','index.html'),'utf8');
const vc=new VirtualConsole();const errs=[];vc.on('jsdomError',e=>{if(!/getContext|Not implemented/.test(e.message))errs.push(e.message)});
const dom=new JSDOM(html,{runScripts:'dangerously',pretendToBeVisual:true,virtualConsole:vc});const w=dom.window;w.console.error=(...a)=>errs.push(a.map(String).join(' '));
const R=w.REVIER;R.setSpeed(0);const T=R._t;
const sleep=ms=>new Promise(r=>setTimeout(r,ms));
async function fresh(){const L=R.LEAD.wald,F=R.LEAD.savanne;
 R.startBattle({mode:'free',auto:true,me:{name:'A',emo:'x',bio:'wald',pow:L.pow,deck:R.expand(R.DECKS.wald.c),diff:'normal'},op:{name:'B',emo:'y',bio:'savanne',pow:F.pow,hp:30,diff:'normal',deck:R.expand(R.DECKS.savanne.c)}});
 for(let i=0;i<400&&!(R.G&&R.G.cur===0&&!R.G.busy);i++)await sleep(5);
 const G=R.G;G.p[0].ai=false;G.p[1].ai=false;return G}
const bad=[],noeff=[];
function sane(G,id,ph){for(const p of G.p){if(!Number.isFinite(p.hp))bad.push([id,ph,'hero hp '+p.hp]);if(p.board.length>6)bad.push([id,ph,'board>6']);
 for(const m of p.board){if(!Number.isFinite(m.hp)||!Number.isFinite(m.atk)||!Number.isFinite(m.maxHp))bad.push([id,ph,'minion '+m.id+' '+m.atk+'/'+m.hp]);if(!R.C[m.id])bad.push([id,ph,'unknown minion '+m.id])}
 for(const c of p.hand)if(!R.C[c.id])bad.push([id,ph,'unknown hand '+c.id]);}}
(async()=>{let G=await fresh();const ids=Object.keys(R.C).filter(id=>!R.C[id].tok);let n=0,targets=0;
 for(const id of ids){
  if(n%40===0)G=await fresh();n++;
  G.over=false;G.busy=false;G.cur=0;const [me,op]=G.p;me.hp=30;op.hp=30;me.board=[];op.board=[];
  ['w_wolf','a_walross','o_qualle'].forEach(x=>T.summon(op,x));['w_igel','s_zebra'].forEach(x=>T.summon(me,x));
  me.board.forEach(m=>m.fresh=false);me.food=10;me.maxFood=10;const c={uid:900000+n,id};me.hand=[c];
  const d=R.C[id];const spec=R.needTarget(d);let t=null;
  if(spec){const vt=R.validTargets(me,spec);if(vt.length){t=vt[0];targets++}else if(d.type==='ereignis'){continue}}
  const snap=()=>JSON.stringify(G.p.map(p=>({hp:p.hp,ar:p.armor,h:p.hand.filter(x=>x.uid!==c.uid).length,dk:p.deck.length,b:p.board.filter(m=>m.uid!==-1).map(m=>[m.id,m.atk,m.hp,m.maxHp,m.shield,m.stealth,m.frozen,[...m.kw].sort().join()])})));
  const s0=snap();const e0=errs.length;
  try{await T.playCard(me,c,t);await T.settle()}catch(e){bad.push([id,'play',String(e)])}
  sane(G,id,'play');
  {const after=JSON.parse(snap()),before=JSON.parse(s0);const strip=x=>{x[0].b=x[0].b.filter(b=>!(b[0]===id));return JSON.stringify(x)};const hasFx=d.type==='ereignis'||(d.bc)||(d.txt&&/Auftauchen/.test(d.txt));if(hasFx&&strip(after)===strip(before))noeff.push(id)}
  // Tod auslösen
  const mine=me.board.filter(m=>m.id===id);for(const m of mine){try{T.dmg(m,99);await T.settle()}catch(e){bad.push([id,'death',String(e)])}}
  sane(G,id,'death');
  if(errs.length>e0)bad.push([id,'console',errs.slice(e0).join(' | ').slice(0,200)]);
 }
 console.log(JSON.stringify({cards:ids.length,tested:n,withTarget:targets,bad:bad.slice(0,40),nbad:bad.length,noeff}));process.exit(0)})();
