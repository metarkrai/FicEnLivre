const d=document.body.dataset,k='fic:'+d.fic;
function lire(c,def){try{return JSON.parse(localStorage.getItem(c))??def}catch(x){return def}}
function noter(c,v){try{localStorage.setItem(c,JSON.stringify(v))}catch(x){}}
function etat(){return {lus:[],pos:{},marques:[],...lire(k,{})}}
function el(t,x,c){const n=document.createElement(t);if(x)n.textContent=x;if(c)n.className=c;return n}
// retour vers la fiction d'où l'on vient (liens entre chapitres, fiches/liens-chapitres.csv)
try{const r=JSON.parse(sessionStorage.getItem('retour')||'null');if(r&&r.s===d.fic)sessionStorage.removeItem('retour');
 else if(r){const b=el('div','','retour'),a=el('a','← Retour : '+r.t);a.href='../'+r.s+'/'+r.n+'.html#reprise';
  a.onclick=()=>sessionStorage.removeItem('retour');b.append(a,bouton('✕',()=>{sessionStorage.removeItem('retour');b.remove()}));document.body.append(b)}}catch(x){}
function liensCh(a){const L=(typeof LIENSCH==='undefined'?{}:LIENSCH)[d.fic],l=L&&L[a.dataset.n];if(!l||a.querySelector('.liens-ch'))return;
 const z=el('aside','','liens-ch'),f0=CATALOGUE.find(y=>y.slug===d.fic)||{},nom=a.querySelector('header h2')?.textContent||'';z.append(el('b','À lire aussi :'));
 l.forEach(x=>{if(!CATALOGUE.find(y=>y.slug===x.s))return;const b=el('a',x.t);b.href='../'+x.s+'/'+(x.n?x.n+'.html':'index.html');
  b.onclick=()=>{try{sessionStorage.setItem('retour',JSON.stringify({s:d.fic,n:+a.dataset.n,t:((f0.titre||'').split(' – ')[1]||f0.titre||'')+' · '+nom}))}catch(e){}};z.append(b)});
 if(z.childElementCount>1)a.querySelector('header').after(z)}
// tomes extras (fiches/paves/<tome extra>.csv) : « ＋N extras » au titre du chapitre ; dans un extra, retour au chapitre
const PV=typeof PAVES==='undefined'?{extras:{},chap:{}}:PAVES;
const tomeDe=s=>{const f=CATALOGUE.find(y=>y.slug===s);return f&&f.titre.includes(' – ')?f.titre.split(' – ')[1]:''};
function paves(a){const n=+a.dataset.n,h=a.querySelector('header');if(!h||a.dataset.paves)return;a.dataset.paves=1;
 const L=(PV.chap[d.fic]||{})[n],X=PV.extras[d.fic],q=X&&X.p[n];
 if(L){const b=el('button','＋'+L.length+(L.length>1?' extras':' extra'),'plus-paves'),z=el('aside','','paves');
  b.type='button';b.title='Extras à lire avec ce chapitre';b.setAttribute('aria-expanded','false');z.hidden=true;
  z.append(el('b','À lire avec ce chapitre :'));
  L.forEach(x=>{const l=el('a',x[2]);l.href='../'+x[0]+'/'+x[1]+'.html';z.append(l)});
  b.onclick=()=>{z.hidden=!z.hidden;b.setAttribute('aria-expanded',!z.hidden)};h.append(b);h.after(z)}
 if(q){const f=tomeDe(q[0]),nom=q[2]+(f&&X.de.length>1?' ('+f+')':''),mm=(PV.chap[q[0]]||{})[q[1]]||[],i=mm.findIndex(x=>x[0]===d.fic&&x[1]===n),
  haut=el('div','','retour-chap'),bas=el('div','','retour-chap bas'),r=()=>{const l=el('a','← Retour au '+nom.charAt(0).toLowerCase()+nom.slice(1));l.href='../'+q[0]+'/'+q[1]+'.html#reprise';return l};
  haut.append(r());if(mm.length>1)haut.append(el('span',(i+1)+' / '+mm.length+' pour ce chapitre'));
  bas.append(r());if(i>=0&&i<mm.length-1){const s=el('a','Extra suivant de ce chapitre : '+mm[i+1][2]+' →','suiv');s.href=mm[i+1][1]+'.html';bas.append(s)}
  h.after(haut);a.append(bas)}}
function bouton(t,f,c){const b=el('button',t,c);b.type='button';b.onclick=()=>f(b);return b}
let taille=lire('taille',100),sansFond=lire('sansfond',false);
function regler(p){taille=Math.min(180,Math.max(70,taille+p));document.documentElement.style.setProperty('--z',taille/100);noter('taille',taille)}
// stickers : version à fond transparent, préparée par le script
// mosaïques réduites à la largeur de l'écran ; captures d'écran qui se suivent collées entre elles
const em=i=>parseFloat(i.style.width)||0;
function lignes(p){const l=[[]];[...p.childNodes].forEach(n=>{if(n.nodeName==='BR')l.push([]);else l[l.length-1].push(n)});return l}
const seules=l=>l.every(n=>n.nodeName==='IMG'||(n.nodeType===3&&!n.textContent.trim()));
function composer(zone){zone.querySelectorAll('main:not([data-mis])').forEach(m=>{m.dataset.mis=1;let avant=null,vides=[];
 [...m.children].forEach(x=>{
  const vide=x.matches('.saut')||(x.tagName==='P'&&!x.textContent.trim()&&!x.querySelector('img'));
  if(vide){vides.push(x);return}
  let genre=null;
  if(x.tagName==='P'){const L=lignes(x),I=[...x.querySelectorAll('img')];
   if(I.length&&!x.textContent.trim()&&I.every(i=>em(i)>=18)&&L.every(seules)){genre='capture';x.replaceChildren(...I);x.classList.add('capture')}
   else{let rangs=0;const neuf=[];
    L.forEach((l,k)=>{const i=l.filter(n=>n.nodeName==='IMG'),w=i.reduce((t,n)=>t+em(n),0);
     if(i.length>1&&seules(l)&&i.every(em)&&w<=46){const r=document.createElement('span');r.className='rang';r.style.maxWidth=w+'em';
      i.forEach(n=>{n.style.flex=em(n)+' 1 0';r.append(n)});neuf.push({r:1,n:[r]});rangs++}else neuf.push({r:0,n:l})});
    if(rangs){x.replaceChildren();neuf.forEach((l,k)=>{if(k&&!l.r&&!neuf[k-1].r)x.append(document.createElement('br'));x.append(...l.n)});
     if(rangs===neuf.length){genre='mosaique';x.classList.add('mosaique')}}}}
  if(genre&&avant&&avant.genre===genre){vides.forEach(v=>v.hidden=true);avant.x.classList.add('colle')}
  avant={genre,x};vides=[]})})}
// images « à agrandir » (data-grand) : petites avec un +, en grand au clic
function agrandissables(zone){zone.querySelectorAll('img[data-grand]').forEach(i=>{if(i.parentNode.classList.contains('zoom'))return;
 const z=document.createElement('span'),petit=i.style.width;z.className='zoom';z.tabIndex=0;z.setAttribute('role','button');z.setAttribute('aria-label','Agrandir l’image');
 i.replaceWith(z);z.append(i);const basculer=v=>{v.preventDefault();v.stopPropagation();const g=z.classList.toggle('grand');z.style.width=g?(i.dataset.grand||'60%'):'';i.style.width=g?'100%':petit;z.setAttribute('aria-label',g?'Réduire l’image':'Agrandir l’image')};
 z.addEventListener('click',basculer);z.addEventListener('keydown',v=>{if(v.key==='Enter'||v.key===' ')basculer(v)})})}
// data-sf : "1" = fond blanc retiré ici, à la demande ; "fond" = image déjà transparente, posée sur du blanc ;
// un chemin = copie transparente enregistrée (anciennes pages)
const DETOURES=new Map();
function detourer(i){const l=i.naturalWidth,h=i.naturalHeight,c=document.createElement('canvas');c.width=l;c.height=h;
 const x=c.getContext('2d');x.drawImage(i,0,0);const im=x.getImageData(0,0,l,h),p=im.data,vu=new Uint8Array(l*h),pile=[];
 const voir=n=>{if(!vu[n]&&Math.min(p[4*n],p[4*n+1],p[4*n+2])>=232){vu[n]=1;pile.push(n)}};
 for(let a=0;a<l;a++){voir(a);voir((h-1)*l+a)}for(let b=0;b<h;b++){voir(b*l);voir(b*l+l-1)}
 while(pile.length){const n=pile.pop(),a=n%l;p[4*n+3]=0;if(a)voir(n-1);if(a<l-1)voir(n+1);if(n>=l)voir(n-l);if(n<l*(h-1))voir(n+l)}
 x.putImageData(im,0,0);return c.toDataURL('image/webp',.9)}
function fond(i){const v=i.dataset.sf,o=i.dataset.o=i.dataset.o||i.getAttribute('src');
 const poser=(s,sf)=>{if(i.getAttribute('src')!==s)i.setAttribute('src',s);i.classList.toggle('sf',sf)};
 if(v==='fond'){i.classList.toggle('blanc',!sansFond);i.classList.toggle('sf',sansFond)}
 else if(!sansFond)poser(o,false);
 else if(v!=='1')poser(v,true);
 else if(DETOURES.has(o))poser(DETOURES.get(o),true);
 else if(i.complete&&i.naturalWidth&&i.getAttribute('src')===o){try{DETOURES.set(o,detourer(i))}catch(e){return}poser(DETOURES.get(o),true)}
 else i.addEventListener('load',()=>fond(i),{once:true})}
function stickers(zone){agrandissables(zone);composer(zone);decorer(zone);zone.querySelectorAll('img[data-sf]').forEach(fond)}
const nomFond=()=>sansFond?'◧ Stickers sans fond':'◨ Stickers avec fond';
function boutonFond(c){return bouton(nomFond(),b=>{sansFond=!sansFond;noter('sansfond',sansFond);stickers(document);b.textContent=nomFond()},c)}
function listeMarques(zone,ouvrir){const l=etat().marques;zone.replaceChildren();if(!l.length)return false;
 const u=el('ul');l.forEach(q=>{const li=el('li'),a=el('a',q.titre+(q.t?' : « '+q.t+'… »':''));a.href=q.c+'.html#m'+q.d;
  if(ouvrir)a.onclick=v=>{v.preventDefault();ouvrir(q)};
  li.append(a,bouton('✕',()=>{const s=etat();s.marques=s.marques.filter(y=>y.d!==q.d);noter(k,s);listeMarques(zone,ouvrir)}));u.append(li)});
 zone.append(el('h3','Marque-pages'),u);return true}
// titres et états des vidéos, relevés par le script (assets/videos.js)
// SoundCloud et Vocaroo : un bouton, puis le lecteur dans le texte.
// Les sons privés de SoundCloud ne s'ouvrent qu'avec leur adresse « api » et leur clé.
const SOUNDCLOUD={"https://on.soundcloud.com/t49He":["https://api.soundcloud.com/tracks/1166063398","We Wish You a Merry Christmas by Simon Beck 3"],"https://soundcloud.com/anime-enix/28-m27":["https://api.soundcloud.com/tracks/235171951","28. M27 by Animenix"],"https://soundcloud.com/hector-dauphin/1a-1/s-he0gpVKeAoQ":["https://api.soundcloud.com/tracks/1788030889?secret_token=s-he0gpVKeAoQ","昏き玉座 (1) by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/7-weights/s-K5OkNreZAPd":["https://api.soundcloud.com/tracks/1786889839?secret_token=s-K5OkNreZAPd","7 - Weights by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/brothers-in-arms/s-zR9q6zZc82E":["https://api.soundcloud.com/tracks/1837367334?secret_token=s-zR9q6zZc82E","Brothers In Arms by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/creepy-anxiety/s-v9PMf1S3Xm9":["https://api.soundcloud.com/tracks/1814634933?secret_token=s-v9PMf1S3Xm9","Creepy anxiety by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/dead-angle/s-utpSFpSBkeq":["https://api.soundcloud.com/tracks/1788461212?secret_token=s-utpSFpSBkeq","Dead Angle by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/fascism/s-P3fG861Iyp3":["https://api.soundcloud.com/tracks/1790227114?secret_token=s-P3fG861Iyp3","Fascism by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/golden-sneer/s-WrK20QlMmxS":["https://api.soundcloud.com/tracks/1810057764?secret_token=s-WrK20QlMmxS","Golden Sneer by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/goldenslaughterer/s-I77obfAlNFj":["https://api.soundcloud.com/tracks/1830354462?secret_token=s-I77obfAlNFj","Goldenslaughterer by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/gray-empty-smile/s-atH3VP6JxU2":["https://api.soundcloud.com/tracks/1792741702?secret_token=s-atH3VP6JxU2","Gray Empty Smile by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/itsuka-no-daichi-e/s-pR4kJlSpVSY":["https://api.soundcloud.com/tracks/1826431119?secret_token=s-pR4kJlSpVSY","Itsuka No Daichi E by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/k6xrgdiuc7wd/s-Wlsv7UmmK4H":["https://api.soundcloud.com/tracks/1801079394?secret_token=s-Wlsv7UmmK4H","木の棒 by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/lie-lies-lies-lie/s-pyuRr81eypb":["https://api.soundcloud.com/tracks/1835877579?secret_token=s-pyuRr81eypb","Lie Lies Lies Lie by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/mado-to-hikari/s-vvmxyjF2o5o":["https://api.soundcloud.com/tracks/1820424816?secret_token=s-vvmxyjF2o5o","Mado To Hikari by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/nocturne/s-jFUXZd2yaYh":["https://api.soundcloud.com/tracks/1809177462?secret_token=s-jFUXZd2yaYh","Nocturne by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/not-tomorrow/s-aGi02GLFPfq":["https://api.soundcloud.com/tracks/1788028057?secret_token=s-aGi02GLFPfq","Not Tomorrow by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/on-the-green-road/s-hTNfHtqysjw":["https://api.soundcloud.com/tracks/1820424900?secret_token=s-hTNfHtqysjw","On The Green Road by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/red-dread/s-HyvI2yIwsbX":["https://api.soundcloud.com/tracks/1794789859?secret_token=s-HyvI2yIwsbX","Red Dread by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/requiem-for-fallen-angels/s-oj6qKvCYQ0X":["https://api.soundcloud.com/tracks/1788028228?secret_token=s-oj6qKvCYQ0X","Requiem For Fallen Angels by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/requiem-for-the-disaster/s-q2SQMsJGQBY":["https://api.soundcloud.com/tracks/1836050757?secret_token=s-q2SQMsJGQBY","Requiem For The Disaster by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/schizophrenia/s-00UmQo3ZD96":["https://api.soundcloud.com/tracks/1807839162?secret_token=s-00UmQo3ZD96","SCHIZOPHRENIA by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/shoese-of-glass/s-Zj8ncd5NHyd":["https://api.soundcloud.com/tracks/1806183348?secret_token=s-Zj8ncd5NHyd","Shoese Of Glass by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/siren/s-w2uEwDtz8Ca":["https://api.soundcloud.com/tracks/1800333517?secret_token=s-w2uEwDtz8Ca","Siren by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/smile-less-soiree/s-ElClc2SV3mI":["https://api.soundcloud.com/tracks/1813014876?secret_token=s-ElClc2SV3mI","Smile - Less Soiree by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/soldiers-of-the-sea/s-OmmxQnAzwHB":["https://api.soundcloud.com/tracks/1788029830?secret_token=s-OmmxQnAzwHB","Soldiers Of The Sea by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/system-zero/s-H0MFbDveH9j":["https://api.soundcloud.com/tracks/1797949420?secret_token=s-H0MFbDveH9j","System Zero by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/the-great-detective-knows/s-VBC3w6pkArA":["https://api.soundcloud.com/tracks/1788469522?secret_token=s-VBC3w6pkArA","The Great Detective Knows by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/the-sun-rises-for-ones-who-smile/s-XWK3xZlBqSO":["https://api.soundcloud.com/tracks/1798582702?secret_token=s-XWK3xZlBqSO","The Sun Rises For Ones Who Smile by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/winter/s-RoZIlsrPJ3v":["https://api.soundcloud.com/tracks/1809898350?secret_token=s-RoZIlsrPJ3v","Winter by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/yoru-no-himawari/s-MPE9lYDsHp5":["https://api.soundcloud.com/tracks/1788031018?secret_token=s-MPE9lYDsHp5","Yoru No Himawari by Sinoza-Burger"],"https://soundcloud.com/hector-dauphin/yuria-ai-no/s-jykHTTQgAi6":["https://api.soundcloud.com/tracks/1788029968?secret_token=s-jykHTTQgAi6","Yuria Ai No by Sinoza-Burger"],"https://soundcloud.com/patate-910733317/heaven-is-a-place-on-earth/s-JPQoXnVd0Fx":["https://api.soundcloud.com/tracks/2081812812?secret_token=s-JPQoXnVd0Fx","Heaven Is A Place On Earth by Patate"],"https://soundcloud.com/patate-910733317/masquerade-of-lies/s-aV8FP4n7q0T":["https://api.soundcloud.com/tracks/2081817453?secret_token=s-aV8FP4n7q0T","Masquerade of Lies by Patate"],"https://soundcloud.com/patatechaude316/7-weights/s-wCzKrCbKZ2F":["https://api.soundcloud.com/tracks/1474529086?secret_token=s-wCzKrCbKZ2F","7-Weights by Patatechaude316"],"https://soundcloud.com/patatechaude316/briefing/s-AMmP01eaPaR":["https://api.soundcloud.com/tracks/1479800569?secret_token=s-AMmP01eaPaR","Briefing by Patatechaude316"],"https://soundcloud.com/patatechaude316/gengaozo-1/s-GFaQgx4wu8I":["https://api.soundcloud.com/tracks/1465428448?secret_token=s-GFaQgx4wu8I","Gengaozo by Patatechaude316"],"https://soundcloud.com/patatechaude316/hesitation/s-nzYTsPhYRXS":["https://api.soundcloud.com/tracks/1484494396?secret_token=s-nzYTsPhYRXS","Hesitation by Patatechaude316"],"https://soundcloud.com/patatechaude316/leirion-giftent/s-X5IqnVLTEyJ":["https://api.soundcloud.com/tracks/1474449541?secret_token=s-X5IqnVLTEyJ","Leirion Gift by Patatechaude316"],"https://soundcloud.com/patatechaude316/moon-1/s-QcDmxUfORa4":["https://api.soundcloud.com/tracks/1474490434?secret_token=s-QcDmxUfORa4","Moon by Patatechaude316"],"https://soundcloud.com/patatechaude316/moon-princessre/s-aUn14ni4mcZ":["https://api.soundcloud.com/tracks/1488278347?secret_token=s-aUn14ni4mcZ","Moon Princessre by Patatechaude316"],"https://soundcloud.com/patatechaude316/onlymp3to-zero-no-kiseki-ost-on-the-green-road-vrqztgxxogq-256k-1656149451664-1/s-uKAYMbSUTp2":["https://api.soundcloud.com/tracks/1484432344?secret_token=s-uKAYMbSUTp2","On the green road by Patatechaude316"],"https://soundcloud.com/patatechaude316/requiem/s-hbcGEapItXU":["https://api.soundcloud.com/tracks/1490051278?secret_token=s-hbcGEapItXU","Requiem by Patatechaude316"],"https://soundcloud.com/patatechaude316/tension-1/s-rmYZ6lBwp7q":["https://api.soundcloud.com/tracks/1474535506?secret_token=s-rmYZ6lBwp7q","Tension by Patatechaude316"],"https://soundcloud.com/patatechaude316/yoru-no-himawari/s-J7QjgpbOgb1":["https://api.soundcloud.com/tracks/1488838732?secret_token=s-J7QjgpbOgb1","Yoru No Himawari by Patatechaude316"],"https://soundcloud.com/spin0zaburger/escape/s-4Mp1iCoPJ6j":["https://api.soundcloud.com/tracks/1576770047?secret_token=s-4Mp1iCoPJ6j","Escape by Spin0zaBurger"],"https://soundcloud.com/spin0zaburger/i-believe-in-you/s-09QECGlHZS1":["https://api.soundcloud.com/tracks/1586286419?secret_token=s-09QECGlHZS1","I Believe In You by Spin0zaBurger"],"https://soundcloud.com/spin0zaburger/nighteyes/s-DaCxIDUBY3I":["https://api.soundcloud.com/tracks/1575311110?secret_token=s-DaCxIDUBY3I","Nighteyes by Spin0zaBurger"],"https://soundcloud.com/spin0zaburger/pure-furies/s-d36rlSVzy7I":["https://api.soundcloud.com/tracks/1567195819?secret_token=s-d36rlSVzy7I","Pure Furies by Spin0zaBurger"],"https://soundcloud.com/spin0zaburger/thanks-for-all-people/s-ZhRYtinroGF":["https://api.soundcloud.com/tracks/1586280331?secret_token=s-ZhRYtinroGF","Thanks For All People by Spin0zaBurger"],"https://soundcloud.com/spin0zaburger/the-lords-in-his-heaven/s-slNTgOXPhuR":["https://api.soundcloud.com/tracks/1586117223?secret_token=s-slNTgOXPhuR","The Lord's In His Heaven by Spin0zaBurger"]};
const SONS_MORTS=["https://soundcloud.com/spin0zaburger/deep-blue-jeer/s-OgvqgQASUIk", "https://soundcloud.com/spin0zaburger/magan-kaihou-1/s-j4QmhpvoQGO"];
function sons(zone){zone.querySelectorAll('a[href*="soundcloud.com/"],a[href*="vocaroo.com/"],a[href*="voca.ro/"]').forEach(a=>{
 if(a.closest('.musique'))return;
 const u=a.href.split(/[?#]/)[0].replace(/[).,;\/]+$/,'');if(SONS_MORTS.includes(u))return;
 let src,h,nom;
 if(u.includes('soundcloud.com/')){const s=SOUNDCLOUD[u];
  src='https://w.soundcloud.com/player/?auto_play=true&visual=false&url='+encodeURIComponent(s?s[0]:u);h=166;nom=s&&s[1]||'SoundCloud'}
 else{const m=u.match(/(?:voca\.ro|vocaroo\.com)\/(\w+)$/);if(!m)return;src='https://vocaroo.com/embed/'+m[1]+'?autoplay=0';h=60;nom='Vocaroo'}
 const z=el('span','','musique'),b=el('button','▶ '+(nom==='Vocaroo'?'Écouter le Vocaroo':nom));b.type='button';
 b.dataset.son=src;b.dataset.h=h;b.dataset.nom=nom;a.before(z);z.append(b,' ',a);if(a.textContent.trim().startsWith('http'))a.hidden=true})}
function decorer(zone){sons(zone);const V=typeof VIDEOS==='undefined'?{}:VIDEOS;zone.querySelectorAll('.musique button:not([data-vu]),.video button:not([data-vu])').forEach(b=>{b.dataset.vu=1;
 const i=b.dataset.v,v=V[i];if(!v)return;if(v.d){b.dataset.d=v.d;const u=b.parentNode.querySelector('a');if(u&&u.textContent.trim().startsWith('http'))u.hidden=true;b.dataset.nom=v.t;if(v.t)b.textContent='▶ '+v.t;return}
 if(v.r){b.dataset.v=v.r;b.dataset.t=0;b.textContent=b.closest('.video')?'▶ Voir la vidéo (autre version)':'▶ Musique d\'ambiance (autre version)';return}
 const nom=v.t||'titre inconnu';b.dataset.nom=v.t;
 if(v.e==='ok'){if(v.t)b.textContent='▶ '+v.t;return}
 const s=el('span','','morte'),a=el('a',v.e==='restreinte'?'Ouvrir sur YouTube':'Chercher une autre version');a.target='_blank';a.rel='noopener';
 a.href=v.e==='restreinte'||!v.t?'https://www.youtube.com/watch?v='+i:'https://www.youtube.com/results?search_query='+encodeURIComponent(v.t);
 if(v.e!=='restreinte'&&!v.t)a.textContent='Voir le lien';
 s.append((v.e==='restreinte'?'♪ Lecture impossible ici : ':'✖ Vidéo indisponible : ')+nom+' · ',a);b.replaceWith(s)})}
// un seul petit lecteur, fixe : la musique continue pendant le défilement
// un seul son à la fois : retirer un cadre coupe son son, son bouton revient
function arreter(){document.getElementById('lecteur')?.remove();document.querySelectorAll('.lecteur-drive,.lecteur-yt,.video iframe').forEach(x=>x.replaceWith(x.bouton))}
document.addEventListener('click',v=>{const b=v.target.closest('.musique button');if(!b||!(b.dataset.v||b.dataset.son))return;arreter();
 if(b.dataset.son){const z=el('span','','lecteur-yt'),t=el('span','','barre'),f=document.createElement('iframe');
  t.append(el('b','♪ '+b.dataset.nom),bouton('✕ Fermer',arreter));
  f.src=b.dataset.son;f.style.height=b.dataset.h+'px';f.allow='autoplay; encrypted-media';f.title=b.dataset.nom;
  z.bouton=b;z.append(t,f);b.replaceWith(z);return}
 // musique sur Drive : lecteur dans le texte, à la place du bouton
 if(b.dataset.d){const z=el('span','','lecteur-drive'),t=el('span','','barre'),g=document.createElement('iframe');
  t.append(el('b','♪ '+(b.dataset.nom||'Musique d\'ambiance')),bouton('✕ Fermer',arreter));
  g.src='https://drive.google.com/file/d/'+b.dataset.d+'/preview';g.allow='autoplay';g.title='Lecteur Google Drive';
  const c=el('span','','cadre');c.append(g);z.bouton=b;z.append(t,c);b.replaceWith(z);return}
 // musique sur YouTube : lecteur dans le texte, à la place du bouton
 const z=el('span','','lecteur-yt'),t=el('span','','barre'),f=document.createElement('iframe');
 t.append(el('b','♪ '+(b.dataset.nom||'Musique d\'ambiance')),bouton('✕ Fermer',arreter));
 f.src='https://www.youtube-nocookie.com/embed/'+b.dataset.v+'?autoplay=1&start='+b.dataset.t;
 f.allow='autoplay; encrypted-media';f.referrerPolicy='strict-origin-when-cross-origin';f.title='Lecteur YouTube';
 z.bouton=b;z.append(t,f);b.replaceWith(z)});
// vidéo à regarder : lecteur en grand, dans le texte, à la place du bouton
document.addEventListener('click',v=>{const b=v.target.closest('.video button');if(!b)return;arreter();
 const f=document.createElement('iframe');f.bouton=b;if(b.dataset.court)f.className='court';
 f.src='https://www.youtube-nocookie.com/embed/'+b.dataset.v+'?autoplay=1&start='+b.dataset.t;
 f.allow='autoplay; encrypted-media; fullscreen';f.allowFullscreen=true;f.referrerPolicy='strict-origin-when-cross-origin';f.title=b.dataset.nom||'Vidéo YouTube';
 b.replaceWith(f)});

if(d.chap){
 const total=(CATALOGUE.find(f=>f.slug===d.fic)||{}).n||+d.chap,page=document.getElementById('page'),pied=page.querySelector('nav.pied');
 const flux=el('div'),haut=el('div','','haut'),bas=el('div','','bas'),premier=page.querySelector('article.lecture');
 premier.dataset.n=d.chap;premier.before(haut,flux,bas);flux.append(premier);stickers(premier);liensCh(premier);paves(premier);
 let courant=+d.chap,occupe=false,continu=true,pret=false,minuteur;
 const barre=el('div','','outils'),ou=el('span','','ou'),jauge=el('div','','jauge'),trait=el('i');jauge.append(trait);
 const art=n=>flux.querySelector('article[data-n="'+n+'"]');
 const nomDe=a=>[...a.querySelectorAll('header>*')].map(x=>x.textContent).join(' · ');
 const paras=()=>[...art(courant).querySelectorAll('main>p')];
 const hb=()=>barre.offsetHeight;
 // premier paragraphe visible sous la barre, et part déjà lue de ce paragraphe
 const ici=()=>{const h=hb(),ps=paras(),i=Math.max(0,ps.findIndex(p=>p.getBoundingClientRect().bottom>h+1));
  const r=ps[i]?.getBoundingClientRect();return {i,f:r&&r.height?Math.max(0,(h-r.top)/r.height):0,t:(ps[i]?.textContent||'').trim().slice(0,80)}};
 const aller=q=>{const ps=paras();let p=ps[q.i];if(q.t&&!p?.textContent.trim().startsWith(q.t))p=ps.find(x=>x.textContent.trim().startsWith(q.t))||p;
  if(p){const r=p.getBoundingClientRect();scrollTo(0,scrollY+r.top+q.f*r.height-hb())}};
 const garder=()=>{const e=etat();e.dernier=courant;e.pos[courant]=ici();if(!e.lus.includes(courant))e.lus.push(courant);noter(k,e)};
 function suivre(){const h=hb(),l=[...flux.children],a=l.find(x=>x.getBoundingClientRect().bottom>h+40)||l[l.length-1],n=+a.dataset.n;
  if(n!==courant){courant=n;try{history.replaceState(null,'',n+'.html')}catch(x){}}
  const nom=nomDe(a),r=a.getBoundingClientRect(),f=Math.min(1,Math.max(0,(innerHeight-r.top)/(r.height||1)));
  ou.textContent=nom;document.title=nom;trait.style.width=100*(n-1+f)/total+'%'}
 async function chercher(n){const r=await fetch(n+'.html');if(!r.ok)throw new Error(r.status);
  const doc=new DOMParser().parseFromString(await r.text(),'text/html'),a=document.importNode(doc.querySelector('article.lecture'),true);
  a.dataset.n=n;stickers(a);liensCh(a);paves(a);return a}
 function bords(){const a=+flux.firstElementChild.dataset.n,b=+flux.lastElementChild.dataset.n;
  haut.replaceChildren();if(continu&&a>1)haut.append(bouton('↑ Chapitre précédent',avant,'btn'));
  if(!continu)return;pied.hidden=true;bas.replaceChildren();
  if(b>=total){const s=el('a','☰ Sommaire','btn plein');s.href='index.html';s.onclick=v=>{v.preventDefault();sommaire()};bas.append(el('h3','Fin'),s)}
  else bas.append(el('p','Chargement de la suite…'))}
 // les chapitres suivants s'ajoutent avant qu'on arrive en bas
 async function remplir(){if(occupe||!continu)return;occupe=true;
  try{let b;while((b=+flux.lastElementChild.dataset.n)<total&&bas.getBoundingClientRect().top<innerHeight+2500){
    const a=await chercher(b+1);if(+flux.lastElementChild.dataset.n!==b)continue;flux.append(a);bords()}}
  catch(x){continu=false;pied.hidden=false;bas.replaceChildren();haut.replaceChildren()}
  occupe=false}
 async function avant(){const x=flux.firstElementChild,y=x.getBoundingClientRect().top,a=await chercher(+x.dataset.n-1);
  flux.prepend(a);bords();scrollBy(0,x.getBoundingClientRect().top-y);suivre()}
 async function ouvrir(n,q){fermer();
  try{if(!art(n)){const a=await chercher(n);pret=false;flux.replaceChildren(a)}}catch(x){location.href=n+'.html'+(q?'#m'+q.d:'');return}
  courant=n;bords();try{history.replaceState(null,'',n+'.html')}catch(x){}
  if(q){aller(q);await remplir();aller(q)}else scrollTo(0,scrollY+art(n).getBoundingClientRect().top-hb()-8);
  pret=true;suivre();garder();remplir()}
 // sommaire par-dessus la page
 let masque;
 function fermer(){if(masque){masque.remove();masque=null;document.body.classList.remove('bloque')}}
 async function sommaire(){let doc;
  try{const r=await fetch('index.html');if(!r.ok)throw 0;doc=new DOMParser().parseFromString(await r.text(),'text/html')}catch(x){location.href='index.html';return}
  fermer();masque=el('div','','masque');const f=el('div','','tiroir ltoc'),t=el('div','','entete'),m=el('div','','mq'),fiche=el('a','Fiche','btn');
  fiche.href='index.html';t.append(el('b','Sommaire'),fiche,bouton('✕ Fermer',fermer,'btn'));
  const s=document.importNode(doc.querySelector('.ltoc'),true);s.querySelector('h2')?.remove();
  const lus=etat().lus;s.querySelectorAll('li').forEach(li=>{const n=+li.id.slice(1);li.removeAttribute('id');if(lus.includes(n))li.classList.add('lu');
   if(n===courant)li.classList.add('ici');li.querySelector('a').onclick=v=>{v.preventDefault();ouvrir(n)};
   const L=(PV.chap[d.fic]||{})[n];if(L){const a=el('a','＋'+L.length,'plus-li');a.href='../'+L[0][0]+'/'+L[0][1]+'.html';
    a.title=L.length+(L.length>1?' extras':' extra')+' avec ce chapitre : '+L[0][2];li.classList.add('avec-extras');li.append(a)}});
  listeMarques(m,q=>ouvrir(q.c,q));f.append(t,m,...s.childNodes);masque.append(f);masque.onclick=v=>{if(v.target===masque)fermer()};
  document.body.append(masque);document.body.classList.add('bloque');f.querySelector('.ici')?.scrollIntoView({block:'center'})}
 addEventListener('keydown',v=>{if(v.key==='Escape')fermer()});
 const changer=p=>{const q=ici();regler(p);aller(q);garder()};
 const so=bouton('☰ Sommaire',sommaire,'btn');
 barre.append(ou,so,bouton('A−',()=>changer(-10)),bouton('A+',()=>changer(10)),
  bouton('🔖 Marquer',b=>{const e=etat();e.marques=[{c:courant,...ici(),titre:nomDe(art(courant)),d:Date.now()},...e.marques].slice(0,60);
   noter(k,e);b.textContent='🔖 Ajouté';setTimeout(()=>b.textContent='🔖 Marquer',1500)}));
 if(CATALOGUE.find(f=>f.slug===d.fic))barre.append(boutonFond());
 barre.append(jauge);page.prepend(barre);regler(0);ou.textContent=nomDe(premier);
 history.scrollRestoration='manual';
 addEventListener('load',async()=>{const h=location.hash,e=etat(),ps=paras();let q=null;
  if(h==='#reprise')q=e.pos[courant];else if(h.startsWith('#m'))q=e.marques.find(x=>x.d===+h.slice(2));
  else if(h.startsWith('#q=')){const plat=t=>t.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase().replace(/’/g,"'"),m=plat(decodeURIComponent(h.slice(3))),i=ps.findIndex(p=>plat(p.textContent).includes(m));if(i>=0){ps[i].classList.add('hit');q={i,f:0}}}
  else if(performance.getEntriesByType('navigation')[0]?.type!=='navigate')q=e.pos[courant];
  bords();if(q){aller(q);await remplir();aller(q)}
  setTimeout(()=>{pret=true;suivre();const e=etat();e.dernier=courant;if(!e.lus.includes(courant))e.lus.push(courant);noter(k,e);remplir()},100)});
 addEventListener('scroll',()=>{if(!pret)return;suivre();remplir();clearTimeout(minuteur);minuteur=setTimeout(garder,250)},{passive:true});
 addEventListener('pagehide',()=>{if(pret)garder()});
}else{regler(0);stickers(document);
 {const f0=CATALOGUE.find(x=>x.slug===d.fic),S=f0&&f0.titre.split(' – ')[0],fr=f0?CATALOGUE.filter(x=>!x.cache&&x.slug!==d.fic&&x.titre.split(' – ')[0]===S):[],
  rg=f=>{const s=f.titre.split(' – ')[1]||'',n=+(s.match(/\d+/)||[0])[0];return (/extra/i.test(s)?3000:s.startsWith('Tome')?0:s.startsWith('Spin')?1000:2000)+n};
  if(fr.length){const z=el('div','','autres');z.append(el('b','Autres tomes :'));fr.sort((a,b)=>rg(a)-rg(b)).forEach(f=>{const a=el('a',f.titre.split(' – ')[1]||f.titre,'btn');a.href='../'+f.slug+'/index.html';z.append(a)});
   {const t=document.querySelector('.fiche .texte'),l=t&&t.querySelector('.liens-impr,.liens-fic');if(t)l?t.insertBefore(z,l):t.append(z)}}}
// tomes extras : bouton vers le tome extra et pastilles « ＋N » dans le sommaire ; dans un tome extra, d'où il vient
 {const t=document.querySelector('.fiche .texte'),l=t&&t.querySelector('.liens-impr,.liens-fic'),mettre=z=>l?t.insertBefore(z,l):t.append(z),
  E=Object.entries(PV.extras).filter(([s,x])=>x.de.includes(d.fic)&&CATALOGUE.find(y=>y.slug===s)?.cache),Y=PV.extras[d.fic];
  if(t&&E.length){let z=t.querySelector('.autres');const neuf=!z;if(neuf){z=el('div','','autres');z.append(el('b','Autres tomes :'))}
   E.forEach(([s])=>{const a=el('a','Tome extra','btn');a.href='../'+s+'/index.html';z.append(a)});if(neuf)mettre(z)}
  if(t&&Y){const z=el('div','','autres');z.append(el('b','À lire en parallèle de :'));Y.de.forEach(s=>{const f=CATALOGUE.find(y=>y.slug===s);if(!f)return;const a=el('a',f.titre,'btn');a.href='../'+s+'/index.html';z.append(a)});mettre(z)}
  const C=PV.chap[d.fic]||{};
  document.addEventListener('click',e=>{if(!e.target.closest('.avec-extras'))document.querySelectorAll('.paves-pop').forEach(x=>x.hidden=true)});
  for(const n in C){const li=document.getElementById('c'+n);if(!li)continue;const b=el('button','＋'+C[n].length,'plus-li'),p=el('div','','paves-pop');b.type='button';
   b.title=C[n].length+(C[n].length>1?' extras':' extra')+' avec ce chapitre';b.setAttribute('aria-expanded','false');p.hidden=true;
   C[n].forEach(x=>{const a=el('a',x[2]);a.href='../'+x[0]+'/'+x[1]+'.html';p.append(a)});
   b.onclick=e=>{e.preventDefault();const o=p.hidden;document.querySelectorAll('.paves-pop').forEach(y=>y.hidden=true);p.hidden=!o;b.setAttribute('aria-expanded',String(o))};
   li.classList.add('avec-extras');li.append(b,p)}
  if(Y)document.querySelectorAll('.ltoc h3,.ltoc h4').forEach(h=>{let u=h.nextElementSibling;while(u&&u.tagName!=='UL')u=u.nextElementSibling;const li=u&&u.querySelector('li'),q=li&&Y.p[+li.id.slice(1)];
   if(q){const a=el('a','↩ chapitre','vers-chap');a.href='../'+q[0]+'/'+q[1]+'.html';h.append(' ',a)}})}
const e=etat(),b=document.querySelector('progress');b.value=e.lus.filter(n=>n<=b.max).length;
 e.lus.forEach(n=>document.getElementById('c'+n)?.classList.add('lu'));
 if(e.dernier&&e.dernier<=b.max){const a=document.getElementById('reprendre');a.href=e.dernier+'.html#reprise';a.hidden=false;document.getElementById('debut').classList.remove('plein')}
 // nom de l'auteur : sa fiche par-dessus la page
 {const f0=CATALOGUE.find(x=>x.slug===d.fic),p=document.querySelector('.fiche .auteur'),noms=f0?(f0.auteurs||[f0.auteur]).filter(a=>a!=='XXX'):[];
  let masque;const fermer=()=>{if(masque){masque.remove();masque=null;document.body.classList.remove('bloque')}};
  const ouvrir=n=>{fermer();masque=el('div','','masque');const f=el('div','','tiroir'),t=el('div','','entete');
   t.append(el('b','Auteur'),bouton('✕ Fermer',fermer,'btn'));
   f.append(t,carteAuteur(n,VISIBLES.filter(x=>(x.auteurs||[x.auteur]).includes(n)),'../../'));
   masque.append(f);masque.onclick=v=>{if(v.target===masque)fermer()};document.body.append(masque);document.body.classList.add('bloque')};
  if(p&&noms.length){p.textContent='par ';noms.forEach((n,i)=>{if(i)p.append(i===noms.length-1?' et ':', ');p.append(bouton(n,()=>ouvrir(n),'nom-auteur'))})}
  addEventListener('keydown',v=>{if(v.key==='Escape')fermer()})}
 listeMarques(document.getElementById('marques'));addEventListener('pageshow',v=>{if(v.persisted)location.reload()})}
