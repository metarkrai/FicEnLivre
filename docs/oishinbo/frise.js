(()=>{const el=(t,txt,c)=>{const e=document.createElement(t);if(txt)e.textContent=txt;if(c)e.className=c;return e};
const EN=LANGUE==='en';
const M=MANGAS.find(m=>m.cle==='oishinbo'),R=M.recettes,racine=document.getElementById('frise');
/* titre d'un chapitre dans la langue de la page, avec et sans son numéro de partie : (1), (1re partie), (Part 1), 前編, ① */
const titre=c=>EN?c.en:c.fr||c.en;
const sansPartie=s=>(s||'').replace(/\s*(?:[（(〈]\s*(?:前編|中編|後編|[0-9０-９]+|[0-9]+(?:re|e) partie|Part [0-9]+)\s*[）)〉]|前編|中編|後編|[①-⑳])\s*$/,'');
const pareil=s=>s.toLowerCase().replace(/’/g,"'").replace(/[\s!！?？.]+$/,'');
const lien=r=>{const a=el('a',r.nom);a.href='./#'+r.id;return a};
/* fiches principales : d'abord celles qui naissent dans le récit, plats et illustrées en tête */
const poids=(r,ns)=>(ns.includes(r.chap[0])?8:0)+(r.type==='plat'?4:0)+(r.image?2:0)+Math.min(1,(r.planches||[]).length/3);
/* miniatures des photos de Mugiwara325 (mw-CCC-… : CCC = chapitre), sans les pochettes, portraits et cartes */
const PAS_PHOTO=/^(powell|massey|kind|couverture|carte|coiffure|rikyu|masamune|kendo|iai|hara|rosanjin|rakugo|peluche|temari|lievre|esturgeon|encre|ecorce|barotrauma|noeud|vue|shoyu|mirin|bouteille|araignee|cuillere|brique)/;
const PHOTOS_CH=new Map(),deja=new Set();for(const r of R)for(const p of r.photos||[]){if(!p.ch||deja.has(p.src)||PAS_PHOTO.test(p.sujet))continue;deja.add(p.src);if(!PHOTOS_CH.has(p.ch))PHOTOS_CH.set(p.ch,[]);PHOTOS_CH.get(p.ch).push({id:r.id,image:p.src,nom:p.legende,photo:true})}
/* quatre au plus par récit, en alternant les chapitres */
const photosDe=ns=>{const l=[];for(let i=0;l.length<4&&i<4;i++)for(const n of ns){const x=(PHOTOS_CH.get(n)||[])[i];if(x&&l.length<4)l.push(x)}return l};
const tomes=new Map();for(const c of M.chapitres){if(!tomes.has(c.tome))tomes.set(c.tome,[]);tomes.get(c.tome).push(c)}
const blocs=new Map();
for(const [t,chs] of tomes){const d=el('details','','tome-f'),s=el('summary',tr('Tome ')+t+' ('+ANNEES[t]+') · ch. '+chs[0].n+(EN?' to ':' à ')+chs[chs.length-1].n);d.append(s);racine.append(d);blocs.set(t,d);
 let fait=false;const remplir=()=>{if(fait)return;fait=true;
  const arcs=[];for(const c of chs){const k=c.arc||'';if(!arcs.length||arcs[arcs.length-1][0]!==k||!k)arcs.push([k,[]]);arcs[arcs.length-1][1].push(c)}
  if(!chs[0].arc)d.append(el('p',EN?'Japanese titles, stories and themes to be completed when this volume has been read.':'Titres japonais, récits et thèmes à compléter quand ce tome sera lu.','surnom'));
  for(const [nom,cs] of arcs){const a=el('section','','recit'),ns=cs.map(c=>c.n);if(nom)a.append(el('h3',tr(nom)));
   if(cs[0].themes){const g=el('div');cs[0].themes.split(', ').forEach(x=>g.append(el('span',tr(x),'tag')));a.append(g)}
   /* chapitres qui se suivent sous le même titre, au numéro de partie près : une seule ligne */
   const suites=[];for(const c of cs){const cle=sansPartie(c.ja)+'|'+sansPartie(titre(c)),g=suites[suites.length-1];if(g&&g.cle===cle&&g.cs[g.cs.length-1].n===c.n-1)g.cs.push(c);else suites.push({cle,cs:[c]})}
   const o=el('ol');for(const {cs:g} of suites){const c=g[0],n=g.length,li=el('li');li.id='ch'+c.n;
    for(const x of g.slice(1)){const ancre=el('span');ancre.id='ch'+x.n;li.append(ancre)}
    li.append(el('b','ch. '+c.n+(n>1?'–'+g[n-1].n:'')));
    const ja=n>1?sansPartie(c.ja):c.ja,t=n>1?sansPartie(titre(c)):titre(c),parties=n>1?' ('+n+(EN?' parts':' parties')+')':'';
    if(ja){const j=el('span',ja);j.lang='ja';li.append(j)}
    /* le titre n'est pas répété quand c'est déjà celui du récit */
    if(!ja||!nom||pareil(t)!==pareil(tr(nom))){if(ja)li.append(document.createTextNode(' · '));li.append(el('span',t,EN||!c.fr?'en':''))}
    if(parties)li.append(document.createTextNode(parties));o.append(li)}a.append(o);
   const f=R.filter(r=>r.chap.some(n=>ns.includes(n))).sort((x,y)=>poids(y,ns)-poids(x,ns)||x.nom.localeCompare(y.nom,LANGUE));
   let im=VIGNETTES.filter(v=>ns.includes(v.ch)).slice(0,4).map(v=>({id:v.fiche,image:v.src,nom:v.legende}));if(!im.length)im=f.filter(r=>r.image&&ns.includes(r.chap[0])).slice(0,2);im=im.concat(photosDe(ns));if(im.length){const g=el('div','','images');for(const r of im){const l=el('a'),i=el('img');l.href='./#'+r.id;if(r.photo){l.className='mini-photo';l.title=r.nom}i.src=r.image;i.alt=tr(r.nom);i.loading='lazy';l.append(i);g.append(l)}a.append(g)}
   if(f.length){const g=el('div','','renvois');f.slice(0,6).forEach(r=>g.append(lien(r)));if(f.length>6){const p=el('a',(EN?'all entries (':'toutes les fiches (')+f.length+')');p.href=ns.length===1?'./?ordre=manga&ch='+ns[0]:'./?ordre=manga&tome='+t;g.append(p)}a.append(g)}
   d.append(a)}};
 d.addEventListener('toggle',()=>d.open&&remplir());d.remplir=remplir}
function viser(){const m=location.hash.match(/^#(ch|tome)(\d+)$/);let t=1,c;if(m){if(m[1]==='tome')t=+m[2];else{c=M.chapitres.find(x=>x.n===+m[2]);if(c)t=c.tome}}const d=blocs.get(t);if(!d)return;d.remplir();d.open=true;if(m)(c&&document.getElementById('ch'+c.n)||d).scrollIntoView({block:'center'})}
addEventListener('hashchange',viser);viser()})();
