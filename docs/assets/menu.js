(()=>{const R=document.body.dataset.racine,nav=document.getElementById('nav'),P=new URLSearchParams(location.search),moi=document.body.dataset.fic;
document.getElementById('bmenu').onclick=()=>document.body.classList.toggle('menu');
function lien(ico,texte,url,actif,nb){const a=document.createElement('a'),i=document.createElement('span');a.href=R+url;i.textContent=ico;a.append(i,texte);
 if(nb){const e=document.createElement('em');e.textContent=nb;a.append(e)}if(actif)a.className='on';nav.append(a)}
function titre(t){const b=document.createElement('b');b.textContent=t;nav.append(b)}
const libre=!moi&&!['auteur','genre','univers'].some(k=>P.get(k));
lien('⌂','Bibliothèque','index.html',libre,CATALOGUE.length);
lien('⌕','Recherche dans le texte','index.html#recherche');
const f=CATALOGUE.find(x=>x.slug===moi);
if(f){titre('Cette fiction');lien('☰','Sommaire','fictions/'+moi+'/index.html',!document.body.dataset.chap);
 try{const d=JSON.parse(localStorage.getItem('fic:'+moi)).dernier;if(d)lien('▶','Reprendre','fictions/'+moi+'/'+d+'.html#reprise')}catch(x){}}
for(const [nom,cle,ico,val] of [['Univers','univers','◎',x=>x.univers||[]],['Genres','genre','✦',x=>x.genres],['Auteurs','auteur','✎',x=>[x.auteur]]]){
 const n={};CATALOGUE.forEach(x=>val(x).forEach(v=>n[v]=(n[v]||0)+1));const l=Object.keys(n).sort((a,b)=>a.localeCompare(b,'fr'));
 if(l.length){titre(nom);l.forEach(v=>lien(ico,v,'index.html?'+cle+'='+encodeURIComponent(v),P.get(cle)===v,n[v]))}}
})();
