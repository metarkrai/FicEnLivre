(()=>{const el=(t,txt,c)=>{const e=document.createElement(t);if(txt)e.textContent=txt;if(c)e.className=c;return e};
const EN=LANGUE==='en';
const M=MANGAS.find(m=>m.cle==='oishinbo'),R=M.recettes,racine=document.getElementById('frise');
const lien=r=>{const a=el('a',r.nom);a.href='./#'+r.id;return a};
/* fiches principales : d'abord celles qui naissent dans le récit, plats et illustrées en tête */
const poids=(r,ns)=>(ns.includes(r.chap[0])?8:0)+(r.type==='plat'?4:0)+(r.image?2:0)+Math.min(1,(r.planches||[]).length/3);
const tomes=new Map();for(const c of M.chapitres){if(!tomes.has(c.tome))tomes.set(c.tome,[]);tomes.get(c.tome).push(c)}
const blocs=new Map();
for(const [t,chs] of tomes){const d=el('details','','tome-f'),s=el('summary',tr('Tome ')+t+' ('+ANNEES[t]+') · ch. '+chs[0].n+(EN?' to ':' à ')+chs[chs.length-1].n);d.append(s);racine.append(d);blocs.set(t,d);
 let fait=false;const remplir=()=>{if(fait)return;fait=true;
  const arcs=[];for(const c of chs){const k=c.arc||'';if(!arcs.length||arcs[arcs.length-1][0]!==k||!k)arcs.push([k,[]]);arcs[arcs.length-1][1].push(c)}
  if(!chs[0].arc)d.append(el('p',EN?'Japanese titles, stories and themes to be completed when this volume has been read.':'Titres japonais, récits et thèmes à compléter quand ce tome sera lu.','surnom'));
  for(const [nom,cs] of arcs){const a=el('section','','recit'),ns=cs.map(c=>c.n);if(nom)a.append(el('h3',tr(nom)));
   if(cs[0].themes){const g=el('div');cs[0].themes.split(', ').forEach(x=>g.append(el('span',tr(x),'tag')));a.append(g)}
   const o=el('ol');for(const c of cs){const li=el('li');li.id='ch'+c.n;li.append(el('b','ch. '+c.n));if(c.ja){const j=el('span',c.ja);j.lang='ja';li.append(j,document.createTextNode(' · '));if(EN)li.append(el('span',c.en,'en'));else li.append(document.createTextNode(c.fr+' '),el('span','('+c.en+')','en'))}else li.append(el('span',c.en,'en'));o.append(li)}a.append(o);
   const f=R.filter(r=>r.chap.some(n=>ns.includes(n))).sort((x,y)=>poids(y,ns)-poids(x,ns)||x.nom.localeCompare(y.nom,LANGUE));
   let im=VIGNETTES.filter(v=>ns.includes(v.ch)).slice(0,4).map(v=>({id:v.fiche,image:v.src,nom:v.legende}));if(!im.length)im=f.filter(r=>r.image&&ns.includes(r.chap[0])).slice(0,2);if(im.length){const g=el('div','','images');for(const r of im){const l=el('a'),i=el('img');l.href='./#'+r.id;i.src=r.image;i.alt=tr(r.nom);i.loading='lazy';l.append(i);g.append(l)}a.append(g)}
   if(f.length){const g=el('div','','renvois');f.slice(0,6).forEach(r=>g.append(lien(r)));if(f.length>6){const p=el('a',(EN?'all entries (':'toutes les fiches (')+f.length+')');p.href=ns.length===1?'./?ordre=manga&ch='+ns[0]:'./?ordre=manga&tome='+t;g.append(p)}a.append(g)}
   d.append(a)}};
 d.addEventListener('toggle',()=>d.open&&remplir());d.remplir=remplir}
function viser(){const m=location.hash.match(/^#(ch|tome)(\d+)$/);let t=1,c;if(m){if(m[1]==='tome')t=+m[2];else{c=M.chapitres.find(x=>x.n===+m[2]);if(c)t=c.tome}}const d=blocs.get(t);if(!d)return;d.remplir();d.open=true;if(m)(c&&document.getElementById('ch'+c.n)||d).scrollIntoView({block:'center'})}
addEventListener('hashchange',viser);viser()})();
