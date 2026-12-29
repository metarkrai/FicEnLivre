/* en anglais : la fiche traduite remplace la française ; le texte français reste trouvable par la recherche */
if(typeof LANGUE!=='undefined'&&LANGUE==='en'&&typeof MANGAS!=='undefined')for(const m of MANGAS)for(const r of m.recettes){const e=r.en;r.sections_fr=r.sections;r.fr_texte=[r.nom,r.en_clair].join(' ');r.en_tags=['pays','saveur','familles','saison','conservation','etiquettes'].flatMap(k=>[].concat(r[k]||[])).map(v=>tr(v)).join(' ');if(!e)continue;Object.assign(r,{nom:e.nom||r.nom,en_clair:e.en_clair||'',resume:e.resume||'',litteral:e.litteral??'',autres_noms:e.autres_noms??'',sections:e.sections,traduite:true});[...(r.planches||[]),...(r.photos||[])].forEach(p=>{if(p.en)p.legende=p.en})}
/* menu commun à toutes les pages : une rubrique par manga */
(()=>{const nav=document.getElementById('nav');if(!nav||typeof MANGAS==='undefined')return;
const T=typeof tr==='function'?tr:s=>s;
const P=new URLSearchParams(location.search),page=location.pathname.split('/').pop().replace(/\.html$/,'')||'index';
const actuel=['index','glossaire'].includes(page)?(MANGAS.find(m=>m.cle===P.get('manga'))||MANGAS[0]).cle:'oishinbo';
nav.textContent='';
for(const m of MANGAS){const t=document.createElement('b');t.textContent=m.titre;nav.append(t);
 const l=[['index','Dictionnaire','./?manga='+m.cle]];
 if(m.chapitres.length)l.push(['frise','Frise du manga','frise.html'],['dossiers','Les dossiers','dossiers.html']);
 if(m.cle==='oishinbo')l.push(['carte','Carte des produits','carte.html']);
 l.push(['glossaire','Glossaire par pays','glossaire.html?manga='+m.cle]);
 if(m.cle==='oishinbo')l.push(['quiz','Quiz de cuisine','quiz.html']);
 for(const [cle,texte,href] of l){const a=document.createElement('a');a.textContent=T(texte);a.href=href;if(cle===page&&m.cle===actuel)a.className='on';
  if(cle==='index'){const n=document.createElement('em');n.textContent=m.recettes.length;a.append(n)}
  a.addEventListener('click',()=>document.body.classList.remove('menu'));nav.append(a)}}
const rail=document.getElementById('rail'),bm=document.getElementById('bmenu');if(bm)bm.onclick=()=>document.body.classList.toggle('menu');
if(!document.getElementById('theme')){const d=document.createElement('div');d.className='pied-rail';const b=document.createElement('button');b.type='button';b.id='theme';b.textContent=T('◐ Thème clair / sombre');d.append(b);rail.append(d)}
document.getElementById('theme').onclick=()=>{const r=document.documentElement,s=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme:dark)').matches;r.dataset.theme=s?'light':'dark';try{localStorage.setItem('theme',r.dataset.theme)}catch(e){}};
})();
