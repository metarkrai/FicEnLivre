/* carte interactive des produits : clic sur une zone → ses produits ; clic sur un produit → ses zones */
(()=>{const i=LANGUE==='en'?1:0,L=(fr,en)=>i?en:fr,racine=document.getElementById('carte');
const el=(t,txt,c)=>{const e=document.createElement(t);if(txt)e.textContent=txt;if(c)e.className=c;return e};
const svg=(t,a)=>{const e=document.createElementNS('http://www.w3.org/2000/svg',t);for(const k in a)e.setAttribute(k,a[k]);return e};
const M=MANGAS.find(m=>m.cle==='oishinbo'),FICHE=new Map(M.recettes.map(r=>[r.id,r]));
const CATS={t:[L('Terre','Land'),'🌾'],a:[L('Animaux','Animals'),'🐄'],m:[L('Mer et eau douce','Sea and fresh water'),'🐟']};
const MOIS=L('Janvier Février Mars Avril Mai Juin Juillet Août Septembre Octobre Novembre Décembre','January February March April May June July August September October November December').split(' ');
const K=Math.cos(36*Math.PI/180),oki=p=>p===47;
const xy=(c,p)=>oki(p)?[(c[0]-122.8)*K*90+20,(28.2-c[1])*90+30]:[(c[0]-128)*K*100,(46-c[1])*100];
const VUES=[['tout',L('Tout le Japon','All Japan'),[0,0,1456,1610]],['hokkaido','Hokkaidō',[900,10,560,480]],['tohoku','Tōhoku',[810,430,360,500]],['est',L('Kantō et Chūbu','Kantō and Chūbu'),[620,820,400,420]],['kansai','Kansai',[520,1000,250,270]],['ouest',L('Chūgoku et Shikoku','Chūgoku and Shikoku'),[220,990,420,320]],['kyushu','Kyūshū',[0,1150,360,360]],['okinawa','Okinawa',[190,120,220,220]]];
const etat={cats:new Set(['t','a','m']),mois:0,sel:null,vue:VUES[0],vb:VUES[0][2].slice()};
/* les boutons de région filtrent aussi les produits */
const ZONES={hokkaido:['hokkaido'],tohoku:['tohoku'],est:['kanto','chubu'],kansai:['kansai'],ouest:['chugoku','shikoku'],kyushu:['kyushu'],okinawa:['okinawa']};
const regions=s=>REGIONS.filter(r=>s.ids.includes(r.id));
/* tomes 1 à 52, lus sur la fiche ; l'ordre : terre, animaux, mer, puis alphabétique */
PRODUITS.sort((a,b)=>'tam'.indexOf(a.cat)-'tam'.indexOf(b.cat)||a.n[i].localeCompare(b.n[i],LANGUE));
PRODUITS.forEach((p,n)=>{p.k=n;if(!p.tome)p.tome=(FICHE.get(p.id)?.tome||[]).map(Number).filter(t=>t<=52)});
const nb=n=>n+' '+L(n>1?'produits':'produit',n>1?'products':'product');
const visible=p=>etat.cats.has(p.cat)&&(!etat.mois||!p.mois.length||p.mois.includes(etat.mois));
const region=pid=>REGIONS.find(r=>r.prefs.includes(pid));
const prefNom=id=>{const f=FOND.prefs.find(x=>x.id===id);return i?f.en:f.en+' ('+f.ja+')'};
const lieuxDe=s=>{if(!s)return[];const ids=Object.keys(LIEUX);
 if(s.t==='lieu')return[s.id];
 if(s.t==='pref')return ids.filter(k=>LIEUX[k].p===s.id);
 if(s.t==='region'){const r=regions(s).flatMap(x=>x.prefs);return ids.filter(k=>r.includes(LIEUX[k].p))}
 if(s.t==='mer'){const m=MERS.find(x=>x.id===s.id);return ids.filter(k=>['mer','ile'].includes(LIEUX[k].t)&&m.prefs.includes(LIEUX[k].p))}
 if(s.t==='riv')return ids.filter(k=>LIEUX[k].r===s.id);
 return PRODUITS[s.id].l};

/* barre de filtres */
const barre=el('div','','panel filtres-carte'),rc=el('div','','row'),rm=el('select'),rv=el('div','','row');
for(const [k,[n,ic]] of Object.entries(CATS)){const b=el('button',ic+' '+n,'btn cat '+k);b.type='button';b.setAttribute('aria-pressed','true');b.onclick=()=>{etat.cats.has(k)?etat.cats.delete(k):etat.cats.add(k);b.setAttribute('aria-pressed',etat.cats.has(k));dessiner()};rc.append(b)}
rm.setAttribute('aria-label',L('Mois','Month'));[L('Toute l’année','All year'),...MOIS].forEach((n,x)=>{const o=el('option',n);o.value=x;rm.append(o)});rm.onchange=()=>{etat.mois=+rm.value;dessiner()};rc.append(rm);
for(const v of VUES){const b=el('button',v[1],'btn zoom');b.type='button';b.onclick=()=>{etat.vue=v;etat.vb=v[2].slice();etat.sel=ZONES[v[0]]?{t:'region',ids:ZONES[v[0]]}:null;dessiner()};b.dataset.v=v[0];rv.append(b)}
barre.append(rc,rv);

/* le dessin */
const scene=el('div','','scene'),cadre=el('div','','cadre'),fiche=el('section','','panel zone'),bulle=el('div','','bulle');
const S=svg('svg',{role:'img','aria-label':L('Carte du Japon','Map of Japan')});cadre.append(S,bulle);scene.append(cadre,fiche);
const choisir=s=>{etat.sel=s;dessiner();if(matchMedia('(max-width:900px)').matches&&s)fiche.scrollIntoView({behavior:'smooth',block:'nearest'})};
const actif=(e,s,texte)=>{e.onclick=ev=>{ev.stopPropagation();choisir(s)};e.setAttribute('tabindex','0');e.setAttribute('aria-label',texte().split('\n')[0]);
 e.onkeydown=ev=>{if(ev.key==='Enter'||ev.key===' '){ev.preventDefault();choisir(s)}};
 e.onpointermove=ev=>{if(ev.pointerType==='touch')return;const r=cadre.getBoundingClientRect();bulle.textContent=texte();bulle.style.display='block';bulle.style.left=Math.min(ev.clientX-r.left+14,r.width-bulle.offsetWidth-4)+'px';bulle.style.top=(ev.clientY-r.top+14)+'px'};
 e.onpointerleave=()=>bulle.style.display='none'};
const gP=svg('g'),gE=svg('g'),gN=svg('g'),gL=svg('g');
S.append(svg('rect',{x:10,y:20,width:440,height:390,class:'encart'}),gP,gE,gN,gL);
const prefEls=new Map();for(const p of FOND.prefs){const e=svg('path',{d:p.d,class:'pref'});prefEls.set(p.id,e);gP.append(e);actif(e,{t:'pref',id:p.id},()=>prefNom(p.id)+'\n'+(PREFS_TXT[p.id]||region(p.id).texte)[i])}
for(const l of FOND.lacs){const e=svg('path',{d:l.d,class:'lac'});gE.append(e);const k=l.nom==='Shinji'?'shinji':'biwa';actif(e,{t:'lieu',id:k},()=>LIEUX[k].n[i])}
const rivEls=new Map();for(const [k,d] of Object.entries(FOND.rivieres)){gE.append(svg('path',{d,class:'riv'}));const e=svg('path',{d,class:'riv-cible'});gE.append(e);rivEls.set(k,e.previousSibling);actif(e,{t:'riv',id:k},()=>L('Rivière ','River ')+COURS[k][i])}
const merEls=MERS.map(m=>{const [x,y]=xy(m.c),t=svg('text',{x,y,class:'mer'});t.textContent=m.n[i];gN.append(t);actif(t,{t:'mer',id:m.id},()=>m.n[i]+'\n'+m.x[i]);return[m,t]});
const FORME={ville:'M-1-1H1V1H-1Z',ile:'M0-1.3L1.3 0L0 1.3L-1.3 0Z',montagne:'M0-1.4L1.35 1H-1.35Z',mer:'M0-1.2A1.2 1.2 0 1 1-.01-1.2Z',lac:'M0-1.2A1.2 1.2 0 1 1-.01-1.2Z',riviere:'M0-1.2A1.2 1.2 0 1 1-.01-1.2Z'};

function dessiner(carteSeule){
 const [x,y,w,h]=etat.vb;S.setAttribute('viewBox',etat.vb.join(' '));S.classList.toggle('zoome',w<1400);
 /* px : unités du dessin pour un pixel d’écran, pour garder les repères lisibles sur téléphone */
 const px1=1/(Math.min(S.clientWidth/w,S.clientHeight/h)||.5),sel=new Set(lieuxDe(etat.sel)),par=new Map();
 for(const p of PRODUITS)if(visible(p))for(const l of p.l){if(!par.has(l))par.set(l,[]);par.get(l).push(p)}
 for(const b of rv.children)b.classList.toggle('on',b.dataset.v===etat.vue[0]);
 for(const [id,e] of prefEls){const n=[...par.keys()].filter(k=>LIEUX[k].p===id).length;
  const choisi=etat.sel&&(etat.sel.t==='pref'&&etat.sel.id===id||etat.sel.t==='region'&&etat.sel.ids.includes(region(id).id)||etat.sel.t!=='pref'&&etat.sel.t!=='region'&&[...sel].some(k=>LIEUX[k].p===id));
  e.setAttribute('class','pref'+(n?' plein':'')+(choisi?' choisi':''))}
 for(const [k,e] of rivEls)e.classList.toggle('choisi',etat.sel?.t==='riv'&&etat.sel.id===k||[...sel].some(l=>LIEUX[l].r===k));
 for(const [m,t] of merEls){t.style.fontSize=(m.petit?10:13)*px1+'px';t.classList.toggle('choisi',etat.sel?.t==='mer'&&etat.sel.id===m.id)}
 gL.textContent='';
 const noms=[];
 for(const [k,l] of Object.entries(LIEUX)){const ps=par.get(k),choisi=sel.has(k);if(!ps&&!choisi)continue;
  const [px,py]=xy(l.c,l.p),cats=new Set((ps||[]).map(p=>p.cat)),r=(choisi?7.5:px1>2.8?3.4:5)*px1;
  const g=svg('g',{transform:'translate('+px+' '+py+')',class:'lieu '+(cats.size===1?[...cats][0]:'x')+(choisi?' choisi':'')+(ps?'':' vide')});
  g.append(svg('circle',{r:r*1.7,class:'cible'}),svg('path',{d:FORME[l.t],transform:'scale('+r+')','vector-effect':'non-scaling-stroke'}));
  actif(g,{t:'lieu',id:k},()=>l.n[i]+' : '+nb((ps||[]).length)+'\n'+(ps||[]).map(p=>p.n[i]).join(', '));gL.append(g);
  if(choisi||px1<1.1)noms.push([l.n[i]+(ps&&ps.length>1?' ('+ps.length+')':''),px,py,r,choisi])}
 /* les noms ne se recouvrent pas : ceux de la sélection passent en premier */
 const pris=[];for(const [n,px,py,r,c] of noms.sort((a,b)=>b[4]-a[4])){const f=12*px1,long=n.length*f*.55,gauche=px+r+long>x+w;const boite=[gauche?px-r-long:px+r,py-f*.6,long,f*1.1];
  if(pris.some(q=>boite[0]<q[0]+q[2]&&q[0]<boite[0]+boite[2]&&boite[1]<q[1]+q[3]&&q[1]<boite[1]+boite[3]))continue;pris.push(boite);
  const t=svg('text',{x:gauche?px-r*1.3:px+r*1.3,y:py+f*.35,class:'nom'+(gauche?' g':'')});t.style.fontSize=f+'px';t.style.strokeWidth=f/5+'px';t.textContent=n;gL.append(t)}
 if(!carteSeule){panneau(par);legende()}}

const frise=p=>{const d=el('div','','mois');
 MOIS.forEach((m,x)=>{const s=el('span',m[0],p.mois.includes(x+1)?'on':'');s.title=m;if(etat.mois===x+1)s.classList.add('ici');d.append(s)});
 d.setAttribute('aria-label',L('Saison : ','Season: ')+p.mois.map(x=>MOIS[x-1]).join(', '));return d};
const produit=(p,avecLieux)=>{const a=el('article','','prod '+p.cat),h=el('h4'),f=FICHE.get(p.id),n=el(f?'a':'span',CATS[p.cat][1]+' '+p.n[i],'nomp');if(f)n.href='./#'+f.id;h.append(n);a.append(h);
 if(avecLieux){const d=el('div','','renvois');for(const l of p.l){const c=el('button',LIEUX[l].n[i],'btn mini');c.type='button';c.onclick=()=>choisir({t:'lieu',id:l});d.append(c)}a.append(d)}
 a.append(el('p',p.x[i]));if(p.mois.length)a.append(frise(p));
 a.append(el('p',L('Tome ','Vol. ')+(p.tome.length>4?p.tome.slice(0,4).join(', ')+'…':p.tome.join(', ')),'surnom'));return a};

function panneau(par){
 fiche.textContent='';const s=etat.sel;
 if(!s){fiche.append(el('h2',L('Touchez la carte','Tap the map')),el('p',L('Choisissez une préfecture, un repère, une mer ou une rivière pour voir son climat et ses produits. Ou choisissez un produit dans la légende, sous la carte, pour voir où on le cherche.','Choose a prefecture, a marker, a sea or a river to see its climate and produce. Or pick a product in the key below the map to see where it comes from.')));
  const d=el('div','','formes');for(const [f,n] of [['■',L('ville ou plaine','town or plain')],['◆',L('île','island')],['▲',L('montagne ou forêt','mountain or forest')],['●',L('mer, lac ou rivière','sea, lake or river')]])d.append(el('span',f+' '+n,'tag'));fiche.append(d);return}
 let titre,sous,textes=[],pid;
 if(s.t==='prod'){const p=PRODUITS[s.id];fiche.append(produit(p,true));if(!visible(p))fiche.append(el('p',L('Hors saison ou catégorie masquée avec les filtres actuels.','Out of season or hidden by the current filters.'),'surnom'));
  for(const l of p.l){const q=LIEUX[l];fiche.append(el('h3',q.n[i]+' · '+prefNom(q.p)),el('p',(PREFS_TXT[q.p]||region(q.p).texte)[i]))}fermer();return}
 if(s.t==='lieu'){const q=LIEUX[s.id];pid=q.p;titre=q.n[i];sous=prefNom(pid)+' · '+region(pid).nom[i]}
 if(s.t==='pref'){pid=s.id;titre=prefNom(pid);sous=region(pid).nom[i]}
 if(s.t==='region'){const r=regions(s);titre=r.map(x=>x.nom[i]).join(L(' et ',' and '));textes=r.map(x=>x.texte[i])}
 if(s.t==='mer'){const m=MERS.find(x=>x.id===s.id);titre=m.n[i];textes=[m.x[i]]}
 if(s.t==='riv'){titre=L('Rivière ','River ')+COURS[s.id][i];textes=[L('Tracé schématique.','Schematic course.')]}
 fiche.append(el('h2',titre));if(sous)fiche.append(el('p',sous,'surnom'));
 if(pid&&PREFS_TXT[pid])fiche.append(el('p',PREFS_TXT[pid][i]));
 if(pid){const r=region(pid),d=el('details');d.append(el('summary',L('Climat de la région : ','Regional climate: ')+r.nom[i]),el('p',r.texte[i],'climat'));fiche.append(d)}
 textes.forEach(t=>fiche.append(el('p',t)));
 const dans=ids=>PRODUITS.filter(p=>ids.some(l=>(par.get(l)||[]).includes(p)));
 const ici=dans(lieuxDe(s));
 fiche.append(el('h3',ici.length?nb(ici.length)+' '+({lieu:L('à cet endroit précis','at this exact spot'),pref:L('dans cette préfecture','in this prefecture'),region:L('dans cette région','in this region'),mer:L('dans cette mer','in this sea'),riv:L('dans cette rivière','in this river')})[s.t]:L('Aucun produit ici avec les filtres actuels.','No produce here with the current filters.'),'compte-zone'));
 for(const p of ici)fiche.append(produit(p,s.t!=='lieu'));
 if(pid){const deja=new Set(ici),plus=(titre,sz)=>{const l=dans(lieuxDe(sz)).filter(p=>!deja.has(p));l.forEach(p=>deja.add(p));if(!l.length)return;
   const d=el('details','','large');d.append(el('summary',titre+' : '+nb(l.length)));d.addEventListener('toggle',()=>{if(d.open&&d.children.length===1)for(const p of l)d.append(produit(p,true))});fiche.append(d)};
  if(s.t==='lieu')plus(L('Ailleurs dans la préfecture','Elsewhere in the prefecture'),{t:'pref',id:pid});
  plus(L('Ailleurs dans la région ','Elsewhere in the region ')+region(pid).nom[i],{t:'region',ids:[region(pid).id]})}
 fermer()}
function fermer(){const b=el('button',L('✕ Fermer','✕ Close'),'btn mini fermer');b.type='button';b.onclick=()=>choisir(null);fiche.prepend(b)}

const leg=el('section','','panel legende');
const chercher=el('input'),corps=el('div'),ouvertes=new Set(['t','a','m']);chercher.type='search';chercher.placeholder=L('Chercher un produit','Find a product');chercher.setAttribute('aria-label',chercher.placeholder);chercher.oninput=()=>legende();
leg.append(el('h2',L('Légende : les produits','Key: the produce')),chercher,corps);
const simple=t=>t.normalize('NFD').replace(/[\u0300-\u036f]/g,'').toLowerCase();
function legende(){corps.textContent='';const q=simple(chercher.value.trim()),zone=etat.sel&&etat.sel.t!=='prod'?new Set(lieuxDe(etat.sel)):null,vus=PRODUITS.filter(p=>visible(p)&&(!zone||p.l.some(l=>zone.has(l)))&&(!q||simple(p.n[i]).includes(q)));
 if(zone){const d=el('p','','filtre-zone'),b=el('button',L('✕ Tout le Japon','✕ All Japan'),'btn mini'),s=etat.sel,nom=s.t==='lieu'?LIEUX[s.id].n[i]:s.t==='pref'?prefNom(s.id):s.t==='region'?regions(s).map(x=>x.nom[i]).join(L(' et ',' and ')):s.t==='mer'?MERS.find(x=>x.id===s.id).n[i]:COURS[s.id][i];
  b.type='button';b.onclick=()=>{etat.sel=null;etat.vue=VUES[0];etat.vb=VUES[0][2].slice();dessiner()};d.append(el('b',L('Filtré sur : ','Filtered on: ')+nom),' ',b);corps.append(d)}
 corps.append(el('p',nb(vus.length)+L(' sur ',' of ')+PRODUITS.length+(etat.mois?L(' en ',' in ')+MOIS[etat.mois-1].toLowerCase():''),'surnom'));
 for(const [k,[n,ic]] of Object.entries(CATS)){const l=vus.filter(p=>p.cat===k);if(!l.length)continue;const s=el('details','','cat-leg'),d=el('div','','row');s.open=ouvertes.has(k)||!!q;s.append(el('summary',ic+' '+n+' ('+l.length+')'),d);s.addEventListener('toggle',()=>s.open?ouvertes.add(k):ouvertes.delete(k));
  for(const p of l){const b=el('button',p.n[i],'btn mini '+k+(etat.sel?.t==='prod'&&etat.sel.id===p.k?' on':''));b.type='button';b.onclick=()=>{choisir({t:'prod',id:p.k});scene.scrollIntoView({behavior:'smooth'})};d.append(b)}corps.append(s)}
 const a=el('details','','cat-leg');a.append(el('summary',L('Venus d’ailleurs (hors de la carte)','From abroad (not on the map)')));
 for(const [fr,en,ids] of AILLEURS){const d=el('p','','renvois');d.append(el('b',L(fr,en)+' : '));for(const id of ids){const f=FICHE.get(id);if(!f)continue;const x=el('a',f.nom);x.href='./#'+id;d.append(x)}a.append(d)}corps.append(a)}
racine.append(barre,scene,leg);dessiner();

/* zoom à deux doigts (ou molette avec Ctrl), déplacement au doigt ou à la souris, boutons + et − */
const doigts=new Map();let glisse=false,attente=0,depart=null;
const unites=(x,y)=>{const p=new DOMPoint(x,y).matrixTransform(S.getScreenCTM().inverse());return[p.x,p.y]};
const redessiner=()=>{S.setAttribute('viewBox',etat.vb.join(' '));if(!attente)attente=requestAnimationFrame(()=>{attente=0;dessiner(true)})};
/* f < 1 rapproche ; (cx,cy) reste sous le doigt ; (dx,dy) déplace */
const bouger=(f,cx,cy,dx=0,dy=0)=>{let [x,y,w,h]=etat.vb;f=Math.min(Math.max(f,110/w),Math.max(1,1610/Math.max(w,h)));
 x=cx-(cx-x)*f-dx;y=cy-(cy-y)*f-dy;w*=f;h*=f;x=Math.min(Math.max(x,-w/2),1456-w/2);y=Math.min(Math.max(y,-h/2),1610-h/2);etat.vb=[x,y,w,h];redessiner()};
const saisir=id=>{try{S.setPointerCapture(id)}catch(e){}};
S.addEventListener('pointerdown',e=>{if(e.pointerType==='mouse'&&e.button)return;if(e.isPrimary){doigts.clear();glisse=false}doigts.set(e.pointerId,[e.clientX,e.clientY]);depart=[e.clientX,e.clientY];if(doigts.size===2){glisse=true;for(const id of doigts.keys())saisir(id)}});
S.addEventListener('pointermove',e=>{const avant=doigts.get(e.pointerId);if(!avant)return;const ici=[e.clientX,e.clientY];
 if(doigts.size===1){if(!glisse){if(Math.hypot(ici[0]-depart[0],ici[1]-depart[1])<7)return;glisse=true;saisir(e.pointerId)}
  const a=unites(...avant),b=unites(...ici);bouger(1,0,0,b[0]-a[0],b[1]-a[1])}
 else if(doigts.size===2){const autre=[...doigts].find(([id])=>id!==e.pointerId)[1],d0=Math.hypot(avant[0]-autre[0],avant[1]-autre[1]),d1=Math.hypot(ici[0]-autre[0],ici[1]-autre[1]);
  const m0=unites((avant[0]+autre[0])/2,(avant[1]+autre[1])/2),m1=unites((ici[0]+autre[0])/2,(ici[1]+autre[1])/2);if(d1>0)bouger(d0/d1,m0[0],m0[1],m1[0]-m0[0],m1[1]-m0[1])}
 doigts.set(e.pointerId,ici);bulle.style.display='none'});
for(const t of ['pointerup','pointercancel'])S.addEventListener(t,e=>doigts.delete(e.pointerId));
/* un glissement ne doit pas compter comme un clic sur la zone */
S.addEventListener('click',e=>{if(glisse){e.stopPropagation();e.preventDefault();glisse=false}},true);
S.addEventListener('touchmove',e=>{if(e.touches.length>1)e.preventDefault()},{passive:false});
S.addEventListener('wheel',e=>{if(!e.ctrlKey)return;e.preventDefault();bouger(Math.exp(e.deltaY*.01),...unites(e.clientX,e.clientY))},{passive:false});
const outils=el('div','','outils-zoom');for(const [t,n,f] of [['+',L('Zoomer','Zoom in'),.6],['−',L('Dézoomer','Zoom out'),1/.6]]){const b=el('button',t,'btn');b.type='button';b.setAttribute('aria-label',n);b.onclick=()=>{const [x,y,w,h]=etat.vb;bouger(f,x+w/2,y+h/2)};outils.append(b)}cadre.append(outils);
let large=innerWidth;addEventListener('resize',()=>{if(innerWidth!==large){large=innerWidth;dessiner()}})})();
