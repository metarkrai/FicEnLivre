(()=>{const $=i=>document.getElementById(i),type=document.body.dataset.page,z=$('contenu'),A=typeof AUTEURS==='undefined'?{}:AUTEURS;
function el(t,x,c){const n=document.createElement(t);if(x)n.textContent=x;if(c)n.className=c;return n}
function lien(x,t){const a=el('a',t);a.href=x;return a}
const tri=l=>[...l].sort((a,b)=>a.localeCompare(b,'fr'));
const ligne=f=>{const li=el('li'),a=lien('fictions/'+f.slug+'/index.html'),sp=el('span');if(f.couverture){const i=el('img');i.src=f.mini||f.couverture;i.alt='';i.loading='lazy';a.append(i)}
 sp.append(f.titre);if(type!=='auteurs'){sp.append(el('br'),el('small','par '+f.auteur))}a.append(sp);li.append(a);return li};
if(type==='auteurs'){const g=new Map();CATALOGUE.forEach(f=>(f.auteurs||[f.auteur]).filter(a=>a!=='XXX').forEach(a=>{if(!g.has(a))g.set(a,[]);g.get(a).push(f)}));
 (typeof SPINOFFS==='undefined'?[]:SPINOFFS).forEach(x=>{if(!g.has(x.a))g.set(x.a,[])});const l=el('div','','liste-cartes');tri(g.keys()).forEach(n=>l.append(carteAuteur(n,g.get(n),'')));z.append(l)}
else if(type==='univers'||type==='genres'){const cle=type==='univers'?'univers':'genre',val=f=>type==='univers'?(f.univers||[]):f.genres,g=new Map();
 CATALOGUE.forEach(f=>val(f).forEach(v=>{if(!g.has(v))g.set(v,[]);g.get(v).push(f)}));
 if(!g.size)z.append(el('p','Aucun pour le moment.','attente'));
 tri(g.keys()).forEach(n=>{const d=el('section','','groupe panel'),h=el('h2',n+' '),ul=el('ul'),fs=g.get(n);h.append(el('small','('+fs.length+')'));
  fs.sort((x,y)=>x.titre.localeCompare(y.titre,'fr')).forEach(f=>ul.append(ligne(f)));
  const p=el('p'),x=lien('index.html?'+cle+'='+encodeURIComponent(n),'Voir dans la bibliothèque');p.append(x);d.append(h,ul,p);z.append(d)})}
else if(type==='pdf'){const l=CATALOGUE.filter(f=>f.pdf);
 if(l.length){const d=el('section','','groupe panel'),ul=el('ul');d.append(el('h2','PDF disponibles'));l.forEach(f=>{const li=el('li'),a=lien(f.pdf,f.titre+' (PDF)');li.append(a);ul.append(li)});d.append(ul);z.append(d)}}
})();
