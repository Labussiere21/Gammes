/* notes-manche.js — entraîneur des notes du manche : trouver, nommer, jouer au micro.
 * Progrès gardés par position dans localStorage (sb_notes_map_<instrument>). */
(function(){
'use strict';
const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));
const EN=document.documentElement.lang==='en', T=(fr,en)=>EN?en:fr;
const store={get(k,d){try{const v=localStorage.getItem(k);return v?JSON.parse(v):d;}catch(e){return d;}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v));}catch(e){}}};
const TUN={bass4:[28,33,38,43],bass5:[23,28,33,38,43],guitar:[40,45,50,55,59,64]};
const L_EN=['C','D','E','F','G','A','B'], L_FR=['Do','Ré','Mi','Fa','Sol','La','Si'], NAT=[0,2,4,5,7,9,11];
const solf=()=>{try{return (localStorage.getItem('sbnot')||'en')==='fr';}catch(e){return false;}};
function names(pc){const L=solf()?L_FR:L_EN,i=NAT.indexOf(pc);return i>=0?[L[i]]:[L[NAT.indexOf(pc-1)]+'♯',L[NAT.indexOf(pc+1)]+'♭'];}
const label=pc=>names(pc).join(' / ');
let inst='bass', st={mode:'find',range:5,acc:'nat',timer:0,five:4}, strings=null;
let run=false,q=null,t0=0,ok=0,ko=0,streak=0,times=[],left=0,tick=null,later=null,neck=null;
const setup=()=>inst==='guitar'?'guitar':'bass'+st.five, open=()=>TUN[setup()], bestKey=()=>'sb_notes_best_'+(setup()==='bass4'?'bass':setup());
const mapKey=()=>'sb_notes_map_'+setup();
const strName=s=>{const o=open(),n=names(o[s]%12)[0];return inst==='guitar'&&s===5?n+T(' aigu',' (high)'):inst==='guitar'&&s===0?n+T(' grave',' (low)'):n;};
let map={};   // "corde:case" -> [maîtrise 0..1, essais]
const lvl=(s,f)=>{const m=map[s+':'+f];return !m?0:m[0]>=0.75&&m[1]>=2?3:m[0]>=0.4?2:1;};

/* ---------- son ---------- */
let ac=null;
function ctx(){const A=window.AudioContext||window.webkitAudioContext;if(!A)return null;if(!ac)ac=new A();if(ac.state==='suspended')ac.resume();return ac;}
function beep(m){
  const a=ctx();if(!a)return;
  const t=a.currentTime+0.01,o=a.createOscillator(),o2=a.createOscillator(),g=a.createGain(),f=a.createBiquadFilter(),mx=a.createGain(),hz=440*Math.pow(2,(m-69)/12);
  o.type='triangle';o2.type='sawtooth';o.frequency.value=o2.frequency.value=hz;mx.gain.value=0.16;
  f.type='lowpass';f.frequency.setValueAtTime(inst==='bass'?1100:2600,t);f.frequency.exponentialRampToValueAtTime(400,t+0.7);
  g.gain.setValueAtTime(0.0001,t);g.gain.exponentialRampToValueAtTime(0.3,t+0.012);g.gain.exponentialRampToValueAtTime(0.0001,t+0.8);
  o.connect(f);o2.connect(mx);mx.connect(f);f.connect(g);g.connect(a.destination);o.start(t);o2.start(t);o.stop(t+0.85);o2.stop(t+0.85);
}

/* ---------- micro ---------- */
let mic=null,raf=0,last=0,quiet=0,cand=null,candN=0,held=null,low=1,wrongAt=0;
const buf=new Float32Array(8192);
async function micOn(){
  if(mic)return true;
  if(!navigator.mediaDevices||!navigator.mediaDevices.getUserMedia){say('ko',T('Ton navigateur ne donne pas accès au micro.','Your browser does not give access to the microphone.'));return false;}
  try{
    const a=ctx(),stream=await navigator.mediaDevices.getUserMedia({audio:{echoCancellation:false,noiseSuppression:false,autoGainControl:false,channelCount:1}});
    const src=a.createMediaStreamSource(stream),an=a.createAnalyser();an.fftSize=8192;an.smoothingTimeConstant=0;src.connect(an);
    mic={stream,src,an};raf=requestAnimationFrame(listen);return true;
  }catch(e){
    say('ko',e&&e.name==='NotAllowedError'?T('Micro refusé. Autorise-le dans ton navigateur (icône à côté de l’adresse), puis recommence.','Microphone blocked. Allow it in your browser (icon next to the address), then try again.')
      :T('Impossible d’ouvrir le micro. Vérifie qu’il est branché.','Could not open the microphone. Check that it is connected.'));
    return false;
  }
}
function micOff(){cancelAnimationFrame(raf);if(!mic)return;try{mic.src.disconnect();}catch(e){}mic.stream.getTracks().forEach(t=>t.stop());mic=null;$('#h-note').textContent='–';$('#h-lv').style.width='0';}
function listen(ts){
  if(!mic)return;raf=requestAnimationFrame(listen);
  if(ts-last<45)return;last=ts;
  mic.an.getFloatTimeDomainData(buf);
  // niveau mesuré sur la fin du tampon : on repère l'attaque d'une nouvelle note
  let e=0;for(let i=6144;i<8192;i++)e+=buf[i]*buf[i];const rms=Math.sqrt(e/2048);
  $('#h-lv').style.width=Math.min(100,rms*600)+'%';
  if(rms<0.006){held=null;cand=null;candN=0;low=0.006;return;}
  if(rms>low*1.8){held=null;low=rms;}else low=Math.min(low,rms);
  const o=open(),lo=440*Math.pow(2,(o[0]-70)/12),hi=440*Math.pow(2,(o[o.length-1]+st.range-68)/12),sr=ac.sampleRate;
  const r=TunerDSP.yin(buf,sr,lo,Math.max(hi,lo*8));if(!r||r.prob<0.82){candN=0;return;}
  const f=TunerDSP.fixSub(buf,sr,r.freq,lo),m=69+12*Math.log2(f/440),n=Math.round(m);
  if(Math.abs(m-n)>0.4){return;}
  heard(n);
}
/* note stable : trois mesures de suite */
function heard(n){
  const pc=((n%12)+12)%12;
  if(cand===pc)candN++;else{cand=pc;candN=1;}
  if(candN<3)return;
  $('#h-note').textContent=names(pc)[0];
  if(!run||!q||q.done||st.mode!=='play'||held===pc)return;
  if(pc===q.pc){answer(true);return;}
  if(!q.missed){q.missed=true;ko++;streak=0;note(q,false,9);stats();}
  held=pc;say('ko',T(`Là, c’est ${label(pc)}. Cherche encore ${q.shown}.`,`That is ${label(pc)}. Keep looking for ${q.shown}.`));
}

/* ---------- questions ---------- */
function say(c,t){const m=$('#msg');m.className='fb-msg'+(c?' '+c:'');m.textContent=t||'';}
function pool(){
  const out=[],o=open();
  strings.forEach((on,s)=>{if(on)for(let f=0;f<=st.range;f++){const pc=(o[s]+f)%12;if(st.acc==='all'||NAT.includes(pc))out.push({s,f,pc});}});
  return out;
}
/* tirage pondéré : ce qui est raté ou jamais vu revient plus souvent */
function pick(p){
  const c=p.length>2&&q?p.filter(x=>!(x.s===q.s&&x.f===q.f)&&!(st.mode==='play'&&x.pc===q.pc)):p,l=c.length?c:p;
  const w=l.map(x=>{const m=map[x.s+':'+x.f];return m?0.6+3.4*(1-m[0]):2;});
  let r=Math.random()*w.reduce((a,b)=>a+b,0);for(let i=0;i<l.length;i++){r-=w[i];if(r<=0)return l[i];}return l[l.length-1];
}
function next(){
  const p=pool();if(!p.length){stop();say('ko',T('Choisis au moins une corde.','Pick at least one string.'));return;}
  q=Object.assign({},pick(p));t0=performance.now();neck.clear();say('');
  const nm=names(q.pc);q.shown=nm[Math.floor(Math.random()*nm.length)];
  held=candN>=3?cand:null;
  if(st.mode==='name'){$('#prompt').textContent=T('Quelle est cette note ?','What is this note?');neck.dot(q.s,q.f,'','?');$$('#answers button').forEach(b=>b.className='');}
  else{
    const v=st.mode==='play'?T('Joue','Play'):T('Trouve','Find');
    $('#prompt').innerHTML=T(`${v} <b>${q.shown}</b> sur la corde de <b>${strName(q.s)}</b>`,`${v} <b>${q.shown}</b> on the <b>${strName(q.s)}</b> string`);neck.row(q.s);
  }
}
function note(x,good,dt){
  const k=x.s+':'+x.f,m=map[k]||[0.5,0],r=good?(dt<4?1:0.7):0;
  map[k]=[Math.round((m[0]*0.6+r*0.4)*1000)/1000,m[1]+1];store.set(mapKey(),map);
}
function answer(good,s,f){
  if(!run||!q||q.done)return;q.done=true;
  const dt=(performance.now()-t0)/1000;
  if(st.mode!=='play')beep(open()[q.s]+q.f);
  neck.clear();neck.dot(q.s,q.f,'ok',names(q.pc)[0]);
  if(good){
    if(!q.missed){ok++;streak++;times.push(dt);note(q,true,dt);}
    say('ok',T(`Juste. ${label(q.pc)}, corde de ${strName(q.s)}, ${q.f?'case '+q.f:'à vide'}.`,`Correct. ${label(q.pc)}, ${strName(q.s)} string, ${q.f?'fret '+q.f:'open'}.`));
  }else{
    ko++;streak=0;note(q,false,dt);if(s!=null)neck.dot(s,f,'ko',names((open()[s]+f)%12)[0]);
    say('ko',T(`${label(q.pc)} est ${q.f?'case '+q.f:'à vide'} sur la corde de ${strName(q.s)}.`,`${label(q.pc)} is ${q.f?'at fret '+q.f:'the open note'} on the ${strName(q.s)} string.`));
  }
  stats();clearTimeout(later);later=setTimeout(()=>{if(run)next();},good?(st.mode==='play'?900:650):1900);
}
function stats(){
  $('#s-ok').textContent=ok;$('#s-ko').textContent=ko;$('#s-streak').textContent=streak;
  $('#s-time').textContent=times.length?(times.reduce((a,b)=>a+b,0)/times.length).toFixed(1).replace('.',EN?'.':',')+' s':'–';
  $('#s-best').textContent=store.get(bestKey(),0)||'–';
}
function ready(){$('#prompt').textContent=T('Prêt ?','Ready?');}
function stop(done){
  const was=run;run=false;clearInterval(tick);clearTimeout(later);micOff();
  $('#start').textContent=was?T('Recommencer','Start again'):T('Commencer','Start');$('#fbx').classList.remove('ask-cell');$('#tb').hidden=true;$('#heard').hidden=true;
  if(done){
    const b=store.get(bestKey(),0);if(ok>b)store.set(bestKey(),ok);
    $('#prompt').innerHTML=T(`<b>${ok}</b> ${ok>1?'bonnes réponses':'bonne réponse'} en 60 s`,`<b>${ok}</b> correct in 60 s`);
    say(ok>b?'ok':'',ok>b?T('Nouveau record.','New best.'):'');stats();
  }
  drawMap();
}
async function start(){
  if(run){stop();ready();neck.clear();say('');return;}
  if(!pool().length){say('ko',T('Choisis au moins une corde.','Pick at least one string.'));return;}
  if(st.mode==='play'){$('#start').disabled=true;const y=await micOn();$('#start').disabled=false;if(!y)return;}
  ctx();ok=ko=streak=0;times=[];run=true;q=null;stats();
  $('#start').textContent=T('Arrêter','Stop');$('#fbx').classList.toggle('ask-cell',st.mode==='find');$('#heard').hidden=st.mode!=='play';$('#tb').hidden=!st.timer;
  if(st.timer){left=st.timer;$('#tbi').style.width='100%';tick=setInterval(()=>{left--;$('#tbi').style.width=(left/st.timer*100)+'%';if(left<=0)stop(true);},1000);}
  next();
}

/* ---------- affichage ---------- */
function drawNeck(){
  neck=SBNeck.draw($('#fbx'),{tuning:open(),frets:st.range,name:pc=>names(pc)[0],aria:T('Manche','Fretboard'),cell:(s,f)=>{
    if(!run||!q||q.done||st.mode!=='find')return;
    if(s!==q.s){say('',T('Reste sur la corde de ','Stay on the ')+strName(q.s)+T('.',' string.'));return;}
    answer(f===q.f||(open()[s]+f)%12===q.pc,s,f);
  }});
}
function drawMap(){
  const o=open(),n=SBNeck.draw($('#map'),{tuning:o,frets:12,name:pc=>names(pc)[0],names:false,aria:T('Carte des notes apprises','Map of the notes you know')});
  let seen=0,known=0,total=0;const weak=[];
  o.forEach((m,s)=>{for(let f=0;f<=12;f++){const pc=(m+f)%12;if(st.acc!=='all'&&!NAT.includes(pc)&&!map[s+':'+f])continue;
    const l=lvl(s,f);total++;if(l)seen++;if(l===3)known++;if(l===1)weak.push([map[s+':'+f][0],names(pc)[0]+T(' (corde de ',' (')+strName(s)+T(')',' string)')]);n.dot(s,f,'h'+l,names(pc)[0]);}});
  $('#map').scrollLeft=0;weak.sort((a,b)=>a[0]-b[0]);
  $('#map-sum').textContent=!seen?T('Chaque réponse colore une note. La carte reste dans ton navigateur.','Each answer colours a note. The map stays in your browser.')
    :T(`${known} ${known>1?'notes acquises':'note acquise'} sur ${total}.`,`${known} of ${total} notes known.`)+(weak.length?T(' À revoir : ',' Needs work: ')+weak.slice(0,3).map(w=>w[1]).join(', ')+'.':'');
  $('#reset').hidden=!seen;
}
function buildStrings(){
  const b0=$('#strings');b0.innerHTML='';if(!strings||strings.length!==open().length)strings=open().map(()=>true);
  open().forEach((m,s)=>{const b=document.createElement('button');b.type='button';b.textContent=strName(s);b.className=strings[s]?'on':'';b.setAttribute('aria-pressed',strings[s]);
    b.onclick=()=>{strings[s]=!strings[s];b.classList.toggle('on',strings[s]);b.setAttribute('aria-pressed',strings[s]);};b0.appendChild(b);});
}
function buildAnswers(){
  const box=$('#answers'),pcs=st.acc==='all'?[0,1,2,3,4,5,6,7,8,9,10,11]:NAT;box.innerHTML='';box.hidden=st.mode!=='name';
  pcs.forEach(pc=>{const b=document.createElement('button');b.type='button';b.textContent=label(pc);b.dataset.pc=pc;
    b.onclick=()=>{if(!run||!q||q.done||st.mode!=='name')return;const g=pc===q.pc;b.className=g?'ok':'ko';if(!g){const r=box.querySelector(`[data-pc="${q.pc}"]`);if(r)r.className='ok';}answer(g);};box.appendChild(b);});
}
function rebuild(){if(run)stop();ok=ko=streak=0;times=[];$('#start').textContent=T('Commencer','Start');$('#f-five').hidden=inst!=='bass';map=store.get(mapKey(),{});drawNeck();buildStrings();buildAnswers();drawMap();ready();
  say('',st.mode==='play'?T('Branche ton instrument ou approche-le du micro. Rien n’est enregistré.','Plug in your instrument or hold it near the mic. Nothing is recorded.'):'');stats();}
function seg(id,key,attr,num){$$('#'+id+' button').forEach(b=>{const on=x=>{x.classList.toggle('on',String(st[key])===x.dataset[attr]);x.setAttribute('aria-pressed',String(st[key])===x.dataset[attr]);};on(b);
  b.onclick=()=>{st[key]=num?+b.dataset[attr]:b.dataset[attr];$$('#'+id+' button').forEach(on);store.set('sb_notes_cfg',st);if(key==='five')strings=null;rebuild();};});}
$('#start').addEventListener('click',start);
$('#reset').addEventListener('click',()=>{if($('#reset').dataset.sure){map={};store.set(mapKey(),map);delete $('#reset').dataset.sure;$('#reset').textContent=T('Effacer la carte','Reset the map');drawMap();}
  else{$('#reset').dataset.sure=1;$('#reset').textContent=T('Confirmer l’effacement','Confirm reset');}});
document.addEventListener('keydown',e=>{ // A à G : répondre au clavier en mode Nommer
  if(e.ctrlKey||e.metaKey||e.altKey||/INPUT|SELECT/.test(e.target.tagName))return;
  const i=L_EN.indexOf(e.key.toUpperCase());if(i>=0&&run&&st.mode==='name'){const b=$(`#answers [data-pc="${NAT[i]}"]`);if(b)b.click();}
});
let rw=innerWidth,rt=0;window.addEventListener('resize',()=>{if(innerWidth===rw)return;rw=innerWidth;clearTimeout(rt);rt=setTimeout(()=>{drawNeck();drawMap();if(run)next();},200);});
document.addEventListener('visibilitychange',()=>{if(document.hidden&&run&&st.mode==='play'){stop();ready();}});
window.addEventListener('pagehide',micOff);
Object.assign(st,store.get('sb_notes_cfg',{}));
window.onInstChange=i=>{inst=i;strings=null;rebuild();};
window.onNotation=()=>rebuild();
seg('mode','mode','m');seg('range','range','r',true);seg('acc','acc','a');seg('timer','timer','t',true);seg('five','five','n',true);
SBT.init();
window.__notes={state:()=>({run,q,ok,ko,map}),heard};
})();
