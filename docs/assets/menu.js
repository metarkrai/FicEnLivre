// fiche d'un auteur : page « Auteurs » et fenêtre ouverte depuis une fiction
function carteAuteur(n,fs,R){const A=typeof AUTEURS==='undefined'?{}:AUTEURS;
 const el=(t,x,c)=>{const e=document.createElement(t);if(x)e.textContent=x;if(c)e.className=c;return e},lien=(x,t)=>{const a=el('a',t);a.href=x;return a},
  chez=x=>/^(https?:|data:)/.test(x)?x:R+x,fiche=f=>chez('fictions/'+f.slug+'/index.html'),
  rg=f=>{const s=f.titre.split(' – ')[1]||'',n=+(s.match(/\d+/)||[0])[0];return (/extra/i.test(s)?3000:s.startsWith('Tome')?0:s.startsWith('Spin')?1000:2000)+n};
 const d=el('div','','panel auteur-carte'),gc=el('div','','gauche'),av=el('div','','av'),mi=el('div','','minis'),a=A[n]||{},c=el('div'),ul=el('ul');
 if(a.avatar){const i=el('img');i.src=chez(a.avatar);i.alt='';i.loading='lazy';av.append(i)}else av.textContent=n.replace(/[^\p{L}\p{N}]/gu,'')[0]||'?';
 c.append(el('h3',n));if(a.infos)c.append(el('p',a.infos));
 const S=new Map();fs=[...fs].sort((x,y)=>x.titre.localeCompare(y.titre,'fr'));
 fs.forEach(f=>{const k=f.titre.split(' – ')[0];if(!S.has(k))S.set(k,[]);S.get(k).push(f)});
 S.forEach((v,k)=>{v.sort((x,y)=>rg(x)-rg(y));const li=el('li');
  if(v.length===1&&!v[0].titre.includes(' – ')){const x=lien(fiche(v[0]),v[0].titre);x.className='seul';li.append(x)}
  else{li.append(el('b',k));v.forEach(f=>{const x=lien(fiche(f),f.titre.split(' – ')[1]||f.titre);x.className='t';li.append(x)})}
  ul.append(li)});
 fs.forEach(f=>{if(f.couverture){const x=lien(fiche(f)),i=el('img');i.src=chez(f.mini||f.couverture);i.alt=f.titre;i.title=f.titre;i.loading='lazy';x.append(i);mi.append(x)}});
 const w=el('div','','repli');w.append(ul);c.append(w);
 {const b=el('button','Tout voir','btn plus-auteur');b.type='button';b.hidden=true;let vu=false,o=false;
  const mm=[...mi.children],maj=()=>{w.classList.toggle('ferme',!o);mm.forEach((x,i)=>x.hidden=!o&&i>=6);b.textContent=o?'− Replier':'+ Tout voir';b.setAttribute('aria-expanded',o)};
  b.onclick=()=>{o=!o;maj()};c.append(b);
  new ResizeObserver(()=>{if(vu||!w.clientHeight)return;vu=true;if(w.scrollHeight>230){b.hidden=false;maj()}}).observe(w)}
 const sp=(typeof SPINOFFS==='undefined'?[]:SPINOFFS).filter(x=>x.a===n),C=typeof CATALOGUE==='undefined'?[]:CATALOGUE;
 if(sp.length){const dt=el('details','','spins'),sm=el('summary','Spin-offs ('+sp.length+')'),u2=el('ul');
  sp.forEach(x=>{const f=C.find(y=>y.slug===x.s),li=el('li'),t=lien(chez('fictions/'+x.s+'/'+x.n+'.html'),x.t);li.append(el('span','spin-off','tag-spin'),t);if(f)li.append(el('small',' dans '+f.titre));u2.append(li)});
  dt.append(sm,u2);c.append(dt)}
 if(a.lien){const p=el('p'),x=lien(a.lien,'Page JVFlux');x.target='_blank';x.rel='noopener';p.append(x);c.append(p)}
 (a.liens||[]).forEach(([t,u])=>{const p=el('p'),x=lien(u,t);x.target='_blank';x.rel='noopener';p.append(x);c.append(p)});
 gc.append(av,mi);d.append(gc,c);return d}

// message d'accueil : une seule fois par navigateur
(function(){try{if(localStorage.getItem('accueil-vu'))return}catch(e){}
const f=document.createElement('div');f.id='bienvenue';f.setAttribute('role','dialog');f.setAttribute('aria-modal','true');
f.innerHTML='<div class="bv-boite"><h2>Bienvenue sur le github du projet FicEnLivre !</h2>'
+'<p><b>Nouveauté de cette page :</b> toutes les fictions sont maintenant lisibles directement depuis votre navigateur ! Dans leur version remise en forme, avec sommaire, 0 stickers morts, musiques d’ambiance intégrées, couvertures, et tout le toutim qui fait plaisir quand on profite d’un contenu écrit de qualité.</p>'
+'<p>Vous trouverez à votre gauche dans le menu différentes sections sur le projet, l’impression de pdf en livre, la liste d’auteurs, ainsi qu’un extra de ma part sur mes deux mangas de cuisine favoris (Yakitate ! Japan ! et Oishinbo).</p>'
+'<p>Je vous souhaite une bonne lecture.</p><button type="button" class="btn bv-ok">C’est parti !</button></div>';
function fermer(){try{localStorage.setItem('accueil-vu','1')}catch(e){}f.remove()}
f.addEventListener('click',e=>{if(e.target===f||e.target.classList.contains('bv-ok'))fermer()});
document.addEventListener('keydown',e=>{if(e.key==='Escape'&&f.isConnected)fermer()});
document.body.appendChild(f);f.querySelector('.bv-ok').focus()})();
(()=>{const R=document.body.dataset.racine,nav=document.getElementById('nav'),P=new URLSearchParams(location.search),moi=document.body.dataset.fic;
document.getElementById('bmenu').onclick=()=>document.body.classList.toggle('menu');
const voile=document.createElement('div');voile.id='voile';document.body.append(voile);
const ferme=()=>document.body.classList.remove('menu');voile.onclick=ferme;addEventListener('keydown',e=>{if(e.key==='Escape')ferme()});
document.getElementById('bmenu').onclick=()=>{nav.style.top=Math.max(8,64-scrollY)+'px';document.body.classList.toggle('menu')};
function lien(ico,texte,url,actif){const a=document.createElement('a'),i=document.createElement('span');a.href=R+url;if(ico[0]==='<')i.innerHTML=ico;else i.textContent=ico;a.append(i,texte);if(actif)a.className='on';ou.append(a)}
let ou=nav;function bloc(c){ou=document.createElement('div');ou.className='bloc'+(c?' '+c:'');nav.append(ou)}
function titre(t){const b=document.createElement('b');b.textContent=t;nav.append(b)}
const page=document.body.dataset.page||(moi?'':(P.get('auteur')||P.get('genre')||P.get('univers')?'':'fictions'));
const f=CATALOGUE.find(x=>x.slug===moi);
if(f){titre(f.risitas?'Ce risitas':'Cette fiction');lien('☰',document.body.dataset.chap?'Retour au sommaire':'Sommaire','fictions/'+moi+'/index.html',!document.body.dataset.chap);
 try{const d=JSON.parse(localStorage.getItem('fic:'+moi)).dernier;if(d)lien('▶','Reprendre','fictions/'+moi+'/'+d+'.html#reprise')}catch(x){}titre('Site')}
bloc('duo');
lien('ⓘ','Introduction','introduction.html',page==='introduction');
lien('⌂','Fictions','index.html',page==='fictions');
bloc();
lien('★','Nouveautés','nouveautes.html',page==='nouveautes');
bloc('duo etat');
lien('✎','Auteurs','auteurs.html',page==='auteurs');
lien('▤','État du projet','etat.html',page==='etat');
bloc('duo');
lien('◎','Univers','univers.html',page==='univers');
lien('✦','Genres','genres.html',page==='genres');
bloc();
lien('⎙','PDF imprimables','pdf.html',page==='pdf');
lien('<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 3v6a2 2 0 0 0 4 0V3M8 11v10M17 21V3c-2.5 1-4 4-4 8 0 2 1 3 4 3"/></svg>','Extra : lectures culinaires','oishinbo/index.html');
const tb=document.querySelector('.pied-rail button');if(tb){const c=tb.cloneNode(true);c.className='tbtn';nav.append(c)}
})();
