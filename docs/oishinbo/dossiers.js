(()=>{const $=id=>document.getElementById(id),el=(t,txt,c)=>{const e=document.createElement(t);if(txt)e.textContent=txt;if(c)e.className=c;return e};
const EN=LANGUE==='en';
const M=MANGAS.find(m=>m.cle==='oishinbo'),R=new Map(M.recettes.map(r=>[r.id,r])),net=s=>s.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
const periode=t=>{const a=t.map(x=>ANNEES[x]),mi=Math.min(...a),ma=Math.max(...a);return mi===ma?String(mi):mi+'–'+ma};
let cat='';const CATS=['Culture','Santé','Société','Environnement'];
[...new Set(DOSSIERS.flatMap(d=>d.tomes))].sort((a,b)=>a-b).forEach(t=>$('dtome').add(new Option(tr('Tome ')+t+' ('+ANNEES[t]+')',t)));
function barre(){$('dcat').replaceChildren();for(const c of CATS){const b=el('button',tr(c));b.type='button';b.setAttribute('aria-pressed',cat===c);b.onclick=()=>{cat=cat===c?'':c;barre();liste()};$('dcat').append(b)}}
function liste(){const q=net($('dq').value.trim()),t=+$('dtome').value,l=DOSSIERS.filter(d=>(!cat||d.cat===cat)&&(!t||d.tomes.includes(t))&&(!q||net(d.titre+' '+d.manga+' '+d.recul+' '+d.cat+' '+tr(d.cat)).includes(q)));
 $('dcompte').textContent=l.length+(EN?(l.length>1?' files':' file'):' dossier'+(l.length>1?'s':''));$('dossiers').replaceChildren();
 for(const d of l){const s=el('details','','tome-f dossier'),h=el('summary');s.id=d.id;h.append(el('span',periode(d.tomes),'surnom'),el('br'),document.createTextNode(d.titre));s.append(h);
  const b=el('div','','recit');b.append(el('span',tr(d.cat),'tag'),el('p',(EN?'Volumes: ':'Tomes : ')+d.tomes.map(x=>x+' ('+ANNEES[x]+')').join(', '),'surnom'));
  if(d.ch.length){const p=el('p',EN?'Chapters: ':'Chapitres : ','surnom');d.ch.forEach((n,i)=>{const a=el('a',String(n));a.href='frise.html#ch'+n;p.append(i?', ':'',a)});b.append(p)}
  b.append(el('h3',EN?'In the manga':'Dans le manga'),el('p',d.manga));
  if(d.tomes.some(x=>x>19))b.append(el('p',EN?'Beyond volume 19: based on summaries and online sources, pages not yet re-read here.':'Au-delà du tome 19 : d’après des résumés et des sources en ligne, pages pas encore relues ici.','surnom'));
  if(d.recul)b.append(el('h3',EN?'Today':'Aujourd’hui'),el('p',d.recul));
  const f=d.fiches.map(i=>R.get(i)).filter(Boolean),im=[...VIGNETTES.filter(v=>v.dossier===d.id).map(v=>({id:v.fiche,image:v.src,nom:v.legende})),...f.filter(r=>r.image)].slice(0,4);
  if(im.length){const g=el('div','','images');for(const r of im){const a=el('a'),i=el('img');a.href='./#'+r.id;i.src=r.image;i.alt=r.nom;i.loading='lazy';a.append(i);g.append(a)}b.append(g)}
  if(f.length){const g=el('div','','renvois');f.forEach(r=>{const a=el('a',r.nom);a.href='./#'+r.id;g.append(a)});b.append(el('h3',EN?'Related entries':'Fiches liées'),g)}
  if(d.sources.length){const u=el('ul','','surnom');for(const [n,url] of d.sources){const li=el('li'),a=el('a',n);a.href=url;a.rel='noopener';a.target='_blank';li.append(a);u.append(li)}b.append(el('h3','Sources'),u)}
  s.append(b);$('dossiers').append(s)}}
if(EN){$('dq').placeholder='Search a topic';$('dq').setAttribute('aria-label','Search a topic');$('dtome').options[0].textContent=tr('Tous les tomes')}$('dq').oninput=liste;$('dtome').onchange=liste;barre();liste();
function viser(){const s=location.hash&&document.getElementById(location.hash.slice(1));if(s){s.open=true;s.scrollIntoView()}}addEventListener('hashchange',viser);viser()})();
