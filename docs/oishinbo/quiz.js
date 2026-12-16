const $=id=>document.getElementById(id),el=(t,x,c)=>{const e=document.createElement(t);if(x!=null)e.textContent=x;if(c)e.className=c;return e};
$('theme').onclick=()=>{const r=document.documentElement,s=r.dataset.theme?r.dataset.theme==='dark':matchMedia('(prefers-color-scheme:dark)').matches;r.dataset.theme=s?'light':'dark';try{localStorage.setItem('theme',r.dataset.theme)}catch(e){}};
$('bmenu').onclick=()=>document.body.classList.toggle('menu');
// mêmes boutons et même menu que sur le dictionnaire
for(const m of MANGAS){const a=el('a',m.titre,'btn');a.href='./?manga='+m.cle;$('mangas').append(a);
 const n=el('a',m.titre);n.href=a.href;n.append(el('em',String(m.recettes.length)));$('nav').append(n)}
{const q=el('a','Quiz de cuisine','on');q.href='quiz.html';$('nav').append(q)}
const mel=a=>{a=a.slice();for(let i=a.length-1;i>0;i--){const j=Math.floor(Math.random()*(i+1));[a[i],a[j]]=[a[j],a[i]]}return a};
const CATS=['Tout',...new Set(QUIZ.map(q=>q.c))];let cat='Tout';
CATS.forEach(c=>{const b=el('button',c,'btn'+(c===cat?' on':''));b.type='button';b.onclick=()=>{cat=c;[...$('onglets').children].forEach(x=>x.classList.toggle('on',x.textContent===c));depart()};$('onglets').append(b)});
let liste,i,score;
function depart(){liste=mel(QUIZ.filter(q=>cat==='Tout'||q.c===cat)).slice(0,10);i=0;score=0;question()}
function question(){const z=$('zone');z.replaceChildren();if(i>=liste.length){z.append(el('h2','Score : '+score+' / '+liste.length));const b=el('button','Rejouer','btn');b.type='button';b.onclick=depart;z.append(b);return}
 const q=liste[i];z.append(el('p','Question '+(i+1)+' sur '+liste.length+' · '+q.c,'compte'),el('h2',q.q));
 const rep=el('div');rep.style.cssText='display:grid;gap:8px;margin:12px 0';
 mel([q.a,...q.w]).forEach(o=>{const b=el('button',o,'btn');b.type='button';b.style.textAlign='left';b.onclick=()=>{[...rep.children].forEach(x=>{x.disabled=true;if(x.textContent===q.a)x.classList.add('on')});if(o===q.a)score++;
  z.append(el('p',o===q.a?'Bonne réponse.':'Non : la réponse est « '+q.a+' ».'));if(q.l){const f=(typeof MANGAS!=='undefined'?MANGAS.flatMap(m=>m.recettes):[]).find(r=>r.id===q.l);const a=el('a','Voir la fiche'+(f?' : '+f.nom:''));a.href='./?manga=oishinbo#'+q.l;a.style.display='block';a.style.margin='6px 0';z.append(a)}const s=el('button',i+1<liste.length?'Question suivante':'Voir le score','btn');s.type='button';s.onclick=()=>{i++;question()};z.append(s)};rep.append(b)});z.append(rep)}
depart();
