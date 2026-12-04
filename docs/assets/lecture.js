const d=document.body.dataset,k='fic:'+d.fic;
function lire(c,def){try{return JSON.parse(localStorage.getItem(c))??def}catch(x){return def}}
function noter(c,v){try{localStorage.setItem(c,JSON.stringify(v))}catch(x){}}
function etat(){return {lus:[],pos:{},marques:[],...lire(k,{})}}
let taille=lire('taille',100);
function regler(p){taille=Math.min(180,Math.max(70,taille+p));document.documentElement.style.setProperty('--z',taille/100);noter('taille',taille)}
if(d.chap){const n=+d.chap,ps=[...document.querySelectorAll('main>p')];
 const barre=document.createElement('div');barre.className='outils';
 const nom=[...document.querySelectorAll('.lecture header>*')].map(x=>x.textContent).join(' · ');
 const ou=document.createElement('span');ou.className='ou';ou.textContent=nom;
 const jauge=document.createElement('div');jauge.className='jauge';const trait=document.createElement('i');jauge.append(trait);barre.append(ou);
 const avancer=()=>{const h=document.documentElement.scrollHeight-innerHeight;trait.style.width=(h>0?Math.min(100,100*scrollY/h):100)+'%'};
 addEventListener('scroll',avancer,{passive:true});addEventListener('load',avancer);
 const bouton=(t,f)=>{const b=document.createElement('button');b.type='button';b.textContent=t;b.onclick=()=>f(b);barre.append(b)};
 // premier paragraphe visible sous la barre, et part déjà lue de ce paragraphe
 const ici=()=>{const h=barre.offsetHeight,i=Math.max(0,ps.findIndex(p=>p.getBoundingClientRect().bottom>h+1));
  const r=ps[i]?.getBoundingClientRect();return {i,f:r&&r.height?Math.max(0,(h-r.top)/r.height):0,t:(ps[i]?.textContent||'').trim().slice(0,80)}};
 const aller=q=>{let p=ps[q.i];if(q.t&&!p?.textContent.trim().startsWith(q.t))p=ps.find(x=>x.textContent.trim().startsWith(q.t))||p;
  if(p){const r=p.getBoundingClientRect();scrollTo(0,scrollY+r.top+q.f*r.height-barre.offsetHeight)}};
 const garder=()=>{const e=etat();e.dernier=n;e.pos[n]=ici();noter(k,e)};
 const changer=p=>{const q=ici();regler(p);aller(q);garder()};
 bouton('A−',()=>changer(-10));bouton('A+',()=>changer(10));
 bouton('🔖 Marquer',b=>{const e=etat();e.marques=[{c:n,...ici(),titre:nom,d:Date.now()},...e.marques].slice(0,60);
  noter(k,e);b.textContent='🔖 Ajouté';setTimeout(()=>b.textContent='🔖 Marquer',1500)});
 const so=document.createElement('a');so.className='btn';so.href='index.html';so.textContent='☰ Sommaire';barre.prepend(so);
 barre.append(jauge);document.getElementById('page').prepend(barre);regler(0);
 const e=etat();e.dernier=n;if(!e.lus.includes(n))e.lus.push(n);noter(k,e);
 let pret=false,m;history.scrollRestoration='manual';
 addEventListener('load',()=>{const h=location.hash;let q=null;
  if(h==='#reprise')q=e.pos[n];else if(h.startsWith('#m'))q=e.marques.find(x=>x.d===+h.slice(2));
  else if(h.startsWith('#q=')){const plat=t=>t.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase().replace(/’/g,"'"),m=plat(decodeURIComponent(h.slice(3))),i=ps.findIndex(p=>plat(p.textContent).includes(m));if(i>=0){ps[i].classList.add('hit');q={i,f:0}}}
  else if(performance.getEntriesByType('navigation')[0]?.type!=='navigate')q=e.pos[n];
  if(q)aller(q);setTimeout(()=>pret=true,100)});
 addEventListener('scroll',()=>{if(!pret)return;clearTimeout(m);m=setTimeout(garder,250)},{passive:true});
 addEventListener('pagehide',()=>{if(pret)garder()});
}else{regler(0);const e=etat(),b=document.querySelector('progress');b.value=e.lus.filter(n=>n<=b.max).length;
 e.lus.forEach(n=>document.getElementById('c'+n)?.classList.add('lu'));
 if(e.dernier&&e.dernier<=b.max){const a=document.getElementById('reprendre');a.href=e.dernier+'.html#reprise';a.hidden=false;document.getElementById('debut').classList.remove('plein')}
 const zone=document.getElementById('marques');
 function lister(){const l=etat().marques;zone.replaceChildren();if(!l.length)return;
  const t=document.createElement('h3');t.textContent='Marque-pages';const u=document.createElement('ul');
  l.forEach(q=>{const li=document.createElement('li'),a=document.createElement('a'),x=document.createElement('button');
   a.href=q.c+'.html#m'+q.d;a.textContent=q.titre+(q.t?' : « '+q.t+'… »':'');x.type='button';x.textContent='✕';x.title='Supprimer';
   x.onclick=()=>{const s=etat();s.marques=s.marques.filter(y=>y.d!==q.d);noter(k,s);lister()};li.append(a,' ',x);u.append(li)});
  zone.append(t,u)}
 lister();addEventListener('pageshow',v=>{if(v.persisted)location.reload()})}

document.querySelectorAll('.musique button').forEach(b=>b.onclick=()=>{
 document.querySelectorAll('.musique iframe').forEach(f=>{f.previousElementSibling.hidden=false;f.remove()});
 const f=document.createElement('iframe');
 f.src='https://www.youtube-nocookie.com/embed/'+b.dataset.v+'?autoplay=1&start='+b.dataset.t;
 f.allow='autoplay; encrypted-media';f.referrerPolicy='strict-origin-when-cross-origin';f.title='Lecteur YouTube';
 b.after(f);b.hidden=true});
