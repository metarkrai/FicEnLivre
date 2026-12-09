(()=>{const $=i=>document.getElementById(i),type=document.body.dataset.page,z=$('contenu'),A=typeof AUTEURS==='undefined'?{}:AUTEURS;
function el(t,x,c){const n=document.createElement(t);if(x)n.textContent=x;if(c)n.className=c;return n}
function lien(x,t){const a=el('a',t);a.href=x;return a}
const tri=l=>[...l].sort((a,b)=>a.localeCompare(b,'fr'));
const ligne=f=>{const li=el('li'),a=lien('fictions/'+f.slug+'/index.html'),sp=el('span');if(f.couverture){const i=el('img');i.src=f.mini||f.couverture;i.alt='';i.loading='lazy';a.append(i)}
 sp.append(f.titre);if(type!=='auteurs'){sp.append(el('br'),el('small','par '+f.auteur))}a.append(sp);li.append(a);return li};
if(type==='auteurs'){const g=new Map();CATALOGUE.forEach(f=>(f.auteurs||[f.auteur]).filter(a=>a!=='XXX').forEach(a=>{if(!g.has(a))g.set(a,[]);g.get(a).push(f)}));
 const rg=f=>{const s=f.titre.split(' – ')[1]||'',n=+(s.match(/\d+/)||[0])[0];return (s.startsWith('Tome')?0:s.startsWith('Spin')?1000:2000)+n};
 const l=el('div','','liste-cartes');tri(g.keys()).forEach(n=>{const d=el('div','','panel auteur-carte'),gc=el('div','','gauche'),av=el('div','','av'),mi=el('div','','minis'),a=A[n]||{},c=el('div'),ul=el('ul');
  if(a.avatar){const i=el('img');i.src=a.avatar;i.alt='';i.loading='lazy';av.append(i)}else av.textContent=n.replace(/[^\p{L}\p{N}]/gu,'')[0]||'?';
  const h=el('h3',n);c.append(h);if(a.infos)c.append(el('p',a.infos));
  const fs=g.get(n),S=new Map();fs.sort((x,y)=>x.titre.localeCompare(y.titre,'fr'));
  fs.forEach(f=>{const k=f.titre.split(' – ')[0];if(!S.has(k))S.set(k,[]);S.get(k).push(f)});
  S.forEach((v,k)=>{v.sort((x,y)=>rg(x)-rg(y));const li=el('li');
   if(v.length===1&&!v[0].titre.includes(' – ')){const x=lien('fictions/'+v[0].slug+'/index.html',v[0].titre);x.className='seul';li.append(x)}
   else{li.append(el('b',k));v.forEach(f=>{const x=lien('fictions/'+f.slug+'/index.html',f.titre.split(' – ')[1]||f.titre);x.className='t';li.append(x)})}
   ul.append(li)});
  fs.forEach(f=>{if(f.couverture){const x=lien('fictions/'+f.slug+'/index.html'),i=el('img');i.src=f.mini||f.couverture;i.alt=f.titre;i.title=f.titre;i.loading='lazy';x.append(i);mi.append(x)}});
  c.append(ul);
  if(a.lien){const p=el('p'),x=lien(a.lien,'Page JVFlux');x.target='_blank';x.rel='noopener';p.append(x);c.append(p)}
  gc.append(av,mi);d.append(gc,c);l.append(d)});z.append(l)}
else if(type==='univers'||type==='genres'){const cle=type==='univers'?'univers':'genre',val=f=>type==='univers'?(f.univers||[]):f.genres,g=new Map();
 CATALOGUE.forEach(f=>val(f).forEach(v=>{if(!g.has(v))g.set(v,[]);g.get(v).push(f)}));
 if(!g.size)z.append(el('p','Aucun pour le moment.','attente'));
 tri(g.keys()).forEach(n=>{const d=el('section','','groupe panel'),h=el('h2',n+' '),ul=el('ul'),fs=g.get(n);h.append(el('small','('+fs.length+')'));
  fs.sort((x,y)=>x.titre.localeCompare(y.titre,'fr')).forEach(f=>ul.append(ligne(f)));
  const p=el('p'),x=lien('index.html?'+cle+'='+encodeURIComponent(n),'Voir dans la bibliothèque');p.append(x);d.append(h,ul,p);z.append(d)})}
else if(type==='pdf'){const l=CATALOGUE.filter(f=>f.pdf);
 if(l.length){const d=el('section','','groupe panel'),ul=el('ul');d.append(el('h2','PDF disponibles'));l.forEach(f=>{const li=el('li'),a=lien(f.pdf,f.titre+' (PDF)');li.append(a);ul.append(li)});d.append(ul);z.append(d)}}
})();
