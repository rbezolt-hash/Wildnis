const {JSDOM,VirtualConsole}=require('jsdom');const fs=require('fs');
const dom=new JSDOM(fs.readFileSync(process.env.F||require('path').join(__dirname,'..','src','index.html'),'utf8'),{runScripts:'dangerously',pretendToBeVisual:true,virtualConsole:new VirtualConsole()});const w=dom.window;
const R=w.REVIER;R.setSpeed(0);const pairs=process.argv[2].split(',').map(x=>x.split(':'));const N=+process.argv[3]||10;const out=process.argv[4];
async function run(a,b){const La=R.LEAD[R.DECKS[a].lead],Lb=R.LEAD[R.DECKS[b].lead];
 R.startBattle({mode:'free',auto:true,me:{name:La.name,emo:La.emo,bio:La.bio,pow:La.pow,deck:R.expand(R.DECKS[a].c),ai:true,diff:'normal'},op:{name:Lb.name,emo:Lb.emo,bio:Lb.bio,pow:Lb.pow,hp:30,diff:'normal',deck:R.expand(R.DECKS[b].c)}});
 const t0=Date.now();while(!(R.G&&R.G.over)){await new Promise(r=>setTimeout(r,2));if(Date.now()-t0>40000)return null}const G=R.G;const res=G.p[1].hp<=0&&G.p[0].hp>0;await new Promise(r=>setTimeout(r,5));for(const id of ['#ov-end','#ov-msg','#ov-pack'])w.document.querySelector(id).classList.remove('on');return{res,turns:G.gturn}}
(async()=>{const res={};for(const [A,B] of pairs){let wa=0,n=0,tt=0;for(let i=0;i<N;i++){const swap=i%2;const r=await run(swap?B:A,swap?A:B);if(!r)continue;n++;tt+=r.turns;const aWon=swap?!r.res:r.res;if(aWon)wa++}
 res[A+':'+B]={wa,n,avgTurns:+(tt/Math.max(1,n)).toFixed(1)};fs.writeFileSync(out,JSON.stringify(res))}process.exit(0)})();
