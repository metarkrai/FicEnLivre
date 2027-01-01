const $=i=>document.getElementById(i);
function el(t,x,c){const n=document.createElement(t);if(x)n.textContent=x;if(c)n.className=c;return n}
function options(s,v){[...new Set(v)].sort((a,b)=>a.localeCompare(b,'fr')).forEach(x=>s.add(new Option(x,x)))}
function lus(f){try{return JSON.parse(localStorage.getItem('fic:'+f.slug)).lus.filter(n=>n<=f.n).length}catch(x){return 0}}
const auts=f=>f.auteurs||[f.auteur];options($('auteur'),VISIBLES.flatMap(f=>auts(f).filter(a=>a!=='XXX')));options($('genre'),VISIBLES.flatMap(f=>f.genres));options($('univers'),VISIBLES.flatMap(f=>f.univers||[]));
const ORDRE=['en-cours','hiatus','terminee','incomplete','arretee'],rs=f=>{const i=ORDRE.indexOf(f.statut);return i<0?ORDRE.length:i};
ORDRE.forEach(s=>{const f=VISIBLES.find(f=>f.statut===s);if(f)$('statut').add(new Option(f.statut_nom,s))});
const P=new URLSearchParams(location.search);for(const k of ['q','auteur','genre','univers','statut','tri'])if(P.get(k))$(k).value=P.get(k);
const plat=t=>t.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/’/g,"'");
const VUS={f:true,r:true},PLIE={f:false,r:false},genreDe=f=>f.risitas?'r':'f';
function filtrees(mot=true){const t=plat($('q').value),m=mot?plat($('mot').value.trim()):'',a=$('auteur').value,g=$('genre').value,u=$('univers').value,tri=$('tri').value,st=$('statut').value;
 return VISIBLES.filter(f=>VUS[genreDe(f)]&&(!st||f.statut===st||(f.aussi||[]).some(x=>x[0]===st))&&(!a||auts(f).includes(a))&&(!g||f.genres.includes(g))&&(!u||(f.univers||[]).includes(u))&&plat(f.titre+' '+f.surnom+' '+auts(f).join(' ')).includes(t)&&plat(f.titre+' '+f.surnom+' '+auts(f).join(' ')).includes(m))
 .sort((x,y)=>(tri==='statut'?rs(x)-rs(y):x[tri].localeCompare(y[tri],'fr'))||x.titre.localeCompare(y.titre,'fr'))}
function bouton(t,url,c){const a=el(url?'a':'span',t,'btn '+c);if(url)a.href=url;return a}
const serie=f=>f.titre.split(' – ')[0],ouvertes=new Set();
const rang=f=>{const s=f.titre.split(' – ')[1]||'',n=+(s.match(/\d+/)||[0])[0];return (/extra/i.test(s)?3000:s.startsWith('Tome')?0:s.startsWith('Spin')?1000:2000)+n};
function afficher(){const l=filtrees(),parSerie=v=>{const G=new Map();v.forEach(f=>{if(!G.has(serie(f)))G.set(serie(f),[]);G.get(serie(f)).push(f)});return G},
 G=parSerie(l.filter(f=>!f.risitas)),GR=parSerie(l.filter(f=>f.risitas));
 $('compte').textContent='('+G.size+')';$('compte-r').textContent='('+GR.size+')';
 for(const [k,t,z] of [['f','titre-f','liste'],['r','titre-r','liste-r']]){const b=$(t).firstChild;$(t).hidden=!VUS[k];$(z).hidden=!VUS[k]||PLIE[k];b.setAttribute('aria-expanded',!PLIE[k]);b.querySelector('i').textContent=PLIE[k]?'▸':'▾'}
 const courte=f=>{const base='fictions/'+f.slug+'/',k=lus(f),d=el('div','','carte courte'),t=el('div','','ligne'),h=el('h3'),n=el('a',f.surnom||f.titre),tags=el('div'),r=el('div','','ligne');
  n.href=base+'index.html';h.append(n);t.append(h,el('small','par '+f.auteur));if(f.badge)t.append(el('span',f.badge.toUpperCase(),'bandeau '+f.badge));
  tags.append(el('span','Risitas','tag risitas'));if(f.statut)tags.append(el('span',f.statut_nom,'tag statut '+f.statut));(f.univers||[]).forEach(x=>tags.append(el('span','Univers : '+x,'tag univers')));f.genres.forEach(x=>tags.append(el('span',x,'tag')));
  const pdf=bouton('PDF',f.pdf,f.pdf?'':'off');if(!f.pdf)pdf.title='Lien pas encore ajouté';
  r.append(el('small',k?k+' / '+f.n+' chapitres lus':f.n+' chapitres'),bouton('Lire',base+(k?'index.html':'1.html'),'plein'),pdf);d.append(t,tags,r);return d};
 const carte=(f,b=f.badge)=>{if(f.risitas)return courte(f);const base='fictions/'+f.slug+'/',k=lus(f),d=el('div','','carte'),cv=el('a',f.couverture?'':f.titre[0],'cv'),c=el('div','','infos'),h=el('h3'),n=el('a',f.surnom||f.titre),tags=el('div'),r=el('div','','row');
  cv.href=n.href=base+'index.html';if(f.couverture){const i=el('img');i.src=f.mini||f.couverture;i.alt='';i.loading='lazy';cv.append(i)}if(b)cv.append(el('span',b.toUpperCase(),'bandeau '+b));h.append(n);
  c.append(h,el('small',(f.surnom?f.titre+' · ':'')+'par '+f.auteur+(auts(f).length>1||auts(f)[0]!==f.auteur?' ('+auts(f).join(', ')+')':'')),el('small',k?k+' / '+f.n+' chapitres lus':f.n+' chapitres'));
  if(f.statut)tags.append(el('span',f.statut_nom,'tag statut '+f.statut));(f.aussi||[]).forEach(x=>tags.append(el('span',x[1],'tag statut '+x[0])));(f.univers||[]).forEach(x=>tags.append(el('span','Univers : '+x,'tag univers')));f.genres.forEach(x=>tags.append(el('span',x,'tag')));if(tags.childElementCount)c.append(tags);
  const j=el('div','','jauge'),i=el('i');i.style.width=(f.n?100*k/f.n:0)+'%';j.append(i);
  const pdf=bouton('PDF',f.pdf,f.pdf?'':'off');if(!f.pdf)pdf.title='Lien pas encore ajouté';
  r.append(bouton('Lire',base+(k?'index.html':'1.html'),'plein'),pdf);c.append(j,r);d.append(cv,c);return d};
 const cartes=S=>[...S].map(([nom,v])=>{v.sort((a,b)=>rang(a)-rang(b));const premier=carte(v[0],v[0].badge||(v.slice(1).some(f=>f.badge)?'up':undefined)),L=typeof LIENS==='undefined'?null:LIENS[nom];
  if(v.length<2&&!L)return premier;const z=el('div','','serie'),suite=el('div','','suite');z.append(premier);
  if(L){const a=el('a',L.texte,'lien-serie');a.href=L.url;a.target='_blank';a.rel='noopener';z.append(a)}
  if(v.length>1){const b=el('button','','btn plus'),n=v.length-1,maj=()=>{const o=ouvertes.has(nom);b.textContent=(o?'− Replier':'+ '+n+(n>1?' autres tomes':' autre tome'));b.setAttribute('aria-expanded',o);
     suite.replaceChildren(...(o?v.slice(1).map(f=>carte(f)):[]))};
   b.type='button';b.onclick=()=>{ouvertes.has(nom)?ouvertes.delete(nom):ouvertes.add(nom);maj()};maj();z.append(b,suite)}
  return z});
 $('liste').replaceChildren(...cartes(G));$('liste-r').replaceChildren(...cartes(GR));
 // entrées hors fictions (fiches/extras.json), toujours en dernier
 const X=(typeof EXTRAS==='undefined'?[]:EXTRAS).filter(x=>VUS.f&&!$('statut').value&&!$('auteur').value&&!$('genre').value&&!$('univers').value&&plat(x.titre+' '+x.texte).includes(plat($('q').value))&&plat(x.titre+' '+x.texte).includes(plat($('mot').value.trim())));
 X.forEach(x=>{const d=el('div','','carte extra'),duo=el('div','','extra-duo'),c=el('div','','infos'),h=el('h3',x.titre),r=el('div','','row');
  (x.liens||[{nom:'Ouvrir',url:x.url,couverture:x.couverture}]).forEach(l=>{const cv=el('a','','cv'),i=el('img');cv.href=l.url;cv.title=l.nom;i.src=l.couverture;i.alt=l.nom;i.loading='lazy';cv.append(i);duo.append(cv);r.append(bouton(l.nom,l.url,'plein'))});
  c.append(h,el('small',x.texte),r);d.append(duo,c);$('liste').append(d)});
 if(VUS.f&&!G.size&&!X.length)$('liste').append(el('p','Aucune fiction ne correspond.'));
 if(VUS.r&&!GR.size)$('liste-r').append(el('p','Aucun risitas ne correspond.'));$('aucun-type').hidden=VUS.f||VUS.r}
['f','r'].forEach(k=>{const b=$('voir-'+k);b.onclick=()=>{VUS[k]=!VUS[k];b.classList.toggle('plein',VUS[k]);b.setAttribute('aria-pressed',VUS[k]);afficher();if($('mot').value.trim())chercherTitres()};
 $('titre-'+k).firstChild.onclick=()=>{PLIE[k]=!PLIE[k];afficher()}});
['q','mot','auteur','genre','univers','statut','tri'].forEach(i=>$(i).addEventListener('input',afficher));
const ouvrirF=o=>{$('filtres').hidden=!o;$('plusf').textContent=o?'−':'+';$('plusf').setAttribute('aria-expanded',o)};
$('plusf').onclick=()=>ouvrirF($('filtres').hidden);ouvrirF(['auteur','genre','univers','statut'].some(k=>$(k).value));
$('q').form.onsubmit=e=>e.preventDefault();afficher();
let titres;
function chargerTitres(){return titres||(titres=new Promise((ok,non)=>{const x=document.createElement('script');x.src='assets/titres.js';x.onload=ok;x.onerror=non;document.head.append(x)}))}
// recherche sur les titres seulement : fictions, arcs, parties, chapitres (pas dans le texte)
function chercherTitres(){const m=plat($('mot').value.trim()),z=$('trouves');if(m.length<2){z.replaceChildren();return}
 chargerTitres().then(()=>{const r=[];let total=0;
  for(const f of filtrees(false))for(const [n,titre,gs] of TITRES[f.slug]||[]){
   const g=gs.find(x=>plat(x).includes(m)),t=plat(titre).includes(m);if(!t&&!g)continue;
   if(!t&&r.some(y=>y.f===f&&y.g===g))continue;
   total++;if(r.length<80)r.push({f,n,g,lib:t?titre:g,ctx:t?gs.join(' › '):gs.slice(0,gs.indexOf(g)).join(' › ')})}
  z.replaceChildren(el('h2',total?'Dans les sommaires : '+total+' résultat(s)'+(total>80?', 80 affichés':''):'Dans les sommaires : aucun résultat','sec'),...r.map(y=>{const a=el('a'),p=el('span',(y.ctx?y.ctx+' › ':'')+y.lib);a.href='fictions/'+y.f.slug+'/'+y.n+'.html';a.append(el('b',y.f.surnom||y.f.titre),p);return a}))
 }).catch(()=>z.replaceChildren(el('p','Recherche indisponible.')))}
$('recherche').onsubmit=e=>{e.preventDefault();chercherTitres()};$('mot').addEventListener('input',chercherTitres);
if(location.hash==='#recherche')$('mot').focus();
addEventListener('hashchange',()=>{if(location.hash==='#recherche')$('mot').focus()});
