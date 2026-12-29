/* oreille.js — entraîneur d'oreille : intervalles, accords, gammes.
 * Tirage pondéré par les réussites passées (sb_ear_stats), forme montrée sur le manche après chaque réponse. */
(function(){
'use strict';
const $=s=>document.querySelector(s), $$=s=>Array.from(document.querySelectorAll(s));
const EN=document.documentElement.lang==='en', T=(fr,en)=>EN?en:fr;
const store={get(k,d){try{const v=localStorage.getItem(k);return v?JSON.parse(v):d;}catch(e){return d;}},set(k,v){try{localStorage.setItem(k,JSON.stringify(v));}catch(e){}}};
const SETS={
  iv:[['m2',[0,1],'Seconde mineure','Minor 2nd'],['M2',[0,2],'Seconde majeure','Major 2nd'],['m3',[0,3],'Tierce mineure','Minor 3rd'],['M3',[0,4],'Tierce majeure','Major 3rd'],
    ['P4',[0,5],'Quarte juste','Perfect 4th'],['TT',[0,6],'Triton','Tritone'],['P5',[0,7],'Quinte juste','Perfect 5th'],['m6',[0,8],'Sixte mineure','Minor 6th'],
    ['M6',[0,9],'Sixte majeure','Major 6th'],['m7',[0,10],'Septième mineure','Minor 7th'],['M7',[0,11],'Septième majeure','Major 7th'],['P8',[0,12],'Octave','Octave']],
  ch:[['maj',[0,4,7],'Majeur','Major'],['min',[0,3,7],'Mineur','Minor'],['dim',[0,3,6],'Diminué','Diminished'],['aug',[0,4,8],'Augmenté','Augmented'],['sus4',[0,5,7],'Sus4','Sus4'],
    ['maj7',[0,4,7,11],'Majeur 7','Major 7'],['7',[0,4,7,10],'Dominante 7','Dominant 7'],['m7',[0,3,7,10],'Mineur 7','Minor 7'],['m7b5',[0,3,6,10],'Demi-diminué','Half-diminished']],
  sc:[['major',[0,2,4,5,7,9,11],'Majeure','Major'],['minor',[0,2,3,5,7,8,10],'Mineure naturelle','Natural minor'],['dorian',[0,2,3,5,7,9,10],'Dorien','Dorian'],['mixo',[0,2,4,5,7,9,10],'Mixolydien','Mixolydian'],
    ['phryg',[0,1,3,5,7,8,10],'Phrygien','Phrygian'],['lyd',[0,2,4,6,7,9,11],'Lydien','Lydian'],['harm',[0,2,3,5,7,8,11],'Mineure harmonique','Harmonic minor'],
    ['pmin',[0,3,5,7,10],'Pentatonique mineure','Minor pentatonic'],['pmaj',[0,2,4,7,9],'Pentatonique majeure','Major pentatonic'],['blues',[0,3,5,6,7,10],'Blues','Blues']]};
const LEVELS={iv:[['P8','P5','M3'],['P8','P5','M3','m3','P4'],['P8','P5','M3','m3','P4','M2','m2','M6','m6'],null],ch:[['maj','min'],['maj','min','dim','aug','sus4'],['maj7','7','m7','m7b5'],null],
  sc:[['major','minor'],['major','minor','pmin','pmaj','blues'],['major','minor','dorian','mixo','lyd','phryg'],null]};
const DEG=['1','♭2','2','♭3','3','4','♯4','5','♭6','6','♭7','7','8'], STEP=[0,1,1,2,2,3,3,4,5,5,6,6,7];
const B5={dim:1,m7b5:1,blues:1};
/* degré écrit et rang de lettre d'un intervalle, selon l'accord ou la gamme (♭5 du diminué, ♯5 de l'augmenté) */
const deg=(it,i)=>i===6&&B5[it[0]]?'♭5':i===8&&it[0]==='aug'?'♯5':DEG[i===12?0:i];
const step=(it,i)=>i===6&&B5[it[0]]||i===8&&it[0]==='aug'?4:STEP[i];
const LET=[['C','Do',0],['D','Ré',2],['E','Mi',4],['F','Fa',5],['G','Sol',7],['A','La',9],['B','Si',11]];
const solf=()=>{try{return (localStorage.getItem('sbnot')||'en')==='fr';}catch(e){return false;}};
const nn=m=>{const p=((m%12)+12)%12,l=LET.find(x=>x[2]===p);if(l)return l[solf()?1:0];const u=LET.find(x=>x[2]===(p+1)%12)||LET[0];return u[solf()?1:0]+'♭';};
/* noms des notes : une lettre par degré, tonique écrite de façon à limiter les altérations */
function spell(root,it){
  const pc=((root%12)+12)%12;let best=null;
  LET.forEach((L,k)=>{const a=((pc-L[2]+18)%12)-6;if(Math.abs(a)>1)return;let cost=a>0?1:a<0?0.5:0;
    const out=it[1].map(i=>{const l=LET[(k+step(it,i))%7],d=((pc+i-l[2]+18)%12)-6;cost+=Math.abs(d)+(Math.abs(d)>1?5:0);return l[solf()?1:0]+(d>0?'♯':'♭').repeat(Math.abs(d));});
    if(!best||cost<best[0])best=[cost,out];});
  return best[1];
}
const nm=it=>EN?it[3]:it[2];
let inst='bass',st={mode:'iv',dir:'up',rootm:'rand',on:{}},stats=store.get('sb_ear_stats',{}),q=null,ok=0,ko=0,streak=0;
const key=it=>st.mode+':'+it[0], active=()=>SETS[st.mode].filter(it=>st.on[key(it)]);

/* ---------- son ---------- */
let ac=null,out=null;
function ctx(){const A=window.AudioContext||window.webkitAudioContext;if(!A)return null;if(!ac)ac=new A();if(ac.state==='suspended')ac.resume();return ac;}
function tone(m,t,dur,vol){
  const a=ac,hz=440*Math.pow(2,(m-69)/12),o=a.createOscillator(),o2=a.createOscillator(),g=a.createGain(),f=a.createBiquadFilter(),mx=a.createGain();
  o.type='triangle';o2.type='sawtooth';o.frequency.value=o2.frequency.value=hz;mx.gain.value=0.16;
  f.type='lowpass';f.frequency.setValueAtTime(2400,t);f.frequency.exponentialRampToValueAtTime(600,t+dur);
  g.gain.setValueAtTime(0.0001,t);g.gain.exponentialRampToValueAtTime(vol||0.28,t+0.015);g.gain.exponentialRampToValueAtTime(0.0001,t+dur);
  o.connect(f);o2.connect(mx);mx.connect(f);f.connect(g);g.connect(out);o.start(t);o2.start(t);o.stop(t+dur+0.05);o2.stop(t+dur+0.05);
}
function playItem(it){
  const a=ctx();if(!a||!q)return;if(out)out.disconnect();out=a.createGain();out.connect(a.destination); // coupe l'écoute précédente
  const t=a.currentTime+0.05,r=q.root,iv=it[1];
  if(st.mode==='iv'){
    if(st.dir==='harm')iv.forEach(i=>tone(r+i,t,1.6,0.22));
    else{const [x,y]=st.dir==='down'?[iv[1],iv[0]]:iv;tone(r+x,t,0.75);tone(r+y,t+0.7,1.1);}
  }else if(st.mode==='ch'){iv.forEach((i,k)=>tone(r+i,t+k*0.04,1.8,0.2));iv.forEach((i,k)=>tone(r+i,t+2+k*0.34,0.6,0.24));}
  else iv.concat([12]).forEach((i,k)=>tone(r+i,t+k*0.3,0.42));
}

/* ---------- questions ---------- */
function say(c,t){const m=$('#msg');m.className='fb-msg'+(c?' '+c:'');m.textContent=t||'';}
function newQ(){
  const act=active();if(act.length<2){say('ko',T('Choisis au moins deux sons à reconnaître.','Pick at least two sounds to recognise.'));return;}
  const w=act.map(it=>{const s=stats[key(it)];return (q&&q.item===it&&act.length>2?0.25:1)*(s?0.6+2.4*(1-s[0]):1.8);});
  let r=Math.random()*w.reduce((a,b)=>a+b,0),item=act[act.length-1];for(let i=0;i<act.length;i++){r-=w[i];if(r<=0){item=act[i];break;}}
  q={item,root:st.rootm==='fix'?(inst==='bass'?48:60):(inst==='bass'?43:52)+Math.floor(Math.random()*12),done:false};
  $$('#answers button').forEach(b=>b.classList.remove('ok','ko'));$('#after').hidden=true;say('');
  $('#prompt').textContent=T('Qu’entends-tu ?','What do you hear?');$('#again').disabled=false;$('#play').textContent=T('Passer','Skip');playItem(item);
}
function explain(){const it=q.item,r=q.root;
  if(st.mode==='iv'){const n=it[1][1];return `${nm(it)} : ${spell(r,it).join(' – ')}, ${n} ${n>1?T('demi-tons','semitones'):T('demi-ton','semitone')}.`.replace(' :',EN?':':' :');}
  const w=spell(r,it);return `${w[0]} ${nm(it).toLowerCase()}${T(' : ',': ')}${w.join(' – ')}.`;}
function answer(it,btn){
  if(!q){newQ();return;}
  if(q.done){q.item===it||playItem(it);if(q.item===it)playItem(it);return;} // après la réponse, chaque bouton fait écouter son propre son
  const good=it===q.item,k=key(q.item),s=stats[k]||[0.5,0];q.done=true;
  stats[k]=[Math.round((s[0]*0.75+(good?1:0)*0.25)*1000)/1000,s[1]+1,(s[2]||0)+(good?1:0)];store.set('sb_ear_stats',stats);
  btn.classList.add(good?'ok':'ko');
  if(good){ok++;streak++;say('ok',T('Juste. ','Correct. ')+explain());}
  else{ko++;streak=0;const rb=$(`#answers [data-k="${q.item[0]}"]`);if(rb)rb.classList.add('ok');say('ko',T('C’était : ','It was: ')+explain());playItem(q.item);}
  if(streak>store.get('sb_ear_best',0))store.set('sb_ear_best',streak);
  $('#play').textContent=T('Suivant','Next');shape();score();progress();
}
/* la forme sur le manche : départ sur la 2e corde grave, case 5 (ou la case de la fondamentale) */
function shape(){
  $('#after').hidden=false;
  const tun=inst==='guitar'?[40,45,50,55,59,64]:[28,33,38,43],neck=SBNeck.draw($('#shape'),{tuning:tun,frets:12,name:pc=>nn(pc),aria:T('Forme sur le manche','Shape on the fretboard')});
  let f0=((q.root-tun[0])%12+12)%12,s0=0;if(f0>8||f0<1){s0=1;f0=((q.root-tun[1])%12+12)%12;}
  const seen=new Set(),ivs=st.mode==='iv'?q.item[1]:q.item[1].concat([12]);let s=s0;
  ivs.forEach(i=>{ // reste dans une main : change de corde dès que la note tient au plus une case sous la fondamentale
    const m=tun[s0]+f0+i;while(s+1<tun.length&&m-tun[s+1]>=Math.max(0,f0-(st.mode==='iv'&&i===3?2:1)))s++;
    const f=m-tun[s];if(f<0||f>12||seen.has(s+':'+f))return;seen.add(s+':'+f);neck.dot(s,f,i%12?'':'ok',deg(q.item,i));});
  $('#after-h').textContent=T('La même forme se déplace partout sur le manche. Touche une réponse pour réécouter son son et comparer.','The same shape moves anywhere on the neck. Tap an answer to hear its sound and compare.');
}
function score(){$('#s-ok').textContent=ok;$('#s-ko').textContent=ko;$('#s-streak').textContent=streak;$('#s-best').textContent=store.get('sb_ear_best',0)||'–';}

/* ---------- affichage ---------- */
function progress(){
  const box=$('#items');box.innerHTML='';let any=false;const weak=[];
  SETS[st.mode].forEach(it=>{const k=key(it),s=stats[k],p=s?Math.round(s[2]/s[1]*100):null;if(s){any=true;if(s[1]>=3&&s[0]<0.6&&st.on[k])weak.push([s[0],nm(it).toLowerCase()]);}
    const l=document.createElement('label');l.innerHTML=`<input type="checkbox"${st.on[k]?' checked':''}><span>${nm(it)}</span><span class="pc">${p==null?'–':p+' %'}</span><span class="bar"><i class="${p==null||p>=80?'':p>=50?'mid':'low'}" style="width:${p||0}%"></i></span>`;
    l.firstChild.onchange=e=>{st.on[k]=e.target.checked;save();answers();levels();};box.appendChild(l);});
  weak.sort((a,b)=>a[0]-b[0]);
  $('#sum').textContent=any?(weak.length?T('À retravailler : ','Needs work: ')+weak.slice(0,3).map(w=>w[1]).join(', ')+T('. Ces sons reviennent plus souvent.','. These sounds come up more often.'):T('Coche les sons à travailler. Ceux que tu rates reviennent plus souvent.','Tick the sounds to practise. The ones you miss come up more often.'))
    :T('Coche les sons à travailler. Tes résultats restent dans ton navigateur.','Tick the sounds to practise. Your results stay in your browser.');
  $('#reset').hidden=!any;
}
function answers(){
  const box=$('#answers');box.innerHTML='';
  active().forEach(it=>{const b=document.createElement('button');b.type='button';b.dataset.k=it[0];b.textContent=nm(it);b.onclick=()=>answer(it,b);box.appendChild(b);});
  q=null;$('#after').hidden=true;$('#again').disabled=true;$('#play').textContent=T('Écouter','Listen');$('#prompt').textContent=T('Écoute, puis réponds','Listen, then answer');say('');
}
function levels(){
  const box=$('#level'),cur=active().map(i=>i[0]).sort().join();box.innerHTML='';
  LEVELS[st.mode].forEach((l,i)=>{const ids=l||SETS[st.mode].map(x=>x[0]),b=document.createElement('button');b.type='button';b.textContent=l?i+1:T('Tout','All');const on=ids.slice().sort().join()===cur;b.className=on?'on':'';b.setAttribute('aria-pressed',on);
    b.onclick=()=>{SETS[st.mode].forEach(x=>st.on[st.mode+':'+x[0]]=ids.includes(x[0]));save();build();};box.appendChild(b);});
}
function build(){
  SETS[st.mode].forEach(it=>{if(st.on[key(it)]===undefined)st.on[key(it)]=LEVELS[st.mode][0].includes(it[0]);});
  $('#f-dir').hidden=st.mode!=='iv';answers();levels();progress();score();
}
function seg(id,k,attr,re){$$('#'+id+' button').forEach(b=>{const on=x=>{x.classList.toggle('on',st[k]===x.dataset[attr]);x.setAttribute('aria-pressed',st[k]===x.dataset[attr]);};on(b);b.onclick=()=>{st[k]=b.dataset[attr];$$('#'+id+' button').forEach(on);save();re?build():answers();};});}
function save(){store.set('sb_ear_cfg',st);}
Object.assign(st,store.get('sb_ear_cfg',{}));if(!st.on)st.on={};
$('#play').addEventListener('click',newQ);$('#again').addEventListener('click',()=>playItem(q.item));
$('#reset').addEventListener('click',()=>{const b=$('#reset');if(b.dataset.sure){SETS[st.mode].forEach(it=>delete stats[key(it)]);store.set('sb_ear_stats',stats);delete b.dataset.sure;b.textContent=T('Effacer les progrès','Reset progress');progress();}else{b.dataset.sure=1;b.textContent=T('Confirmer l’effacement','Confirm reset');}});
document.addEventListener('keydown',e=>{
  if(e.ctrlKey||e.metaKey||e.altKey||/INPUT|SELECT|TEXTAREA/.test(e.target.tagName))return;
  if(e.code==='Space'&&e.target.tagName!=='BUTTON'){e.preventDefault();q&&!q.done?playItem(q.item):newQ();}
  const n=+e.key;if(n>=1&&n<=9){const b=$$('#answers button')[n-1];if(b)b.click();}
});
window.onInstChange=i=>{inst=i;if(q&&q.done)shape();};window.onNotation=()=>{if(q&&q.done)shape();};
seg('mode','mode','m',true);seg('dir','dir','d');seg('rootm','rootm','k');build();SBT.init();
window.__ear={spell,SETS,q:()=>q,stats:()=>stats};
})();
