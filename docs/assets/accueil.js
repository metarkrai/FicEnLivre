const $=i=>document.getElementById(i);
function el(t,x,c){const n=document.createElement(t);if(x)n.textContent=x;if(c)n.className=c;return n}
function options(s,v){[...new Set(v)].sort((a,b)=>a.localeCompare(b,'fr')).forEach(x=>s.add(new Option(x,x)))}
function lus(f){try{return JSON.parse(localStorage.getItem('fic:'+f.slug)).lus.filter(n=>n<=f.n).length}catch(x){return 0}}
options($('auteur'),CATALOGUE.map(f=>f.auteur));options($('genre'),CATALOGUE.flatMap(f=>f.genres));
function afficher(){const t=$('q').value.toLowerCase(),a=$('auteur').value,g=$('genre').value,tri=$('tri').value;
 $('liste').replaceChildren(...CATALOGUE.filter(f=>(!a||f.auteur===a)&&(!g||f.genres.includes(g))&&(f.titre+' '+f.surnom+' '+f.auteur).toLowerCase().includes(t))
 .sort((x,y)=>x[tri].localeCompare(y[tri],'fr')||x.titre.localeCompare(y.titre,'fr'))
 .map(f=>{const l=el('a','','carte'),cv=el('div',f.couverture?'':f.titre[0],'cv'),c=el('div','','infos'),tags=el('div');l.href='fictions/'+f.slug+'/index.html';
  if(f.couverture){const i=el('img');i.src=f.couverture;i.alt='';i.loading='lazy';cv.append(i)}
  c.append(el('h3',f.surnom||f.titre),el('small',(f.surnom?f.titre+' · ':'')+'par '+f.auteur));
  f.genres.forEach(x=>tags.append(el('span',x,'tag')));c.append(tags);
  const k=lus(f),j=el('div','','jauge'),i=el('i');i.style.width=(f.n?100*k/f.n:0)+'%';j.append(i);
  c.append(el('small',k?k+' / '+f.n+' chapitres lus':(f.n||0)+' chapitres'),j);l.append(cv,c);return l}))}
['q','auteur','genre','tri'].forEach(i=>$(i).addEventListener('input',afficher));afficher();
