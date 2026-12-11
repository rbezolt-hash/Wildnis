const {JSDOM,VirtualConsole}=require('jsdom');const fs=require('fs');
const dom=new JSDOM(fs.readFileSync(require('path').join(__dirname,'..','src','index.html'),'utf8'),{runScripts:'dangerously',pretendToBeVisual:true,virtualConsole:new VirtualConsole(),url:'https://x.test/'});const w=dom.window;const R=w.REVIER;const S=R.SAVE;R.setSpeed(0);
for(const b of Object.keys(R.DECKS))S.unl[b]=1;for(const b of Object.keys(R.DECKS))for(const[k,n]of Object.entries(R.DECKS[b].c))S.coll[k]=Math.max(S.coll[k]||0,n);
const st=process.argv[2],N=+process.argv[3];const dk=S.decks[0];dk.auto=true;dk.style=st;R.autoFill(dk);S.dk=0;
(async()=>{let win=0,n=0;for(let i=0;i<N;i++){const mine=R.buildMine('custom0');mine.ai=true;mine.diff='normal';const ob=['savanne','ozean','arktis','wueste'][i%4];const F=R.LEAD[ob];
 R.startBattle({mode:'free',auto:true,me:mine,op:{name:F.name,emo:F.emo,bio:F.bio,pow:F.pow,hp:30,diff:'normal',deck:R.expand(R.DECKS[ob].c)}});
 const t0=Date.now();while(!(R.G&&R.G.over)){await new Promise(r=>setTimeout(r,2));if(Date.now()-t0>45000)break}if(!R.G.over)continue;n++;if(R.G.p[1].hp<=0&&R.G.p[0].hp>0)win++;
 await new Promise(r=>setTimeout(r,5));for(const id of ['#ov-end','#ov-msg','#ov-pack'])w.document.querySelector(id).classList.remove('on')}
 console.log(st,win+'/'+n);process.exit(0)})();
