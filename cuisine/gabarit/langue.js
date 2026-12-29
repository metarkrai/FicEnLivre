/* Langue du site : choix mémorisé, sinon celle du navigateur (français si fr, anglais sinon). */
let LANGUE;try{LANGUE=localStorage.getItem('langue')}catch(e){}
if(LANGUE!=='fr'&&LANGUE!=='en')LANGUE=/^fr/i.test(navigator.language||'fr')?'fr':'en';
document.documentElement.lang=LANGUE;
const UI_EN={
'Sucré et salé':'Sweet and savoury','Toutes les familles':'All families','Tous les épisodes':'All episodes','Tous les types':'All types','Toutes les étiquettes':'All tags','Toutes les saisons':'All seasons','Conservation':'Preserving',
'Frise du manga':'Manga timeline','Les dossiers':'Feature files','Glossaire par pays':'Glossary by country','Quiz de cuisine':'Cooking quiz','Quiz':'Quiz','Carte des produits':'Produce map',
'Tout le dictionnaire':'Whole dictionary','Plats par origine':'Dishes by origin','Plats européens':'European dishes','Plats japonais':'Japanese dishes','Plats coréens':'Korean dishes','Plats chinois':'Chinese dishes','Plats d’Asie (hors Japon)':'Asian dishes (outside Japan)','Autres plats (Amériques, Océanie…)':'Other dishes (Americas, Oceania…)','Plats insolites':'Unusual dishes',
'Petites recettes':'Quick recipes','Préparation courte (30 min ou moins)':'Short preparation (30 min or less)','Très peu d’étapes (3 ou moins)':'Very few steps (3 or fewer)','Très peu d’étapes (4 ou moins)':'Very few steps (4 or fewer)','Simples : 4 étapes max, peu d’ingrédients':'Simple: 4 steps max, few ingredients','À sécher, fermenter ou conserver':'Drying, fermenting, preserving',
'Savoir-faire':'Know-how','Techniques':'Techniques','Ustensiles et accessoires':'Tools and utensils','Ingrédients':'Ingredients','Thèmes et notions':'Themes and concepts','Boulangerie':'Bakery','Pains':'Breads','Viennoiseries':'Viennoiserie','Pains japonais (Ja-pan)':'Japanese breads (Ja-pan)','Pains d’inspiration française':'French-inspired breads','Pâtisserie':'Pastry','Pâtes de pâtisserie (brisée, sablée, feuilletée, choux…)':'Pastry doughs (shortcrust, puff, choux…)','Techniques de boulangerie':'Baking techniques','Farines, levures et ingrédients':'Flours, yeasts and ingredients',
'☰ Menu':'☰ Menu','◐ Thème clair / sombre':'◐ Light / dark theme','Dictionnaire de recettes':'Recipe dictionary','Rechercher':'Search','Tous les tomes':'All volumes','Tout décocher':'Clear all','Chapitre':'Chapter','Ordre alphabétique':'Alphabetical order','Ordre du manga':'Manga order',
'✕ Fermer':'✕ Close','Thème : ':'Theme: ','Pour aller plus loin':'Going further','La recette':'The recipe','En images':'In pictures','Dans le manga':'In the manga','Dans ce thème':'In this theme','Voir aussi':'See also','Fiches qui en parlent':'Entries mentioning it','Noms et japonais':'Names and Japanese','Japonais':'Japanese','Romaji':'Romaji','Mot à mot':'Literally','Anglais':'English','Français':'French','Aussi':'Also','Petit lexique':'Mini glossary',
'Fiche non vérifiée, recette non testée.':'Unchecked entry, untested recipe.','Fiche complète':'Full entry','Grands thèmes culinaires':'Main culinary themes','Dossiers : ':'Feature files: ','↑ Haut':'↑ Top','✕ tous les pays':'✕ all countries','✕ tous les thèmes':'✕ all themes','+ pays':'+ countries','− pays':'− countries',
'Japon':'Japan','Chine':'China','Corée':'Korea','France':'France','Italie':'Italy','Autres':'Other',
'Tome ':'Volume ','chapitre ':'chapter ','Épisode ':'Episode ',
'Pas encore traduite.':'Not yet translated.',
'Dictionnaire':'Dictionary','Tout':'All','Produits':'Produce','Mots et histoire':'Words and history','Environnement':'Environment','Culture':'Culture','Santé':'Health','Société':'Society','Plats':'Dishes','Notions':'Concepts','Ustensiles':'Utensils','Autres pays':'Other countries','Tous':'All',
'Plats, ingrédients et techniques tirés des mangas culinaires. Les recettes sont des versions maison.':'Dishes, ingredients and techniques from cooking manga. The recipes are home versions.'};
const tr=s=>LANGUE==='en'?(UI_EN[s]??(typeof TERMES_EN!=='undefined'&&TERMES_EN[s])??s)||s:s;
addEventListener('DOMContentLoaded',()=>{if(LANGUE==='en')for(const e of document.querySelectorAll('[data-en]'))e.innerHTML=e.dataset.en;
 const b=document.createElement('button');b.type='button';b.id='bascule-langue';b.className='btn';
 b.textContent=LANGUE==='en'?'Français':'English';b.lang=LANGUE==='en'?'fr':'en';
 b.onclick=()=>{try{localStorage.setItem('langue',LANGUE==='en'?'fr':'en')}catch(e){}location.reload()};
 (document.getElementById('top')||document.body).append(b)});
