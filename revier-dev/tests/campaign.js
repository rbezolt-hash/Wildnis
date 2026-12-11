// Story-Kampagne simulieren: Spieler-Deck = Auto-Deck aus dem, was man bis dahin hätte (Startdeck + Belohnungen + 2 Pakete je Kapitel).
const {JSDOM,VirtualConsole}=require('jsdom');const fs=require('fs');
const dom=new JSDOM(fs.readFileSync(process.env.F||require('path').join(__dirname,'..','src','index.html'),'utf8'),{runScripts:'dangerously',pretendToBeVisual:true,virtualConsole:new VirtualConsole(),url:'https://x.test/'});const w=dom.window;
const R=w.REVIER;R.setSpeed(0);const [from,to,N,out]=[+process.argv[2],+process.argv[3],+process.argv[4]||10,process.argv[5]];
const S=R.SAVE,CH=R.CH;
function reward(ch){S.story=Math.max(S.story,ch.n);if(ch.reward&&!S.unl[ch.reward]){S.unl[ch.reward]=1;for(const[k,n]of Object.entries(R.DECKS[ch.reward].c))S.coll[k]=Math.max(S.coll[k]||0,n)}R.rollPack();R.rollPack();if(ch.n===CH.length)R.rollPack()}
function myDeck(){const dk=S.decks[0];dk.auto=true;R.autoFill(dk);return R.buildMine('custom0')}
async function game(ch){const mine=myDeck();const f=ch.foe;const op={name:f.name,emo:f.emo,bio:f.bio,pow:f.power,hp:f.hp,diff:f.diff,rule:f.rule,deck:R.expand(typeof f.deck==='string'?R.DECKS[f.deck].c:f.deck)};
 mine.ai=true;mine.diff=process.env.PD||'normal';R.startBattle({mode:'free',auto:true,me:mine,op});
 const t0=Date.now();while(!(R.G&&R.G.over)){await new Promise(r=>setTimeout(r,2));if(Date.now()-t0>45000)return null}const G=R.G;const res=G.p[1].hp<=0&&G.p[0].hp>0;
 await new Promise(r=>setTimeout(r,5));for(const id of ['#ov-end','#ov-msg','#ov-pack'])w.document.querySelector(id).classList.remove('on');return{res,turns:G.gturn,hp:G.p[0].hp}}
(async()=>{const res={};
 for(let k=2;k<from;k++)reward(CH[k-1]);
 for(let k=from;k<=to;k++){const ch=CH[k-1];let wn=0,n=0,tt=0;
  for(let i=0;i<N;i++){const r=await game(ch);if(!r)continue;n++;tt+=r.turns;if(r.res)wn++}
  const dk=S.decks[0];res[k]={foe:ch.foe.name,win:wn,n,turns:+(tt/Math.max(1,n)).toFixed(1),lead:dk.lead,deckRar:+(Object.entries(dk.cards).reduce((a,[id,c])=>a+R.C[id].rar*c,0)/20).toFixed(2)};
  fs.writeFileSync(out,JSON.stringify(res));reward(ch)}
 process.exit(0)})();
