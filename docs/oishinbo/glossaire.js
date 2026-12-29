(()=>{const $=id=>document.getElementById(id),P=new URLSearchParams(location.search);
const el=(t,txt,c)=>{const e=document.createElement(t);if(txt)e.textContent=txt;if(c)e.className=c;return e};
const net=s=>s.normalize('NFD').replace(/[̀-ͯ]/g,'').toLowerCase();
const EN=LANGUE==='en';
const M=MANGAS.find(m=>m.cle===P.get('manga'))||MANGAS[0];
const pa=r=>[...new Set((r.pays||[]).flatMap(p=>p.split(/[\/,]/).map(x=>x.trim())).filter(x=>x&&x!=='Europe').map(x=>x==='autres'?'Autres':x))];
const GENRES=[['plats','Plats',['plat']],['ingredients','Ingrédients',['ingrédient','qualité']],['techniques','Techniques',['technique','fabrication']],['ustensiles','Ustensiles',['ustensile']],['autres','Notions',null]];
const genre=r=>(GENRES.find(g=>g[2]&&g[2].includes(r.type))||GENRES[4])[0];
for(const m of MANGAS){const b=el('button',m.titre);b.setAttribute('aria-pressed',m===M);b.onclick=()=>{const u=new URL(location);u.searchParams.set('manga',m.cle);u.searchParams.delete('pays');location=u};$('mangas').append(b)}
/* chaque geste rangé dans une grande fiche (ikejime…) a aussi sa ligne */
const gestes=M.recettes.filter(r=>r.type==='technique').flatMap(r=>Object.values(r.sections).join('\n').split(/^### /m).slice(1).map(b=>{const [titre,...reste]=b.split('\n');return {id:r.id,nom:titre.trim(),type:'technique',pays:r.pays,en_clair:(reste.join(' ').replace(/\[\[([^\]|]+\|)?([^\]]+)\]\]/g,'$2').match(/[^-\d\s].*?[.!?](?=\s|$)/)||[''])[0]}}).filter(x=>!/^(Ingrédients|Étapes|Ingredients|Steps)/.test(x.nom)));
const TOUT=[...M.recettes,...gestes];
const n={};for(const r of TOUT)for(const p of pa(r))n[p]=(n[p]||0)+1;
const TETE=['Japon','Chine','Corée','France'],pays=[...TETE.filter(p=>n[p]),...Object.keys(n).filter(p=>!TETE.includes(p)&&n[p]>=3).sort((a,b)=>n[b]-n[a])];
const petits=Object.keys(n).filter(p=>!pays.includes(p));
let choixP=P.get('pays')||pays[0],choixG=P.get('genre')||'plats';
function boutons(dest,liste,actif,poser){dest.replaceChildren();for(const [k,t] of liste){const b=el('button',t);b.setAttribute('aria-pressed',k===actif);b.onclick=()=>{poser(k);maj()};dest.append(b)}}
const dansPays=r=>choixP==='tous'?true:choixP==='divers'?pa(r).some(p=>petits.includes(p))||!pa(r).length:pa(r).includes(choixP);
function maj(){const q=net($('q').value.trim()),base=TOUT.filter(r=>r.type!=='thème'&&dansPays(r));
 boutons($('pays'),[...pays.map(p=>[p,tr(p)+' ('+n[p]+')']),['divers',tr('Autres pays')],['tous',tr('Tous')]],choixP,k=>choixP=k);
 boutons($('genres'),GENRES.map(g=>[g[0],tr(g[1])+' ('+base.filter(r=>genre(r)===g[0]).length+')']),choixG,k=>choixG=k);
 const l=base.filter(r=>genre(r)===choixG&&(!q||net([r.nom,r.japonais,r.romaji,r.anglais,r.francais,r.autres_noms,r.en_clair,r.fr_texte,r.en_tags].join(' ')).includes(q))).sort((a,b)=>a.nom.localeCompare(b.nom,LANGUE));
 $('compte').textContent=l.length+(EN?(l.length>1?' entries':' entry'):' entrée'+(l.length>1?'s':''));$('liste').replaceChildren();
 for(const r of l){const a=el('a'),v=el('div','','img'),t=el('div','','t');a.href='./?manga='+M.cle+'#'+r.id;
  if(r.image){const i=el('img');i.src=r.image;i.alt='';i.loading='lazy';v.append(i)}else v.textContent=(r.japonais||r.nom).slice(0,2);
  t.append(el('b',r.nom));const orig=[r.japonais,r.romaji].filter(Boolean).join(' · ');if(orig)t.append(el('span',orig));
  if(!EN&&r.anglais)t.append(el('span','EN : '+r.anglais));if(!EN&&r.francais&&net(r.francais)!==net(r.nom))t.append(el('span','FR : '+r.francais));
  if(r.en_clair)t.append(el('span',r.en_clair,'d'));a.append(v,t);$('liste').append(a)}
 const u=new URL(location);u.searchParams.set('pays',choixP);u.searchParams.set('genre',choixG);history.replaceState('','',u)}
if(EN){$('q').placeholder='Search a name';$('q').setAttribute('aria-label','Search a name')}$('q').oninput=maj;maj()})();
