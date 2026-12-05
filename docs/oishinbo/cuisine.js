(()=>{const $=id=>document.getElementById(id),P=new URLSearchParams(location.search);
const el=(t,txt,c)=>{const e=document.createElement(t);if(txt)e.textContent=txt;if(c)e.className=c;return e};
const net=s=>s.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const M=MANGAS.find(m=>m.cle===P.get('manga'))||MANGAS[0],R=[...M.recettes].sort((a,b)=>a.nom.localeCompare(b.nom,'fr'));
const CHAMPS=[['pays','Tous les pays'],['saveur','Sucré et salé'],['familles','Toutes les familles'],['tome','Tous les tomes'],['episode','Tous les épisodes'],['type','Tous les types'],['etiquettes','Toutes les étiquettes']];
const val=(r,k)=>[].concat(r[k]||[]).filter(Boolean),sel={};
$('titre').textContent=M.titre;$('bmenu').onclick=()=>document.body.classList.toggle('menu');
$('theme').onclick=()=>{const r=document.documentElement,s=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme:dark)').matches;r.dataset.theme=s?'light':'dark';try{localStorage.setItem('theme',r.dataset.theme)}catch(e){}};
for(const m of MANGAS){const a=el('a',m.titre,'btn'+(m===M?' on':''));a.href='?manga='+m.cle;$('onglets').append(a);
 const n=el('a',m.titre,m===M?'on':'');n.href=a.href;n.append(el('em',String(m.recettes.length)));$('nav').append(n)}
for(const [k,tous] of CHAMPS){const v=[...new Set(R.flatMap(r=>val(r,k)))].sort((a,b)=>a.localeCompare(b,'fr',{numeric:true}));if(!v.length)continue;
 const s=el('select');s.setAttribute('aria-label',tous);s.add(new Option(tous,''));
 v.forEach(x=>s.add(new Option(k==='tome'?'Tome '+x:k==='episode'?'Épisode '+x+' (anime)':x,x)));s.onchange=()=>{sel[k]=s.value;liste()};$('filtres').append(s)}
const lettre=r=>net(r.nom)[0].toUpperCase();
function liste(){const q=net($('q').value.trim()),l=R.filter(r=>Object.entries(sel).every(([k,v])=>!v||val(r,k).includes(v))&&(!q||net(JSON.stringify(r)).includes(q)));
 $('compte').textContent=l.length+' fiche'+(l.length>1?'s':'');$('liste').replaceChildren();$('lettres').replaceChildren();let c,g;
 for(const r of l){if(lettre(r)!==c){c=lettre(r);const h=el('h2',c);h.id='l-'+c;g=el('div','','grille');$('liste').append(h,g);const b=el('button',c);b.onclick=()=>h.scrollIntoView();$('lettres').append(b)}
  const b=el('button','','carte'),v=el('div',r.image?'':(r.japonais||r.nom).slice(0,2),'cv'),i=el('div','','infos'),t=el('div');
  if(r.image){const im=el('img');im.src=r.image;im.alt='';v.append(im)}
  [...r.saveur,...r.familles].forEach(x=>t.append(el('span',x,'tag')));i.append(el('h3',r.nom),el('p',r.resume),t);b.append(v,i);b.onclick=()=>location.hash=r.id;g.append(b)}}
function texte(dest,s){let l;for(const x of (s||'').split('\n')){let m;if(m=x.match(/^###\s+(.*)/)){dest.append(el('h3',m[1]));l=null}
 else if(m=x.match(/^(-|\d+\.)\s+(.*)/)){const t=m[1]==='-'?'UL':'OL';if(!l||l.tagName!==t){l=el(t);dest.append(l)}l.append(el('li',m[2]))}
 else if(x.trim()){dest.append(el('p',x));l=null}}}
let fond;
function fiche(){fond?.remove();fond=null;document.body.classList.remove('bloque');const r=R.find(r=>r.id===decodeURIComponent(location.hash.slice(1)));if(!r)return;
 fond=el('div','','masque');const t=el('div','','tiroir'),h=el('div','','entete'),x=el('button','✕ Fermer','btn');t.setAttribute('role','dialog');
 const fermer=()=>{history.pushState('',document.title,location.pathname+location.search);fiche()};x.onclick=fermer;fond.onclick=e=>{if(e.target===fond)fermer()};
 h.append(el('b',r.nom),x);t.append(h);if(r.japonais)t.append(el('p',r.japonais));
 const tags=el('div');[...r.pays,...r.saveur,...r.familles,...r.etiquettes].forEach(v=>tags.append(el('span',v,'tag')));t.append(tags);
 const ou=[r.tome.length&&'Tome '+r.tome.join(', '),r.chapitre&&'chapitre '+r.chapitre,r.episode.length&&'Épisode '+r.episode.join(', ')+' de l’anime'].filter(Boolean).join(', ');
 if(ou)t.append(el('p',ou,'surnom'));if(r.image){const im=el('img','','photo');im.src=r.image;im.alt=r.nom;t.append(im)}
 t.append(el('p',r.resume));if(r.statut)t.append(el('p','Statut de la fiche : '+r.statut,'alerte'));
 for(const [nom,s] of Object.entries(r.sections)){if(nom==='Recette détaillée'){const d=el('details');d.append(el('summary',nom));texte(d,s);t.append(d)}
  else{const d=el('section','',nom==='Recette simple'?'simple':'');d.append(el('h3',nom));texte(d,s);t.append(d)}}
 fond.append(t);document.body.append(fond);document.body.classList.add('bloque');x.focus()}
$('q').oninput=liste;addEventListener('hashchange',fiche);addEventListener('popstate',fiche);addEventListener('keydown',e=>{if(e.key==='Escape'&&fond){history.pushState('',document.title,location.pathname+location.search);fiche()}});
liste();fiche()})();
