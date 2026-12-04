const $=i=>document.getElementById(i);
function el(t,x,c){const n=document.createElement(t);if(x)n.textContent=x;if(c)n.className=c;return n}
function options(s,v){[...new Set(v)].sort((a,b)=>a.localeCompare(b,'fr')).forEach(x=>s.add(new Option(x,x)))}
options($('auteur'),CATALOGUE.map(f=>f.auteur));options($('genre'),CATALOGUE.flatMap(f=>f.genres));
function afficher(){const t=$('q').value.toLowerCase(),a=$('auteur').value,g=$('genre').value,tri=$('tri').value;
 $('liste').replaceChildren(...CATALOGUE.filter(f=>(!a||f.auteur===a)&&(!g||f.genres.includes(g))&&(f.titre+' '+f.surnom+' '+f.auteur).toLowerCase().includes(t))
 .sort((x,y)=>x[tri].localeCompare(y[tri],'fr')||x.titre.localeCompare(y.titre,'fr'))
 .map(f=>{const l=el('a');l.href='fictions/'+f.slug+'/index.html';
  if(f.couverture){const i=el('img');i.src=f.couverture;i.alt='';i.loading='lazy';l.append(i)}
  l.append(el('div',f.surnom||f.titre,'g'),el('div',f.auteur));f.genres.forEach(x=>l.append(el('span',x,'tag')));return l}))}
['q','auteur','genre','tri'].forEach(i=>$(i).addEventListener('input',afficher));afficher();
