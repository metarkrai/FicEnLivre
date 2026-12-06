(()=>{const $=id=>document.getElementById(id),P=new URLSearchParams(location.search);
const el=(t,txt,c)=>{const e=document.createElement(t);if(txt)e.textContent=txt;if(c)e.className=c;return e};
const net=s=>s.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const M=MANGAS.find(m=>m.cle===P.get('manga'))||MANGAS[0],R=[...M.recettes].sort((a,b)=>a.nom.localeCompare(b.nom,'fr'));
const CHAMPS=[['pays','Tous les pays'],['saveur','Sucré et salé'],['familles','Toutes les familles'],['tome','Tous les tomes'],['episode','Tous les épisodes'],['type','Tous les types'],['etiquettes','Toutes les étiquettes'],['saison','Toutes les saisons'],['conservation','Conservation']];
const val=(r,k)=>[].concat(r[k]||[]).filter(Boolean),sel={};
$('titre').textContent=M.titre;$('bmenu').onclick=()=>document.body.classList.toggle('menu');
$('theme').onclick=()=>{const r=document.documentElement,s=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme:dark)').matches;r.dataset.theme=s?'light':'dark';try{localStorage.setItem('theme',r.dataset.theme)}catch(e){}};
for(const m of MANGAS){const a=el('a',m.titre,'btn'+(m===M?' on':''));a.href='?manga='+m.cle;$('onglets').append(a);
 const n=el('a',m.titre,m===M?'on':'');n.href=a.href;n.append(el('em',String(m.recettes.length)));$('nav').append(n)}
{const q=el('a','Quiz de cuisine');q.href='quiz.html';$('nav').append(q)}
const SAISONS=['printemps','été','automne','hiver','toute l\'année'];
for(const [k,tous] of CHAMPS){const v=[...new Set(R.flatMap(r=>val(r,k)))].sort(k==='saison'?(a,b)=>SAISONS.indexOf(a)-SAISONS.indexOf(b):(a,b)=>a.localeCompare(b,'fr',{numeric:true}));if(!v.length)continue;
 const s=el('select');s.setAttribute('aria-label',tous);s.add(new Option(tous,''));
 v.forEach(x=>s.add(new Option(k==='tome'?'Tome '+x:k==='episode'?'Épisode '+x+' (anime)':x,x)));s.onchange=()=>{sel[k]=s.value;liste()};$('filtres').append(s)}
const lettre=r=>net(r.nom)[0].toUpperCase();
function liste(){const q=net($('q').value.trim()),l=R.filter(r=>Object.entries(sel).every(([k,v])=>!v||val(r,k).includes(v))&&(!q||net(JSON.stringify(r)).includes(q)));
 $('compte').textContent=l.length+' fiche'+(l.length>1?'s':'');$('liste').replaceChildren();$('lettres').replaceChildren();let c,g;
 const th=R.filter(r=>r.type==='thème');if(th.length&&!q&&!Object.values(sel).some(Boolean)){const d=el('div','','renvois');th.forEach(r=>d.append(lien(r.id,r.nom)));$('liste').append(el('h2','Grands thèmes'),d)}
 for(const r of l){if(lettre(r)!==c){c=lettre(r);const h=el('h2',c);h.id='l-'+c;g=el('div','','grille');$('liste').append(h,g);const b=el('button',c);b.onclick=()=>h.scrollIntoView();$('lettres').append(b)}
  const b=el('button','','carte'),v=el('div',r.image?'':(r.japonais||r.nom).slice(0,2),'cv'),i=el('div','','infos'),t=el('div');
  if(r.image){const im=el('img');im.src=r.image;im.alt='';v.append(im)}
  [...r.saveur,...r.familles].forEach(x=>t.append(el('span',x,'tag')));const ec=utile(r.nom,r.en_clair||r.resume);i.append(el('h3',r.nom),...(ec?[el('p',ec,'enclair')]:[]),t);b.append(v,i);b.onclick=()=>location.hash=r.id;g.append(b)}}
const nomDe=id=>(R.find(r=>r.id===id)||{}).nom||id;
const lien=(id,t)=>{const a=el('a',t||nomDe(id));a.href='#'+id;return a};
function riche(tag,s){const e=el(tag);s.split(/(\[\[[^\]]+\]\])/).forEach(p=>{const m=p.match(/^\[\[([^\]|]+)(?:\|([^\]]+))?\]\]$/);e.append(m?(R.some(r=>r.id===m[1])?lien(m[1],m[2]):m[2]||m[1]):p)});return e}
function renvois(t,titre,ids){if(!ids.length)return;const d=el('section','','renvois');d.append(el('h3',titre));ids.forEach(i=>d.append(lien(i)));t.append(d)}
function texte(dest,s){let l;for(const x of (s||'').split('\n')){let m;if(m=x.match(/^###\s+(.*)/)){dest.append(el('h3',m[1]));l=null}
 else if(m=x.match(/^(-|\d+\.)\s+(.*)/)){const t=m[1]==='-'?'UL':'OL';if(!l||l.tagName!==t){l=el(t);dest.append(l)}l.append(riche('li',m[2]))}
 else if(x.trim()){dest.append(riche('p',x));l=null}}}
const mots=s=>net(s||'').split(/[^a-z0-9]+/).filter(m=>m.length>3).map(m=>m.replace(/[sx]$/,''));
const utile=(nom,t)=>{const n=new Set(mots(nom));return mots(t).some(m=>!n.has(m))?t:''};
let fond;
function fiche(){fond?.remove();fond=null;document.body.classList.remove('bloque');const r=R.find(r=>r.id===decodeURIComponent(location.hash.slice(1)));if(!r)return;
 fond=el('div','','masque');const t=el('div','','tiroir'),h=el('div','','entete'),x=el('button','✕ Fermer','btn');t.setAttribute('role','dialog');
 const fermer=()=>{history.pushState('',document.title,location.pathname+location.search);fiche()};x.onclick=fermer;fond.onclick=e=>{if(e.target===fond)fermer()};
 h.append(el('b',r.nom),x);t.append(h);
 const ec=utile(r.nom,r.en_clair);if(ec)t.append(el('p',ec,'enclair'));
 if(r.theme){const f=el('p','Thème : ','surnom');f.append(lien(r.theme));t.append(f)}
 const tags=el('div');[...r.pays,...r.saveur,...r.familles,...(r.saison||[]),...(r.conservation||[]),...r.etiquettes].forEach(v=>tags.append(el('span',v,'tag')));t.append(tags);
 const ou=[r.tome.length&&'Tome '+r.tome.join(', '),r.chapitre&&'chapitre '+r.chapitre,r.episode.length&&'Épisode '+r.episode.join(', ')+' de l’anime'].filter(Boolean).join(', ');
 if(ou)t.append(el('p',ou,'surnom'));if(r.image){const im=el('img','','photo');im.src=r.image;im.alt=r.nom;t.append(im)}
 if(r.resume&&mots(r.resume).some(m=>!mots(r.nom+' '+r.en_clair).includes(m)))t.append(el('p',r.resume));
 for(const [nom,s] of Object.entries(r.sections)){if(nom==='Lexique')continue;if(nom==='Recette détaillée'){const d=el('details');d.append(el('summary','Pour aller plus loin'));texte(d,s);t.append(d)}
  else{const d=el('section','',nom==='Recette simple'?'simple':'');d.append(el('h3',nom==='Recette simple'?'La recette':nom));texte(d,s);t.append(d)}}
 if((r.planches||[]).length){const d=el('section','','planches');d.append(el('h3','En images'));r.planches.forEach((p,n)=>{const f=el('figure'),im=el('img');im.src=p.src;im.alt=p.legende;im.loading='lazy';f.append(im);if(p.legende)f.append(el('figcaption',(n+1)+'. '+p.legende));d.append(f)});t.append(d)}
 renvois(t,'Dans ce thème',R.filter(x=>x.theme===r.id).map(x=>x.id));
 renvois(t,'Voir aussi',r.liens.filter(i=>i!==r.theme&&!R.some(x=>x.id===i&&x.theme===r.id)));renvois(t,'Fiches qui en parlent',R.filter(x=>x.liens.includes(r.id)&&!r.liens.includes(x.id)&&x.theme!==r.id&&x.id!==r.theme).map(x=>x.id));
 const jp=el('section','','japonais');jp.append(el('h3','Noms et japonais'));
 const noms=el('dl','','noms');for(const [k,lib] of [['japonais','Japonais'],['romaji','Romaji'],['litteral','Mot à mot'],['anglais','Anglais'],['francais','Français'],['autres_noms','Aussi']]){let v=r[k];if(k==='litteral'){v=utile(r.nom+' '+r.en_clair+' '+(r.francais||''),v);if(v)v=v.replace(/^«\s*([^»]*)»$/,'$1')}if(k==='francais'&&v&&net(v)===net(r.nom))v='';if(v)noms.append(el('dt',lib),el('dd',v))}
 if(noms.children.length)jp.append(noms);if(r.sections.Lexique){jp.append(el('h4','Petit lexique'));texte(jp,r.sections.Lexique)}if(jp.children.length>1)t.append(jp);
 if(r.statut)t.append(el('p','Fiche non vérifiée, recette non testée.','surnom'));
 fond.append(t);document.body.append(fond);document.body.classList.add('bloque');x.focus()}
$('q').oninput=liste;addEventListener('hashchange',fiche);addEventListener('popstate',fiche);addEventListener('keydown',e=>{if(e.key==='Escape'&&fond){history.pushState('',document.title,location.pathname+location.search);fiche()}});
liste();fiche()})();
