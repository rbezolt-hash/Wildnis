const {JSDOM,VirtualConsole}=require('jsdom');const fs=require('fs');
const dom=new JSDOM(fs.readFileSync(require('path').join(__dirname,'..','src','index.html'),'utf8'),{runScripts:'dangerously',pretendToBeVisual:true,virtualConsole:new VirtualConsole(),url:'https://x.test/'});const R=dom.window.REVIER;const S=R.SAVE;
for(const b of Object.keys(R.DECKS))S.unl[b]=1;for(const b of Object.keys(R.DECKS))for(const[k,n]of Object.entries(R.DECKS[b].c))S.coll[k]=Math.max(S.coll[k]||0,n);
for(let i=0;i<25;i++)R.rollPack();
for(const st of ['bal','atk','def','swarm']){const dk={name:'t',auto:true,style:st,cards:{},lead:'wald'};R.autoFill(dk);const ids=Object.entries(dk.cards);let n=0,ev=0,cost=0,atk=0,hp=0,t=0;const evs=[];for(const[id,c]of ids){const d=R.C[id];n+=c;cost+=d.cost*c;if(d.type==='ereignis'){ev+=c;evs.push(d.name)}else{atk+=(d.atk||0)*c;hp+=d.hp*c;t+=c}}
 console.log(st,'n',n,'ev',ev,'avgCost',(cost/n).toFixed(2),'atk/hp',(atk/t).toFixed(1),(hp/t).toFixed(1),'lead',dk.lead,'|',evs.join(', '))}
process.exit(0)
