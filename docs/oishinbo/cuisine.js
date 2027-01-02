(()=>{const $=id=>document.getElementById(id),P=new URLSearchParams(location.search);
const el=(t,txt,c)=>{const e=document.createElement(t);if(txt)e.textContent=txt;if(c)e.className=c;return e};
const net=s=>s.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const M=MANGAS.find(m=>m.cle===P.get('manga'))||MANGAS[0];
const R=[...M.recettes].sort((a,b)=>a.nom.localeCompare(b.nom,LANGUE));
/* textes fixes de la page */
if(LANGUE==='en'){for(const e of document.querySelectorAll('header b,#bmenu,#theme,#tomes-titre,#vider,#ordre option,.chercher .btn:not(#plusf)'))e.textContent=tr(e.textContent);
 $('q').placeholder=tr('Rechercher');const l=$('chap').parentElement;l.firstChild.textContent=tr('Chapitre')+' ';
 const p=document.querySelector('.tete p');if(p)p.firstChild.textContent=tr('Plats, ingrédients et techniques tirés des mangas culinaires. Les recettes sont des versions maison.')+' ';
 document.querySelectorAll('.tete p a').forEach(a=>a.textContent=tr(a.textContent))}
const CHAMPS=[['saveur','Sucré et salé'],['familles','Toutes les familles'],['episode','Tous les épisodes'],['type','Tous les types'],['etiquettes','Toutes les étiquettes'],['saison','Toutes les saisons'],['conservation','Conservation']];
const val=(r,k)=>[].concat(r[k]||[]).filter(Boolean),sel={};
$('titre').textContent=M.titre;
for(const m of MANGAS){const a=el('a',m.titre,'btn'+(m===M?' on':''));a.href='?manga='+m.cle;$('onglets').append(a);}
const SAISONS=['printemps','été','automne','hiver','toute l\'année'];
for(const [k,tous] of CHAMPS){const v=[...new Set(R.flatMap(r=>val(r,k)))].sort(k==='saison'?(a,b)=>SAISONS.indexOf(a)-SAISONS.indexOf(b):(a,b)=>tr(a).localeCompare(tr(b),LANGUE,{numeric:true}));if(!v.length)continue;
 const s=el('select');s.setAttribute('aria-label',tr(tous));s.add(new Option(tr(tous),''));
 v.forEach(x=>s.add(new Option(k==='episode'?tr('Épisode ')+x+' (anime)':tr(x),x)));s.onchange=()=>{sel[k]=s.value;liste()};$('filtres').append(s)}
/* tome (cases à cocher), chapitre (numéro) et ordre d'affichage */
const CH=new Map(M.chapitres.map(c=>[c.n,c])),tomes=new Set();
const cases=[...new Set([...R.flatMap(r=>r.tome),...M.chapitres.map(c=>String(c.tome))])].sort((a,b)=>a-b);
for(const t of cases){const l=el('label'),c=el('input');c.type='checkbox';c.value=t;c.onchange=()=>{c.checked?tomes.add(t):tomes.delete(t);resume();liste()};l.append(c,' '+t);$('cases').append(l)}
function resume(){const v=[...tomes].sort((a,b)=>a-b);$('tomes-titre').textContent=v.length?tr('Tome ')+v.join(', '):tr('Tous les tomes')}
$('vider').onclick=()=>{tomes.clear();$('cases').querySelectorAll('input').forEach(c=>c.checked=false);resume();liste()};
addEventListener('click',e=>{if(!$('tomes').contains(e.target))$('tomes').open=false});
{const q=+P.get('tome'),c=+P.get('ch');if(q)for(const i of $('cases').querySelectorAll('input'))if(+i.value===q){i.checked=true;tomes.add(i.value)}if(c)$('chap').value=c;resume()}
$('chap').oninput=()=>liste();$('ordre').value=P.get('ordre')==='manga'?'manga':'az';
$('ordre').onchange=()=>{liste();const u=new URL(location);$('ordre').value==='manga'?u.searchParams.set('ordre','manga'):u.searchParams.delete('ordre');history.replaceState('','',u)};
/* premier chapitre connu ; sinon à la fin (chapitre à préciser, puis fiches sans tome) */
const rang=r=>r.chap.length?r.chap[0]:r.tome.length?10000+ +r.tome[0]:20000;
const titreGroupe=r=>{if(!r.chap.length)return r.tome.length?tr('Tome ')+r.tome[0]+(LANGUE==='en'?' · chapter not yet known':' · chapitre à préciser'):LANGUE==='en'?'No volume (DS game or unknown origin)':'Sans tome (jeu DS ou origine inconnue)';const c=CH.get(r.chap[0]);return c?tr('Tome ')+c.tome+' · ch. '+c.n+' · '+(LANGUE==='en'?c.en:c.fr||c.en):tr('Tome ')+(r.tome[0]||'?')+' · ch. '+r.chap[0]};
function aide(ch){const c=ch&&CH.get(ch);let t='';if(c){t=LANGUE==='en'?'Ch. '+ch+': volume '+c.tome+', "'+c.en+'"':'Ch. '+ch+' : tome '+c.tome+(c.fr?', « '+c.fr+' »':', « '+c.en+' »');if(tomes.size&&!tomes.has(String(c.tome)))t+=LANGUE==='en'?' (this volume is not ticked)':' (ce tome n’est pas coché)'}$('aide-ch').textContent=t}
const tousTxt=r=>net([r.nom,r.en_clair,r.resume,r.japonais,r.romaji,r.fr_texte,...val(r,'etiquettes'),...val(r,'familles')].join(' '));
const recette=r=>(r.sections_fr||r.sections)['Recette simple'];
const parties=s=>s.split(/### (?:Étapes|Steps)/);
const etapes=r=>{const s=recette(r);if(!s)return null;const e=(parties(s)[1]||'');return e.split('\n').filter(x=>/^\d+\./.test(x)).length||null};
const nbIngr=r=>{const s=recette(r);if(!s)return 99;return (parties(s)[0].match(/^- /gm)||[]).length};
const minutes=r=>{const s=parties(recette(r)||'')[1];if(!s)return null;if(/(\d|une?|deux|one|two|an?)\s*(heures?|hours?|h\b|jours?|days?|nuits?|nights?|semaines?|weeks?|mois|months?)|toute la nuit|une nuit|overnight/i.test(s))return 999;let t=0;for(const m of s.matchAll(/(\d+)(?:\s*(?:à|-|ou)\s*(\d+))?\s*min/gi))t+=+(m[2]||m[1]);return t};
/* un plat mixte (« France / Japon ») compte dans chacun de ses pays ; la fiche garde la mention d'origine */
const pa=r=>[...new Set(val(r,'pays').flatMap(p=>p.split(/[\/,]/).map(x=>x.trim())).filter(x=>x&&x!=='Europe').map(x=>x==='autres'?'Autres':x))];
const EUROPE=['France','Italie','Allemagne','Grèce','Écosse','Occident','Espagne'],ASIE=['Chine','Corée','Vietnam','Inde','Sri Lanka'];
const estPlat=r=>r.type==='plat'||r.type==='fabrication';
const eti=(r,...m)=>val(r,'etiquettes').some(x=>m.includes(x))||val(r,'familles').some(x=>m.includes(x));
const vienn=r=>eti(r,'viennoiserie','feuilletage');
const PRETS={oishinbo:[['',"Tout le dictionnaire",null],
 ['Plats par origine',[['europe','Plats européens',r=>estPlat(r)&&pa(r).some(p=>EUROPE.includes(p))],['japon','Plats japonais',r=>estPlat(r)&&pa(r).includes('Japon')],['coree','Plats coréens',r=>estPlat(r)&&pa(r).includes('Corée')],['chine','Plats chinois',r=>estPlat(r)&&pa(r).includes('Chine')],['asie',"Plats d’Asie (hors Japon)",r=>estPlat(r)&&pa(r).some(p=>ASIE.includes(p))],['autres','Autres plats (Amériques, Océanie…)',r=>estPlat(r)&&pa(r).length&&!pa(r).some(p=>['Japon',...EUROPE,...ASIE].includes(p))],['insolite','Plats insolites',r=>eti(r,'insolite')]]],
 ['Petites recettes',[['courte','Préparation courte (30 min ou moins)',r=>estPlat(r)&&minutes(r)!==null&&minutes(r)<=30],['peu','Très peu d’étapes (3 ou moins)',r=>estPlat(r)&&etapes(r)&&etapes(r)<=3],['simples','Simples : 4 étapes max, peu d’ingrédients',r=>estPlat(r)&&etapes(r)&&etapes(r)<=4&&nbIngr(r)<=7],['sechage','À sécher, fermenter ou conserver',r=>(estPlat(r)||r.type==='technique')&&recette(r)&&eti(r,'fermentation','fermenté','séchage','séché','produits séchés','conservation','conserve','zuke','tsukudani','salaison','maturation')]]],
 ['Savoir-faire',[['tech','Techniques',r=>r.type==='technique'||r.type==='fabrication'||eti(r,'technique')],['uste','Ustensiles et accessoires',r=>r.type==='ustensile'],['ingr','Ingrédients',r=>r.type==='ingrédient'],['them','Thèmes et notions',r=>r.type==='thème'||r.type==='notion'||r.type==='région']]]],
 yakitate:[['',"Tout le dictionnaire",null],
 ['Boulangerie',[['pain','Pains',r=>estPlat(r)&&!vienn(r)],['vienn','Viennoiseries',r=>estPlat(r)&&vienn(r)],['jp','Pains japonais (Ja-pan)',r=>estPlat(r)&&pa(r).includes('Japon')],['fr','Pains d’inspiration française',r=>estPlat(r)&&pa(r).includes('France')]]],
 ['Pâtisserie',[['pates','Pâtes de pâtisserie (brisée, sablée, feuilletée, choux…)',r=>eti(r,'pâte de pâtisserie')]]],
 ['Petites recettes',[['peu','Très peu d’étapes (4 ou moins)',r=>estPlat(r)&&etapes(r)&&etapes(r)<=4]]],
 ['Savoir-faire',[['tech','Techniques de boulangerie',r=>r.type==='technique'||r.type==='fabrication'],['ingr','Farines, levures et ingrédients',r=>r.type==='ingrédient'],['them','Thèmes et notions',r=>r.type==='thème'||r.type==='notion']]]]};
const PR=PRETS[M.cle]||PRETS[Object.keys(PRETS)[0]],pret={};
{const s=$('rapide');for(const g of PR){if(g[2]===null){s.add(new Option(tr(g[1]),g[0]));continue}const o=document.createElement('optgroup');o.label=tr(g[0]);for(const [k,t,f] of g[1]){o.append(new Option(tr(t),k));pret[k]=f}s.append(o)}
 s.value=PR.flatMap(g=>g[2]===null?[]:g[1]).some(x=>x[0]===P.get('p'))?P.get('p'):'';s.onchange=()=>{liste();const u=new URL(location);s.value?u.searchParams.set('p',s.value):u.searchParams.delete('p');history.replaceState('','',u)}}
const ouvrirF=o=>{$('filtres').hidden=!o;$('plusf').textContent=o?'−':'+';$('plusf').setAttribute('aria-expanded',o)};
$('plusf').onclick=()=>ouvrirF($('filtres').hidden);
const lettre=r=>net(r.nom).replace(/œ/g,'oe')[0].toUpperCase();
function techniques(l){const gs={};l.forEach(r=>(gs[r.theme||'']=gs[r.theme||'']||[]).push(r));
 const ks=Object.keys(gs).sort((a,b)=>a===''?-1:b===''?1:nomDe(a).localeCompare(nomDe(b),'fr'));$('liste').append(el('p','Techniques regroupées par thème : ouvrez une section, puis une technique.','surnom'));
 for(const k of ks){const g=k===''?el('div'):el('details','','groupe');if(k){g.open=ks.length===1||!!$('q').value.trim();g.append(el('summary',nomDe(k)+' ('+gs[k].length+')'))}
  for(const r of gs[k]){const d=el('details','','tech'),s=el('summary');s.append(el('b',r.nom));const ec=utile(r.nom,r.en_clair||r.resume);if(ec)s.append(el('span',' — '+ec,'surnom'));d.append(s);
   if(r.image){const im=el('img','','photo');im.src=r.image;im.alt=r.nom;im.loading='lazy';d.append(im)}
   for(const n of ["L'essentiel",'The essentials','Technique','À savoir','Good to know']){if(r.sections[n]){d.append(el('h3',n));texte(d,r.sections[n])}}
   const a=lien(r.id,tr('Fiche complète'));a.className='btn';d.append(a);g.append(d)}
  $('liste').append(g)}}
/* pays : boutons à cocher ou décocher ; les quatre principaux visibles, les autres derrière « + » */
const choisis=new Set();let plusPays=false;
{const n={};R.forEach(r=>pa(r).forEach(p=>n[p]=(n[p]||0)+1));
 const TETE=['Japon','Chine','Corée','France'].filter(p=>n[p]),reste=Object.keys(n).filter(p=>!TETE.includes(p)).sort((a,b)=>n[b]-n[a]||a.localeCompare(b,'fr'));
 (P.get('pays')||'').split(',').forEach(p=>n[p]&&choisis.add(p));
 const barre=()=>{const z=$('pays');z.replaceChildren();
  for(const p of [...TETE,...reste.filter(p=>plusPays||choisis.has(p))]){const b=el('button',tr(p));b.type='button';b.append(el('small',String(n[p])));b.setAttribute('aria-pressed',choisis.has(p));
   b.onclick=()=>{choisis.has(p)?choisis.delete(p):choisis.add(p);barre();liste()};z.append(b)}
  if(reste.length){const b=el('button',tr(plusPays?'− pays':'+ pays'));b.type='button';b.setAttribute('aria-expanded',plusPays);b.onclick=()=>{plusPays=!plusPays;barre()};z.append(b)}
  if(choisis.size){const b=el('button',tr('✕ tous les pays'));b.type='button';b.onclick=()=>{choisis.clear();barre();liste()};z.append(b)}};
 barre()}
/* grands thèmes : bulles à cocher dans un menu déroulant. Une fiche en fait partie si elle est rangée sous le thème (directement ou non) ou liée à lui */
const THEMES=R.filter(r=>r.type==='thème'),choisisT=new Set(),duTheme=new Map();
{const par=new Map(R.map(r=>[r.id,r]));
 for(const t of THEMES){const s=new Set([t.id,...t.liens]);for(const r of R){if(r.liens.includes(t.id))s.add(r.id);for(let p=r.theme,n=0;p&&n<5;p=par.get(p)?.theme,n++)if(p===t.id)s.add(r.id)}duTheme.set(t.id,[...s].filter(i=>par.has(i)))}
 (P.get('theme')||'').split(',').forEach(i=>duTheme.has(i)&&choisisT.add(i))}
const dansThemes=new Set();
function barreThemes(){const z=$('themes-bulles');z.replaceChildren();dansThemes.clear();choisisT.forEach(i=>duTheme.get(i).forEach(x=>dansThemes.add(x)));
 $('themes').hidden=!THEMES.length;$('themes').querySelector('summary').textContent=tr('Grands thèmes culinaires')+' ('+(choisisT.size?choisisT.size+'/':'')+THEMES.length+')';
 for(const t of THEMES){const b=el('button',t.nom.split(/\s*:\s/)[0]);b.type='button';b.append(el('small',String(duTheme.get(t.id).length)));b.setAttribute('aria-pressed',choisisT.has(t.id));
  b.onclick=()=>{choisisT.has(t.id)?choisisT.delete(t.id):choisisT.add(t.id);barreThemes();liste()};z.append(b)}
 if(choisisT.size){const b=el('button',tr('✕ tous les thèmes'));b.type='button';b.onclick=()=>{choisisT.clear();barreThemes();liste()};z.append(b)}}
barreThemes();if(choisisT.size)$('themes').open=true;
let tous=[];const proches=new Set(),AVANCE=12;/* vignettes préchargées après (et avant) celles visibles : même nombre quelle que soit la taille d'écran */
const obs=new IntersectionObserver(es=>{for(const e of es)e.isIntersecting?proches.add(e.target):proches.delete(e.target);charger()},{rootMargin:'100px 0px'});
function charger(){if(fond||!proches.size)return;let a=1e9,b=-1;tous.forEach((im,n)=>{if(proches.has(im)){a=Math.min(a,n);b=Math.max(b,n)}});
 for(let n=Math.max(0,a-AVANCE);n<=Math.min(tous.length-1,b+AVANCE);n++){const im=tous[n];if(im.dataset.src){im.src=im.dataset.src;delete im.dataset.src}}}
function liste(){obs.disconnect();tous=[];proches.clear();const q=net($('q').value.trim()),pf=pret[$('rapide').value],ch=+$('chap').value,ordre=$('ordre').value==='manga',l=R.filter(r=>(!pf||pf(r))&&(pf||q||ch||tomes.size||ordre||choisisT.size||r.type!=='technique')&&(!choisisT.size||dansThemes.has(r.id))&&(!choisis.size||pa(r).some(p=>choisis.has(p)))&&(!ch||r.chap.includes(ch))&&(!tomes.size||r.tome.some(t=>tomes.has(t)))&&Object.entries(sel).every(([k,v])=>!v||val(r,k).includes(v))&&(!q||net(JSON.stringify(r)).includes(q)));
/* dossiers correspondant à la recherche, au tome ou au chapitre demandés */
 {const z=$('dossiers-lies');z.replaceChildren();const l2=M.cle==='oishinbo'&&(q||ch||tomes.size)?DOSSIERS.filter(d=>(!q||net(d.titre+' '+d.manga+' '+d.recul).includes(q))&&(!ch||d.ch.includes(ch))&&(!tomes.size||d.tomes.some(t=>tomes.has(String(t))))):[];
  if(l2.length){z.append(el('b',tr('Dossiers : ')));l2.forEach(d=>{const a=el('a',d.titre);a.href='dossiers.html#'+d.id;z.append(a)})}}
 aide(ch);$('compte').textContent=l.length+(LANGUE==='en'?(l.length>1?' entries':' entry'):' fiche'+(l.length>1?'s':''));$('liste').replaceChildren();$('lettres').replaceChildren();let c,g;
 if($('rapide').value==='tech'){techniques(l);return}
 let tm;for(const r of ordre?[...l].sort((a,b)=>rang(a)-rang(b)):l){const cle=ordre?titreGroupe(r):lettre(r);if(cle!==c){c=cle;const h=el('h2',c,ordre?'chrono':'');g=el('div','','grille');$('liste').append(h,g);
   /* raccourcis : lettres, ou numéros de tome dans l'ordre du manga */
   const court=ordre?(r.chap.length?c.match(/\d+/)[0]:'?'):c;if(court!==tm){tm=court;const b=el('button',court);b.onclick=()=>h.scrollIntoView();$('lettres').append(b)}}
  const b=el('button','','carte'),v=el('div',r.image?'':(r.japonais||r.nom).slice(0,2),'cv'),i=el('div','','infos'),t=el('div');
  if(r.image){const im=el('img');im.dataset.src=r.mini||r.image;im.alt='';im.decoding='async';v.append(im);tous.push(im);obs.observe(im)}
  [...r.saveur,...r.familles].forEach(x=>t.append(el('span',tr(x),'tag')));const ec=utile(r.nom,r.en_clair||r.resume);i.append(el('h3',r.nom),...(ec?[el('p',ec,'enclair')]:[]),t);b.append(v,i);b.onclick=()=>location.hash=r.id;g.append(b)}}
const nomDe=id=>(R.find(r=>r.id===id)||{}).nom||id;
const lien=(id,t)=>{const a=el('a',t||nomDe(id));a.href='#'+id;return a};
/* mots japonais : un lien vers leur fiche à la première apparition dans chaque fiche */
const MOTS_JP={"tsukudani":["tsukudani"],"ankake":["ankake"],"negi":["negi","négi"],"shiso":["shiso"],"yuzu":["yuzu"],"sansho":["sansho","sanshō"],"mitsuba":["mitsuba"],"ponzu":["ponzu"],"nori":["nori"],"wakame":["wakame"],"hijiki":["hijiki"],"furikake":["furikake"],"ikura":["ikura"],"tarako":["tarako"],"donburi":["donburi"],"teriyaki":["teriyaki"],"shiokara":["shiokara"],"chazuke":["chazuke","ochazuke"],"kabayaki":["kabayaki"],"kinako":["kinako"],"azuki":["azuki"],"shiitake":["shiitake","shiitaké"],"yamaimo":["yamaimo"],"gobo":["gobo","gobō"],"satoimo":["satoimo"],"shichimi":["shichimi"],"takuan":["takuan"],"dashi":["dashi"],"shoyu":["shoyu","shōyu"],"mirin":["mirin"],"miso":["miso"],"kombu":["kombu","konbu"],"tofu":["tofu"],"daikon-frais":["daikon"],"wasabi":["wasabi"],"katsuobushi":["katsuobushi"],"mochi":["mochi"],"umeboshi":["umeboshi"],"tempura":["tempura"],"soba-tsuyu":["tsuyu"],"soba":["soba"],"umami":["umami"],"udon":["udon"],"ramen":["ramen"],"koji":["koji","kōji"],"natto":["natto","nattō"],"kimchi":["kimchi"],"karashi":["karashi"],"aburaage":["aburaage"],"suribachi":["suribachi"],"yuba":["yuba"],"onigiri":["onigiri"],"oden":["oden"],"gyoza":["gyoza","gyōza"],"shijimi":["shijimi"],"fugu":["fugu"],"matsutake":["matsutake"],"nigari":["nigari"],"awamori":["awamori"],"tonkatsu":["tonkatsu"],"zoni":["zoni","zōni"],"nukazuke":["nukazuke"],"ayu":["ayu"],"shochu":["shochu","shōchū"],"suppon":["suppon"],"karasumi":["karasumi"],"suimono":["suimono"],"kansui":["kansui"],"somen":["somen","sōmen"],"kusaya":["kusaya"],"niboshi":["niboshi"],"kanten":["kanten"],"kuchiko":["kuchiko"],"toro":["toro"],"nikogori":["nikogori"],"okara":["okara"],"kamaboko-maison":["kamaboko"],"yakumi":["yakumi"],"konnyaku":["konnyaku"],"menma":["menma"],"takoyaki":["takoyaki"],"funazushi":["funazushi"],"junsai":["junsai"],"umeshu":["umeshu"],"nukadoko":["nukadoko"],"sencha":["sencha"],"aigamo":["aigamo"],"nibuta":["nibuta"],"hagama":["hagama"],"gyokuro":["gyokuro"],"matcha":["matcha"],"tonburi":["tonburi"],"kohada":["kohada"],"saba":["saba"],"kuromame":["kuromame"],"hojicha":["hojicha","hōjicha"],"amazake-sake-kasu":["amazake"],"koya-dofu":["koya-dofu","kōya-dōfu"],"otoshibuta":["otoshibuta"],"jinenjo":["jinenjo"],"katsudon":["katsudon"],"nama-fu":["nama-fu"],"wasanbon":["wasanbon"],"yakitori":["yakitori"],"tofuyo":["tofuyo","tōfuyō"],"narezushi":["narezushi"],"myoga":["myoga","myōga"],"sukiyaki":["sukiyaki"],"kaiseki":["kaiseki"],"osechi":["osechi"],"fukinoto":["fukinoto"],"mukago":["mukago"],"shiratama":["shiratama"],"anko":["anko"],"jibuni":["jibuni"],"kagami-mochi-okaki":["okaki"],"kuro-hanpen":["kuro hanpen"],"junmai-shu":["junmai"],"honjozo-shu":["honjozo","honjōzō"],"ginjo-shu":["ginjo","ginjō","daiginjo","daiginjō"],"nigori-zake":["nigori"],"sanbai-zojo":["sanbai-zojo","sanbai-zōjō"],"akebi":["akebi"],"yagara":["yagara"],"tachiuo":["tachiuo"],"awafu-tareyaki":["awafu"],"tetchan-nabe":["tetchan"],"gopchang-guk":["gopchang"],"uruka":["uruka"],"kiritanpo":["kiritanpo"],"kintsuba":["kintsuba"],"niboto":["nibōtō","niboto"],"kinton-wagashi":["kinton"],"nishime":["nishime"],"ha-kau":["ha-kau"],"unshu-mikan":["unshū mikan","mikan"],"shamo":["shamo"],"kushikatsu":["kushikatsu","kushiage"],"yomogi-dango":["yomogi dango"],"gyunyu-kuzumochi":["kuzumochi"],"chibusa-kushiyaki":["chibusa"],"daicho-age":["daichō","daicho"],"souvlaki-mouton":["souvlaki"],"binbo-chirashi":["binbō chirashi","binbo chirashi"],"spaghetti-truffe-blanche":["spaghetti à la truffe blanche"],"geso-shioyaki":["geso-yaki"],"lau-hai-san":["lẩu hải sản"],"hot-vit-lon":["hột vịt lộn","balut"],"irizake":["irizake"],"raifort-sashimi":["raifort"],"himeji-butter-yaki":["himeji"],"shiozake-kasuzuke":["sake-kasu"],"ume-chazuke-tenjin":["tenjin-sama"],"oyako-katsudon":["oyako katsudon"],"unagi-tsukudani":["unagi no tsukudani"],"tamago-dofu":["tamago-dōfu","tamago-dofu"],"shimonita-negi":["shimonita negi","shimonita"],"tatami-iwashi":["tatami-iwashi","tatami iwashi"],"wasabizuke":["wasabi-zuke","wasabizuke"],"miso-ojiya":["ojiya"],"umitanago":["umitanago"],"kobato-karaage":["kobato"],"shibazuke":["shibazuke"],"mizumeshi":["mizumeshi"],"torikawa-nabe":["torikawa nabe","torikawa"]};
const sansAccent=s=>Array.from(s,c=>c.normalize('NFD')[0].toLowerCase()).join('');
function lieur(r){const faits=new Set([r.id]),vers=new Map();for(const [id,formes] of Object.entries(MOTS_JP))if(R.some(x=>x.id===id))for(const f of formes)vers.set(sansAccent(f),id);
 const re=vers.size&&new RegExp('(?<![\\p{L}\\p{N}-])('+[...vers.keys()].sort((a,b)=>b.length-a.length).join('|')+')(?![\\p{L}\\p{N}-])','gu');
 for(const x of JSON.stringify(r.sections).matchAll(/\[\[([^\]|]+)/g))faits.add(x[1]);
 return s=>!s||!re?s:s.split('\n').map(l=>l.startsWith('#')?l:l.split(/(\[\[[^\]]+\]\])/).map(p=>{if(p.startsWith('[['))return p;const c=Array.from(p);let out='',fin=0;
   for(const m of sansAccent(p).matchAll(re)){const id=vers.get(m[1]);if(faits.has(id))continue;faits.add(id);const a=Array.from(m.input.slice(0,m.index)).length,b=a+Array.from(m[1]).length;out+=c.slice(fin,a).join('')+'[['+id+'|'+c.slice(a,b).join('')+']]';fin=b}
   return out+c.slice(fin).join('')}).join('')).join('\n')}
function riche(tag,s){const e=el(tag);s.split(/(\[\[[^\]]+\]\])/).forEach(p=>{const m=p.match(/^\[\[([^\]|]+)(?:\|([^\]]+))?\]\]$/);e.append(m?(R.some(r=>r.id===m[1])?lien(m[1],m[2]):m[2]||m[1]):p)});return e}
function renvois(t,titre,ids){if(!ids.length)return;const d=el('section','','renvois');d.append(el('h3',tr(titre)));ids.forEach(i=>d.append(lien(i)));t.append(d)}
const figure=p=>{const f=el('figure'),im=el('img');im.src=p.src;im.alt=p.legende||'';im.loading='lazy';f.append(im);if(p.legende)f.append(el('figcaption',p.legende));return f};
function texte(dest,s,images){let l;for(const x of (s||'').split('\n')){let m;if(/^(\s*\{\{[^}]+\}\})+\s*$/.test(x)){const g=el('div','','illus');for(const [,nom] of x.matchAll(/\{\{([^}]+)\}\}/g)){const p=images?.get(nom.trim());if(p){g.append(figure(p));images.delete(nom.trim())}}if(g.children.length){dest.append(g);l=null}continue}
 if(m=x.match(/^###\s+(.*)/)){dest.append(el('h3',m[1]));l=null}
 else if(m=x.match(/^(-|\d+\.)\s+(.*)/)){const t=m[1]==='-'?'UL':'OL';if(!l||l.tagName!==t){l=el(t);dest.append(l)}l.append(riche('li',m[2]))}
 else if(x.trim()){dest.append(riche('p',x));l=null}}}
const mots=s=>net(s||'').split(/[^a-z0-9]+/).filter(m=>m.length>3).map(m=>m.replace(/[sx]$/,''));
const utile=(nom,t)=>{const n=new Set(mots(nom));return mots(t).some(m=>!n.has(m))?t:''};
let fond;
function fiche(){fond?.remove();fond=null;document.body.classList.remove('bloque');charger();const r=R.find(r=>r.id===decodeURIComponent(location.hash.slice(1)));if(!r)return;
 fond=el('div','','masque');const t=el('div','','tiroir'),h=el('div','','entete'),x=el('button',tr('✕ Fermer'),'btn');t.setAttribute('role','dialog');
 const fermer=()=>{history.pushState('',document.title,location.pathname+location.search);fiche()};x.onclick=fermer;fond.onclick=e=>{if(e.target===fond)fermer()};
 h.append(el('b',r.nom),x);t.append(h);
 if(LANGUE==='en'&&!r.traduite)t.append(el('p',tr('Pas encore traduite.'),'surnom'));
 const lier=lieur(r),ec=utile(r.nom,r.en_clair);if(ec){const p=riche('p',lier(ec));p.className='enclair';t.append(p)}
 if(r.theme){const f=el('p',tr('Thème : '),'surnom');f.append(lien(r.theme));t.append(f)}
 const tags=el('div');[...r.pays,...r.saveur,...r.familles,...(r.saison||[]),...(r.conservation||[]),...r.etiquettes].forEach(v=>tags.append(el('span',tr(v),'tag')));t.append(tags);
 /* une ligne par chapitre : tome, lien vers la frise, titre */
 const en=LANGUE==='en',ep=r.episode.length?tr('Épisode ')+r.episode.join(', ')+(en?' of the anime':' de l’anime'):'';
 const refs=el('section','','references');
 if(CH.size){const lignes=[],vus=new Set();
  for(const n of r.chap){const c=CH.get(n),p=el('p','','surnom ligne-ch');if(!c){p.append('ch. '+n);lignes.push(p);continue}
   vus.add(String(c.tome));const a=el('a','ch. '+n);a.href='frise.html#ch'+n;p.append(tr('Tome ')+c.tome+' · ',a);const titre=[c.ja,en?c.en:c.fr||c.en].filter(Boolean).join(' · ');if(titre)p.append(' · '+titre);lignes.push(p)}
  const reste=r.tome.filter(x=>!vus.has(String(x)));if(reste.length)lignes.push(el('p',tr('Tome ')+reste.join(', '),'surnom ligne-ch'));
  if(ep)lignes.push(el('p',ep,'surnom ligne-ch'));
  if(lignes.length){refs.append(el('h3',tr('Dans le manga')),...lignes.slice(0,lignes.length>3?2:3));
   if(lignes.length>3){const d=el('details','','refs');d.append(el('summary',(en?'all references (':'toutes les références (')+lignes.length+')'),...lignes.slice(2));refs.append(d)}}}
 else{const ou=[r.tome.length&&tr('Tome ')+r.tome.join(', '),r.chapitre&&tr('chapitre ')+r.chapitre,ep].filter(Boolean).join(', ');if(ou)refs.append(el('h3',tr('Dans le manga')),el('p',ou,'surnom'))}
 if(r.image){const im=el('img','','photo');im.fetchPriority='high';im.src=r.image;im.alt=r.nom;t.append(im)}
 const images=new Map([...(r.planches||[]),...(r.photos||[])].map(p=>[p.nom,p]));
 if(r.resume&&mots(r.resume).some(m=>!mots(r.nom+' '+r.en_clair).includes(m)))t.append(riche('p',lier(r.resume)));
 for(const [nom,brut] of Object.entries(r.sections)){if(nom==='Lexique'||nom==='Glossary')continue;const s=lier(brut);if(nom==='Recette détaillée'||nom==='Detailed recipe'){const d=el('details');d.append(el('summary',tr('Pour aller plus loin')));texte(d,s,images);t.append(d)}
  else{const d=el('section','',nom==='Recette simple'||nom==='Simple recipe'?'simple':'');d.append(el('h3',nom==='Recette simple'||nom==='Simple recipe'?tr('La recette'):nom));texte(d,s,images);t.append(d)}}
 if(images.size){const d=el('section','','planches galerie');d.append(el('h3',tr('En images')),...[...images.values()].map(figure));t.append(d)}
 renvois(t,'Dans ce thème',R.filter(x=>x.theme===r.id).map(x=>x.id));
 renvois(t,'Voir aussi',r.liens.filter(i=>i!==r.theme&&!R.some(x=>x.id===i&&x.theme===r.id)));renvois(t,'Fiches qui en parlent',R.filter(x=>x.liens.includes(r.id)&&!r.liens.includes(x.id)&&x.theme!==r.id&&x.id!==r.theme).map(x=>x.id));
 const jp=el('section','','japonais');jp.append(el('h3',tr('Noms et japonais')));
 const noms=el('dl','','noms');for(const [k,lib] of [['japonais','Japonais'],['romaji','Romaji'],['litteral','Mot à mot'],['anglais','Anglais'],['francais','Français'],['autres_noms','Aussi']]){let v=r[k];if(k==='litteral'){v=utile(r.nom+' '+r.en_clair+' '+(r.francais||''),v);if(v)v=v.replace(/^«\s*([^»]*)»$/,'$1')}if(k==='francais'&&v&&net(v)===net(r.nom))v='';if(v)noms.append(el('dt',tr(lib)),el('dd',v))}
 if(noms.children.length)jp.append(noms);const lx=r.sections.Lexique||r.sections.Glossary;if(lx){jp.append(el('h4',tr('Petit lexique')));texte(jp,lx)}if(jp.children.length>1)t.append(jp);
 if(refs.children.length)t.append(refs);
 const cr=[r.notes_mw&&(en?'notes':'notes'),(r.photos||[]).length&&'photos'].filter(Boolean);
 if(cr.length)t.append(el('p',(en?'Credit for ':'Crédit ')+cr.join(en?' and ':' et ')+(en?': ':' : ')+'Mugiwara325','surnom credit'));
 if(r.statut)t.append(el('p',tr('Fiche non vérifiée, recette non testée.'),'surnom'));
 fond.append(t);document.body.append(fond);document.body.classList.add('bloque');x.focus()}
$('q').oninput=liste;$('recherche').onsubmit=e=>{e.preventDefault();liste()};addEventListener('hashchange',fiche);addEventListener('popstate',fiche);addEventListener('keydown',e=>{if(e.key==='Escape'&&fond){history.pushState('',document.title,location.pathname+location.search);fiche()}});
{const dom=document.documentElement,piste=el('div'),pouce=el('div'),haut=el('button',tr('↑ Haut'));piste.id='defil';pouce.id='pouce';haut.id='haut';haut.type='button';piste.append(pouce);document.body.append(piste,haut);
 const H=()=>dom.scrollHeight-innerHeight;let glisse=false;
 const maj=()=>{const h=H(),long=h>innerHeight*1.5;piste.style.display=long?'block':'none';haut.style.display=long&&scrollY>500?'flex':'none';
  if(long)pouce.style.transform='translateY('+(Math.min(1,scrollY/h)*(piste.clientHeight-pouce.offsetHeight))+'px)'};
 const aller=y=>{const r=piste.getBoundingClientRect(),f=Math.min(1,Math.max(0,(y-r.top-pouce.offsetHeight/2)/(r.height-pouce.offsetHeight)));scrollTo(0,f*H())};
 haut.onclick=()=>scrollTo(0,0);
 pouce.addEventListener('pointerdown',e=>{glisse=true;pouce.setPointerCapture(e.pointerId);e.preventDefault()});
 pouce.addEventListener('pointermove',e=>{if(glisse)aller(e.clientY)});
 for(const t of ['pointerup','pointercancel'])pouce.addEventListener(t,()=>{glisse=false});
 piste.addEventListener('pointerdown',e=>{if(e.target===piste)aller(e.clientY)});
 addEventListener('scroll',maj,{passive:true});addEventListener('resize',maj);new MutationObserver(maj).observe($('liste'),{childList:true,subtree:true});maj()}
liste();fiche()})();
