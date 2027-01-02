/* dossiers culture, santé, société, environnement ; années de parution des tomes (sorties japonaises) */
const ANNEES={"1": 1984, "2": 1985, "3": 1985, "4": 1985, "5": 1986, "6": 1986, "7": 1986, "8": 1986, "9": 1987, "10": 1987, "11": 1987, "12": 1987, "13": 1987, "14": 1988, "15": 1988, "16": 1988, "17": 1988, "18": 1988, "19": 1989, "20": 1989, "21": 1989, "22": 1989, "23": 1989, "24": 1990, "25": 1990, "26": 1990, "27": 1990, "28": 1990, "29": 1991, "30": 1991, "31": 1991, "32": 1991, "33": 1991, "34": 1992, "35": 1992, "36": 1992, "37": 1992, "38": 1993, "39": 1993, "40": 1993, "41": 1993, "42": 1993, "43": 1993, "44": 1994, "45": 1994, "46": 1994, "47": 1994, "48": 1994, "49": 1994, "50": 1995, "51": 1995, "52": 1995, "53": 1995, "54": 1995, "55": 1996, "56": 1996, "57": 1996, "58": 1996, "59": 1996, "60": 1997, "61": 1997, "62": 1997, "63": 1997, "64": 1997, "65": 1998, "66": 1998, "67": 1998, "68": 1998, "69": 1999, "70": 1999, "71": 1999, "72": 1999, "73": 1999, "74": 2000, "75": 2000, "76": 2000, "77": 2000, "78": 2000, "79": 2001, "80": 2001, "81": 2002, "82": 2002, "83": 2002, "84": 2003, "85": 2003, "86": 2003, "87": 2003, "88": 2004, "89": 2004, "90": 2004, "91": 2005, "92": 2005, "93": 2005, "94": 2006, "95": 2006, "96": 2006, "97": 2006, "98": 2007, "99": 2007, "100": 2007, "101": 2008, "102": 2008, "103": 2009, "104": 2010, "105": 2010, "106": 2011, "107": 2011, "108": 2012, "109": 2012, "110": 2013, "111": 2014};
const DOSSIERS=[
 {
  "id": "eau",
  "titre": "La qualité de l'eau",
  "cat": "Santé",
  "tomes": [
   1,
   11,
   19,
   60
  ],
  "ch": [
   1,
   92,
   171
  ],
  "manga": "Dès le premier récit, l'eau décide du goût du tofu, du dashi, du riz et du thé ; le chlore de l'eau du robinet est pointé du doigt. Le sujet revient avec la glace (tome 11) et le brassage du saké (tome 19). Le tome 60 annonce un duel sur l'eau.",
  "recul": "",
  "fiches": [
   "eau",
   "durete-eau",
   "sake",
   "the"
  ],
  "sources": []
 },
 {
  "id": "industriel",
  "titre": "Élevage et fabrication industriels",
  "cat": "Société",
  "tomes": [
   1,
   7,
   10
  ],
  "ch": [
   9,
   57,
   88,
   91
  ],
  "manga": "Le manga oppose les produits faits en grande série (poulet d'élevage intensif, tofu, lait de cantine chauffé à très haute température) au travail d'artisans et d'éleveurs.",
  "recul": "",
  "fiches": [
   "jidori",
   "fabrication-tofu",
   "poulet-croustillant"
  ],
  "sources": []
 },
 {
  "id": "curry",
  "titre": "D'où vient le curry ?",
  "cat": "Culture",
  "tomes": [
   5,
   12,
   24
  ],
  "ch": [
   39,
   108,
   109
  ],
  "manga": "Poudre maison (tome 5), curry japonais épais face aux currys d'Inde (tome 12), puis un long duel sur les origines et les mélanges d'épices (tome 24).",
  "recul": "Le curry est arrivé au Japon depuis l'Inde en passant par la Grande-Bretagne, à la fin de l'époque d'Edo et au début de Meiji. La marine japonaise, formée à l'anglaise, a aidé à le répandre. La sauce liée à la farine est une marque japonaise.",
  "fiches": [
   "curry-maison",
   "curry-japonais",
   "curry-os-a-moelle"
  ],
  "sources": [
   [
    "Marine japonaise (ministère de la Défense)",
    "https://www.mod.go.jp/msdf/kanmeshi/tip2.html"
   ],
   [
    "Macaroni, histoire du curry",
    "https://macaro-ni.jp/59574"
   ],
   [
    "Ambassade du Japon en France",
    "https://www.fr.emb-japan.go.jp/files/100594015.pdf"
   ]
  ]
 },
 {
  "id": "pesticides",
  "titre": "Pesticides et fruits importés",
  "cat": "Santé",
  "tomes": [
   9,
   14,
   36,
   105
  ],
  "ch": [
   72,
   73,
   129
  ],
  "manga": "Légumes sans pesticides pour le hamburger (tome 9), agrumes traités après récolte (tome 14), riz importé (tome 36), puis néonicotinoïdes et abeilles (tome 105).",
  "recul": "",
  "fiches": [
   "fruits-agrumes",
   "hamburger"
  ],
  "sources": []
 },
 {
  "id": "glutamate",
  "titre": "Glutamate et additifs",
  "cat": "Santé",
  "tomes": [
   9,
   11,
   38
  ],
  "ch": [
   79,
   98
  ],
  "manga": "Le glutamate ajouté est critiqué lors d'un test de bouillons (tome 9) ; puis viennent les additifs de la pâtisserie (tome 11) et ceux des nouilles (tome 38).",
  "recul": "Le comité d'experts FAO/OMS n'a pas jugé nécessaire de fixer une dose journalière limite pour le glutamate. L'agence européenne (EFSA) en a proposé une en 2017 : 30 mg par kilo de poids et par jour. Le débat scientifique sur ce chiffre continue.",
  "fiches": [
   "glutamate-ajoute",
   "ramen"
  ],
  "sources": [
   [
    "Évaluation JECFA (PubMed)",
    "https://pubmed.ncbi.nlm.nih.gov/10736380/"
   ],
   [
    "Avis EFSA 2017 (PMC)",
    "https://pmc.ncbi.nlm.nih.gov/articles/PMC7009848"
   ]
  ]
 },
 {
  "id": "coree",
  "titre": "La Corée à travers la table",
  "cat": "Culture",
  "tomes": [
   10,
   19,
   22
  ],
  "ch": [
   84,
   173
  ],
  "manga": "Le kimchi d'artisan face à celui d'hôtel (tome 10), les galettes coréennes (tome 19), puis un duel de cuisine coréenne (tome 22).",
  "recul": "",
  "fiches": [
   "kimchi",
   "chijimi",
   "coree"
  ],
  "sources": []
 },
 {
  "id": "riz",
  "titre": "Le riz : complet, blanc, importé",
  "cat": "Société",
  "tomes": [
   12,
   36
  ],
  "ch": [
   105,
   106
  ],
  "manga": "Riz complet contre riz blanc, avec des arguments de santé et d'agriculture (tome 12) ; puis la « guerre du riz » entre le Japon et les États-Unis sur l'importation et les pesticides après récolte (tome 36).",
  "recul": "En 1993, une mauvaise récolte a forcé le Japon à importer du riz en urgence. Les accords du GATT lui ont ensuite imposé un volume minimum d'importation, appliqué à partir de 1995.",
  "fiches": [
   "hama-nabe",
   "funazushi"
  ],
  "sources": [
   [
    "nippon.com",
    "https://www.nippon.com/ja/japan-data/h02475/"
   ],
   [
    "Ministère de l’Agriculture (MAFF)",
    "https://www.maff.go.jp/j/syouan/keikaku/soukatu/pdf/ma_hokoku.pdf"
   ]
  ]
 },
 {
  "id": "baleine",
  "titre": "La chasse à la baleine",
  "cat": "Culture",
  "tomes": [
   13,
   47,
   56,
   71,
   75,
   98
  ],
  "ch": [
   112,
   113,
   114,
   115,
   116
  ],
  "manga": "Cinq chapitres au tome 13 défendent la baleine comme patrimoine culinaire japonais face aux opposants à la chasse. Le sujet revient ensuite dans plusieurs tomes (cuisine d'après-guerre, cuisines régionales).",
  "recul": "La chasse commerciale est sous moratoire international depuis les années 1980. En 2014, la Cour internationale de justice a jugé que le programme japonais en Antarctique n'était pas scientifique. Le Japon a quitté la Commission baleinière et repris la chasse commerciale le 1er juillet 2019, dans ses eaux. Les opposants invoquent la protection des espèces.",
  "fiches": [
   "kujira"
  ],
  "sources": [
   [
    "Harvard International Review",
    "https://hir.harvard.edu/a-whale-of-a-problem-japans-whaling-policies-and-the-international-order"
   ],
   [
    "NPR",
    "https://www.npr.org/2018/12/26/680143270/japan-embraces-commercial-whaling-pulls-out-of-global-alliance-that-banned-pract"
   ]
  ]
 },
 {
  "id": "cuisine-maison",
  "titre": "La cuisine familiale qui se perd",
  "cat": "Société",
  "tomes": [
   15,
   33
  ],
  "ch": [
   135
  ],
  "manga": "La table familiale (tome 15), puis les foyers sans couteau et le recul de la cuisine maison (tome 33).",
  "recul": "",
  "fiches": [
   "cuisine-des-restes"
  ],
  "sources": []
 },
 {
  "id": "cru",
  "titre": "La viande crue",
  "cat": "Santé",
  "tomes": [
   18
  ],
  "ch": [
   159,
   160,
   161
  ],
  "manga": "Un duel entier autour de la viande de bœuf crue (1988).",
  "recul": "En avril 2011, une intoxication au yukhoe dans une chaîne de grillades a fait cinq morts au Japon. Des normes pour le bœuf cru sont entrées en vigueur en octobre 2011, et le foie de bœuf cru a été interdit en juillet 2012.",
  "fiches": [
   "yukke",
   "boeuf-choix",
   "foie-de-boeuf-cru"
  ],
  "sources": [
   [
    "Ministère de la Santé (MHLW)",
    "https://www.mhlw.go.jp/topics/bukyoku/iyaku/syoku-anzen/dl/pamph01_05.pdf"
   ]
  ]
 },
 {
  "id": "biere",
  "titre": "La guerre des bières « dry »",
  "cat": "Société",
  "tomes": [
   18
  ],
  "ch": [
   166,
   167
  ],
  "manga": "Deux chapitres critiquent la vogue des bières sèches, leur recette et leur manque de goût, face aux bières pur malt.",
  "recul": "",
  "fiches": [
   "biere-dry",
   "biere-pur-malt",
   "biere-service"
  ],
  "sources": []
 },
 {
  "id": "tchernobyl",
  "titre": "Tchernobyl et les aliments d'Europe",
  "cat": "Environnement",
  "tomes": [
   25
  ],
  "ch": [],
  "manga": "D'après les articles sur la version animée du duel des spaghettis, le récit écarte des ingrédients italiens à cause des retombées de Tchernobyl. Cet épisode de l'anime n'est plus diffusé.",
  "recul": "L'accident date du 26 avril 1986. Le Japon a fixé une limite de 370 Bq/kg de césium pour les aliments importés et renvoyait les lots au-dessus. Des produits comme des champignons séchés italiens ont encore été refoulés en 2001.",
  "fiches": [],
  "sources": [
   [
    "ATOMICA (agence japonaise de l’énergie atomique)",
    "https://atomica.jaea.go.jp/data/pdf/ATOMICA_09-01-04-07.pdf.zip"
   ],
   [
    "MHLW, lot refusé en 2001",
    "https://www.mhlw.go.jp/houdou/0111/h1108-2.html"
   ],
   [
    "Article sur les épisodes retirés",
    "https://keikenchi.com/summary-of-missed-treatment-oishinbo"
   ]
  ]
 },
 {
  "id": "nagara",
  "titre": "Le barrage de l'estuaire de la Nagara",
  "cat": "Environnement",
  "tomes": [
   39,
   104
  ],
  "ch": [],
  "manga": "Le manga prend position contre le barrage, au nom de la palourde shijimi et de l'ayu (tome 39), et y revient au tome 104.",
  "recul": "Toutes les vannes fonctionnent depuis juillet 1995. Des travaux locaux attribuent au barrage la chute des shijimi et de l'ayu ; l'exploitant met en avant la baisse du niveau des crues et l'eau douce pour les villes.",
  "fiches": [
   "ayu"
  ],
  "sources": [
   [
    "Comité d’Aichi",
    "https://www.pref.aichi.jp/uploaded/attachment/24990.pdf"
   ],
   [
    "Agence de l’eau, bilan de 30 ans",
    "https://www.pref.aichi.jp/uploaded/attachment/605928.pdf"
   ]
  ]
 },
 {
  "id": "chien",
  "titre": "Manger du chien, de la baleine ou rien",
  "cat": "Culture",
  "tomes": [
   56
  ],
  "ch": [],
  "manga": "Un débat sur ce qu'on accepte de manger d'une culture à l'autre : chien à Canton, baleine, végétarisme.",
  "recul": "",
  "fiches": [],
  "sources": []
 },
 {
  "id": "securite",
  "titre": "La sécurité des aliments",
  "cat": "Santé",
  "tomes": [
   101
  ],
  "ch": [],
  "manga": "Neuf chapitres sur la sécurité : produits importés, tsukemono, soupes instantanées, plats à emporter, sauce soja, semences.",
  "recul": "",
  "fiches": [],
  "sources": []
 },
 {
  "id": "environnement",
  "titre": "Alimentation et environnement",
  "cat": "Environnement",
  "tomes": [
   104,
   105
  ],
  "ch": [],
  "manga": "Barrages et rivières, marché de Toyosu, nucléaire, puis OGM, néonicotinoïdes, élevage au pâturage et forêts entretenues.",
  "recul": "",
  "fiches": [],
  "sources": [
   [
    "Présentation de l’éditeur (tome 105)",
    "https://www.shogakukan.co.jp/books/09183378"
   ]
  ]
 },
 {
  "id": "seisme",
  "titre": "Après le séisme de 2011",
  "cat": "Société",
  "tomes": [
   108
  ],
  "ch": [],
  "manga": "La reprise des pêcheurs, des cultivateurs et des artisans dans les zones touchées.",
  "recul": "",
  "fiches": [],
  "sources": []
 },
 {
  "id": "fukushima",
  "titre": "Fukushima",
  "cat": "Environnement",
  "tomes": [
   110,
   111
  ],
  "ch": [],
  "manga": "Deux tomes sur la région, ses plats, la contamination et le retour à la production. Un passage montre des saignements de nez attribués aux radiations.",
  "recul": "Ce passage a provoqué en 2014 une vive polémique : protestation de la ville de Futaba, ministres et préfecture, pour qui aucun lien n'était établi. L'éditeur a publié des avis pour et contre, modifié des répliques dans le tome 111, et la série s'est interrompue. L'auteur a maintenu sa position dans un livre en 2015.",
  "fiches": [],
  "sources": [
   [
    "Encyclopédie Imidas",
    "https://imidas.jp/genre/detail/L-130-0127.html"
   ]
  ]
 }
];
const VIGNETTES=[{"ch": 129, "src": "img/ffdd8b8d.webp", "fiche": "fruits-agrumes", "legende": "Citrons", "dossier": "pesticides"}, {"ch": 129, "src": "img/09b84cf7.webp", "fiche": "fruits-agrumes", "legende": "Citron pressé avec sa peau", "dossier": "pesticides"}, {"ch": 129, "src": "img/775fce49.webp", "fiche": "fruits-agrumes", "legende": "Citrons importés par bateau", "dossier": "pesticides"}, {"ch": 135, "src": "img/47b48824.webp", "fiche": "foie-gras", "legende": "La table familiale", "dossier": "cuisine-maison"}, {"ch": 135, "src": "img/8a85a29b.webp", "fiche": "foie-gras", "legende": "Le dîner servi", "dossier": "cuisine-maison"}, {"ch": 135, "src": "img/86a6ca9a.webp", "fiche": "foie-gras", "legende": "Foie gras en feuille de chou", "dossier": ""}, {"ch": 168, "src": "img/e3386d0a.webp", "fiche": "hojicha", "legende": "Feuilles de thé à griller", "dossier": ""}, {"ch": 168, "src": "img/0fb249a2.webp", "fiche": "hojicha", "legende": "Griller au-dessus de la braise", "dossier": ""}, {"ch": 168, "src": "img/8b10df5c.webp", "fiche": "hojicha", "legende": "Griller sur une feuille de papier", "dossier": ""}, {"ch": 168, "src": "img/0e8e305d.webp", "fiche": "hojicha", "legende": "Le thé grillé servi", "dossier": ""}, {"ch": 188, "src": "img/fa5d8f72.webp", "fiche": "asagayu-hyotei", "legende": "La sauce versée sur la bouillie", "dossier": ""}, {"ch": 189, "src": "img/b1f6010f.webp", "fiche": "kyudai-gayu", "legende": "Le congee servi", "dossier": ""}, {"ch": 190, "src": "img/eee37086.webp", "fiche": "botan-nabe", "legende": "Sanglier, légumes et marmite", "dossier": ""}, {"ch": 192, "src": "img/e633df6a.webp", "fiche": "hoba-yaki", "legende": "Le miso sur la feuille, au charbon", "dossier": ""}, {"ch": 193, "src": "img/13975601.webp", "fiche": "kajiki", "legende": "Sashimi de marlin rayé", "dossier": ""}, {"ch": 194, "src": "img/88436ce3.webp", "fiche": "sake-kasujiru", "legende": "La marmite de saumon", "dossier": ""}, {"ch": 195, "src": "img/6b85dc97.webp", "fiche": "onigiri", "legende": "Onigiri sur feuille de bambou", "dossier": ""}, {"ch": 196, "src": "img/bde25b6c.webp", "fiche": "karashi-mentaiko", "legende": "Les œufs entre deux kombu", "dossier": ""}, {"ch": 197, "src": "img/6e8a42f2.webp", "fiche": "sobagaki", "legende": "Les sobagaki façonnés", "dossier": ""}, {"ch": 198, "src": "img/a3601f87.webp", "fiche": "yam-nua", "legende": "La salade de bœuf à la thaïe", "dossier": ""}, {"ch": 199, "src": "img/6ab3f56c.webp", "fiche": "age-tofu-don", "legende": "Le donburi de tofu frit", "dossier": ""}, {"ch": 200, "src": "img/5cf7c4b5.webp", "fiche": "akogi-dengaku", "legende": "Les brochettes au miso", "dossier": ""}, {"ch": 201, "src": "img/de42e35a.webp", "fiche": "zaru-dofu", "legende": "Le tofu égoutté au panier", "dossier": ""}, {"ch": 202, "src": "img/448dc0ef.webp", "fiche": "jjigae", "legende": "La marmite de poisson", "dossier": ""}, {"ch": 203, "src": "img/760ca29b.webp", "fiche": "yaksik", "legende": "Le yaksik servi", "dossier": ""}, {"ch": 204, "src": "img/84672ca2.webp", "fiche": "piment-coreen", "legende": "Les piments du marché", "dossier": ""}, {"ch": 205, "src": "img/4c672393.webp", "fiche": "galbi", "legende": "Le galbi sur la grille", "dossier": ""}, {"ch": 206, "src": "img/0e626892.webp", "fiche": "shin-jaga", "legende": "Les pommes de terre nouvelles", "dossier": ""}, {"ch": 207, "src": "img/7438a5b0.webp", "fiche": "tokoroten", "legende": "Tokoroten et mitsumame", "dossier": ""}, {"ch": 208, "src": "img/8429d310.webp", "fiche": "chawanmushi", "legende": "Le chawanmushi géant", "dossier": ""}, {"ch": 209, "src": "img/06d6cdb4.webp", "fiche": "jambon-chinois-miel", "legende": "Le jambon au miel", "dossier": ""}, {"ch": 210, "src": "img/fcf6a780.webp", "fiche": "onigiri", "legende": "L'onigiri à l'umeboshi", "dossier": ""}, {"ch": 211, "src": "img/b9ad17ab.webp", "fiche": "katsuo-tataki", "legende": "La bonite sur glace", "dossier": ""}, {"ch": 212, "src": "img/7144aec3.webp", "fiche": "jingisukan", "legende": "Le gril à agneau", "dossier": ""}, {"ch": 213, "src": "img/2a61b585.webp", "fiche": "ika-okizuke", "legende": "Le calmar dans le shōyu", "dossier": ""}, {"ch": 214, "src": "img/ef16fecf.webp", "fiche": "soba", "legende": "Le soba nouveau", "dossier": ""}, {"ch": 215, "src": "img/36d6a942.webp", "fiche": "dobin-mushi", "legende": "Le dobin-mushi", "dossier": ""}, {"ch": 216, "src": "img/fe06b795.webp", "fiche": "moyashi", "legende": "Les germes", "dossier": ""}, {"ch": 217, "src": "img/9cb2612b.webp", "fiche": "poisson-blanc", "legende": "Les tranches transparentes", "dossier": ""}, {"ch": 218, "src": "img/51fb5a69.webp", "fiche": "curry-japonais", "legende": "Les roux de curry", "dossier": ""}, {"ch": 219, "src": "img/3f5616ee.webp", "fiche": "curry-aubergine", "legende": "Curry d'aubergine", "dossier": ""}, {"ch": 220, "src": "img/630b62ea.webp", "fiche": "piments-indiens", "legende": "Les piments de Colombo", "dossier": ""}, {"ch": 221, "src": "img/3a510ce7.webp", "fiche": "assiette-sri-lankaise", "legende": "Riz et currys", "dossier": ""}, {"ch": 222, "src": "img/71e7bb8a.webp", "fiche": "thali-rajasthan", "legende": "Le thali", "dossier": ""}, {"ch": 223, "src": "img/ed47b0b7.webp", "fiche": "murgh-curry", "legende": "Le curry de poulet", "dossier": ""}, {"ch": 224, "src": "img/5c894110.webp", "fiche": "chaat-masala", "legende": "L'amchur", "dossier": ""}, {"ch": 225, "src": "img/44aab971.webp", "fiche": "curry-crabe", "legende": "Le crabe de vase", "dossier": ""}, {"ch": 226, "src": "img/b0812ad5.webp", "fiche": "curry-porc-chaat", "legende": "Le curry de porc", "dossier": ""}, {"ch": 227, "src": "img/07140ac3.webp", "fiche": "spaghetti-carbonara", "legende": "La carbonara ratée", "dossier": ""}, {"ch": 228, "src": "img/791feb82.webp", "fiche": "spaghetti-carbonara", "legende": "La carbonara réussie", "dossier": ""}, {"ch": 229, "src": "img/83855551.webp", "fiche": "spaghetti-uni-ikura", "legende": "Pâtes à l'oursin", "dossier": ""}, {"ch": 230, "src": "img/8053954b.webp", "fiche": "aigamo", "legende": "Le canard en rosace", "dossier": ""}, {"ch": 231, "src": "img/ba74d1c7.webp", "fiche": "suiton", "legende": "Le suiton d'après-guerre", "dossier": ""}, {"ch": 232, "src": "img/049c1a2b.webp", "fiche": "daoxiaomian", "legende": "La pâte rabotée", "dossier": ""}, {"ch": 233, "src": "img/352f7582.webp", "fiche": "buri-daikon", "legende": "Le daikon à la sériole", "dossier": ""}, {"ch": 234, "src": "img/90e4de5e.webp", "fiche": "iwashi", "legende": "La sardine", "dossier": ""}, {"ch": 235, "src": "img/ca72a85a.webp", "fiche": "nabeyaki-udon", "legende": "Le nabeyaki udon", "dossier": ""}, {"ch": 236, "src": "img/3fa74101.webp", "fiche": "tai-joues", "legende": "Les joues de daurade", "dossier": ""}, {"ch": 237, "src": "img/26e98514.webp", "fiche": "fukahire", "legende": "L'aileron braisé", "dossier": ""}, {"ch": 238, "src": "img/a1db81f0.webp", "fiche": "goma-dofu", "legende": "Griller le sésame", "dossier": ""}, {"ch": 239, "src": "img/b56f5a58.webp", "fiche": "monaka", "legende": "Le monaka au muscat", "dossier": ""}, {"ch": 240, "src": "img/7eddbf07.webp", "fiche": "jiro-hoshigaki", "legende": "Le kaki mi-séché", "dossier": ""}, {"ch": 241, "src": "img/47b14216.webp", "fiche": "negima-nabe", "legende": "La marmite negima", "dossier": ""}, {"ch": 242, "src": "img/cd44c165.webp", "fiche": "canard-laque", "legende": "Le canard laqué", "dossier": ""}, {"ch": 243, "src": "img/64b93e4c.webp", "fiche": "age-onigiri", "legende": "La boulette au bouillon", "dossier": ""}, {"ch": 244, "src": "img/90af88a2.webp", "fiche": "hirame-karei", "legende": "Le sashimi de hirame", "dossier": ""}, {"ch": 245, "src": "img/f9a727d3.webp", "fiche": "gochiso", "legende": "Le peintre cuisine pour ses invités", "dossier": ""}, {"ch": 246, "src": "img/1624c1d2.webp", "fiche": "fukucha", "legende": "Le thé fukucha", "dossier": ""}, {"ch": 247, "src": "img/50d65cd9.webp", "fiche": "punch-sakura", "legende": "Le punch aux fleurs de cerisier", "dossier": ""}, {"ch": 248, "src": "img/ed615056.webp", "fiche": "sozai-kekkon", "legende": "Les deux boîtes de noces", "dossier": ""}, {"ch": 249, "src": "img/40ee1b55.webp", "fiche": "korokke", "legende": "La croquette et son chou", "dossier": ""}, {"ch": 250, "src": "img/54c1e48b.webp", "fiche": "megochi-tempura", "legende": "Le megochi frit", "dossier": ""}, {"ch": 251, "src": "img/a80b7230.webp", "fiche": "pizza-chicago", "legende": "La pizza de Chicago", "dossier": ""}, {"ch": 252, "src": "img/62486d29.webp", "fiche": "yuba-gratin", "legende": "Le gratin de yuba", "dossier": ""}, {"ch": 253, "src": "img/55dfca4a.webp", "fiche": "kamishio", "legende": "La daurade salée au papier", "dossier": ""}, {"ch": 254, "src": "img/ac5e1ea2.webp", "fiche": "bacon-charbon-sandwich", "legende": "Le bacon grillé sur la braise", "dossier": ""}, {"ch": 255, "src": "img/23ec19e0.webp", "fiche": "bacon-maison", "legende": "Le bacon fumé maison", "dossier": ""}, {"ch": 256, "src": "img/25466459.webp", "fiche": "tofuyo", "legende": "Le tōfuyō", "dossier": ""}, {"ch": 257, "src": "img/7637d419.webp", "fiche": "ashi-tebichi", "legende": "Le pied de porc mijoté", "dossier": ""}, {"ch": 258, "src": "img/4abf2695.webp", "fiche": "irabu-jiru", "legende": "L'irabu fumé et le kombu", "dossier": ""}, {"ch": 259, "src": "img/eecd6333.webp", "fiche": "soki-soba", "legende": "Le sōki soba", "dossier": ""}, {"ch": 260, "src": "img/bd561375.webp", "fiche": "tsunoman-sashimi", "legende": "Le sashimi de tsunoman", "dossier": ""}, {"ch": 261, "src": "img/69dc7411.webp", "fiche": "ukokkei-soupe", "legende": "Le bouillon de poule soie", "dossier": ""}, {"ch": 262, "src": "img/455a2f5a.webp", "fiche": "goya-champuru", "legende": "Le gōyā chanpurū du duel", "dossier": ""}, {"ch": 263, "src": "img/2eced4cb.webp", "fiche": "ramen-riz", "legende": "Le ramen et le bol de riz", "dossier": ""}, {"ch": 264, "src": "img/1add5d61.webp", "fiche": "aji-himono", "legende": "Le chinchard qui sèche", "dossier": ""}, {"ch": 265, "src": "img/a93d83ac.webp", "fiche": "udon-katsuobushi-umeboshi", "legende": "L'udon express", "dossier": ""}, {"ch": 266, "src": "img/793253d0.webp", "fiche": "awabi-shabu-shabu", "legende": "Le shabu-shabu d'ormeau", "dossier": ""}, {"ch": 267, "src": "img/17a7693b.webp", "fiche": "oyakodon", "legende": "L'oyakodon", "dossier": ""}, {"ch": 268, "src": "img/b74c4753.webp", "fiche": "gyokuro", "legende": "Le gyokuro à l'eau froide", "dossier": ""}, {"ch": 271, "src": "img/6b05a11a.webp", "fiche": "bonbochi-yakitori", "legende": "Les brochettes de croupion", "dossier": ""}, {"ch": 272, "src": "img/df864747.webp", "fiche": "hamo-nabe", "legende": "La marmite de hamo", "dossier": ""}, {"ch": 273, "src": "img/ff40057c.webp", "fiche": "caviar-service-russe", "legende": "Le caviar et ses garnitures", "dossier": ""}, {"ch": 274, "src": "img/2ab59455.webp", "fiche": "caviar-chazuke", "legende": "Le caviar en ochazuke", "dossier": ""}, {"ch": 275, "src": "img/cb14d8ca.webp", "fiche": "mukago", "legende": "Les mukago", "dossier": ""}, {"ch": 276, "src": "img/ee2b497c.webp", "fiche": "ikameshi", "legende": "Les calmars farcis", "dossier": ""}, {"ch": 277, "src": "img/bb7c07eb.webp", "fiche": "saumon-chrysantheme", "legende": "Le saumon aux chrysanthèmes", "dossier": ""}, {"ch": 278, "src": "img/1ffd3a0f.webp", "fiche": "saumon-peau-ventre", "legende": "Peau et ventre en rouleaux", "dossier": ""}, {"ch": 279, "src": "img/884852ff.webp", "fiche": "anisakis", "legende": "Le cycle de l'anisakis", "dossier": ""}, {"ch": 280, "src": "img/68152594.webp", "fiche": "sauce-rice", "legende": "Le sauce rice", "dossier": ""}, {"ch": 281, "src": "img/54de548f.webp", "fiche": "hoya", "legende": "Hoya et concombre au vinaigre", "dossier": ""}, {"ch": 282, "src": "img/f0d02aa4.webp", "fiche": "nasu-choisir", "legende": "Aubergines sautées au shōyu", "dossier": ""}, {"ch": 283, "src": "img/b308bc16.webp", "fiche": "mochi", "legende": "Le pilage du mochi", "dossier": ""}, {"ch": 284, "src": "img/b356cce7.webp", "fiche": "osechi", "legende": "Un repas d'osechi", "dossier": ""}, {"ch": 285, "src": "img/26d8693d.webp", "fiche": "nabe-sauce-blanche", "legende": "La marmite à la sauce blanche", "dossier": ""}, {"ch": 286, "src": "img/b6fd36fd.webp", "fiche": "tedorigama", "legende": "La bouilloire-marmite en fonte", "dossier": ""}, {"ch": 287, "src": "img/330ef876.webp", "fiche": "nabe", "legende": "La marmite au-dessus de l'âtre", "dossier": ""}, {"ch": 288, "src": "img/2c22bc41.webp", "fiche": "man-nabe", "legende": "La marmite à tout", "dossier": ""}, {"ch": 289, "src": "img/a29b5eac.webp", "fiche": "kani-nabe", "legende": "La patte de crabe qui s'ouvre", "dossier": ""}, {"ch": 308, "src": "img/198a2052.webp", "fiche": "kintaro-ame", "legende": "Des bonbons au même visage", "dossier": ""}, {"ch": 309, "src": "img/f28009d8.webp", "fiche": "tanuki-soba", "legende": "Le soba aux miettes de friture", "dossier": ""}, {"ch": 310, "src": "img/621a01a2.webp", "fiche": "yaki-tomorokoshi", "legende": "Deux épis de maïs", "dossier": ""}, {"ch": 311, "src": "img/80aa43df.webp", "fiche": "curry-nanban", "legende": "Katsudon et curry nanban", "dossier": ""}, {"ch": 312, "src": "img/4b7fc16b.webp", "fiche": "salade-laitue-bacon", "legende": "La laitue au bacon", "dossier": ""}, {"ch": 313, "src": "img/266a9553.webp", "fiche": "mayonnaise-maison", "legende": "La mayonnaise qui prend", "dossier": ""}, {"ch": 314, "src": "img/b0395792.webp", "fiche": "su", "legende": "Quatre vinaigres", "dossier": ""}, {"ch": 315, "src": "img/1c0b9c14.webp", "fiche": "sauces-mayonnaise", "legende": "La série de sauces", "dossier": ""}, {"ch": 316, "src": "img/64bbf37b.webp", "fiche": "salade-trempee", "legende": "La salade verte trempée", "dossier": ""}, {"ch": 317, "src": "img/7c715a39.webp", "fiche": "umeboshi", "legende": "Les ume au sel", "dossier": ""}, {"ch": 318, "src": "img/f7a7b398.webp", "fiche": "faisan-en-croute", "legende": "Le faisan en croûte", "dossier": ""}, {"ch": 319, "src": "img/2ff295fd.webp", "fiche": "tempura", "legende": "Les larves grillées", "dossier": ""}, {"ch": 320, "src": "img/45f9cd86.webp", "fiche": "kangourou", "legende": "Le rôti de kangourou", "dossier": ""}, {"ch": 321, "src": "img/9ab85ecb.webp", "fiche": "marron-glace", "legende": "Les marrons glacés", "dossier": ""}, {"ch": 322, "src": "img/60d461cc.webp", "fiche": "akagai-kiwi", "legende": "L'arche à la sauce kiwi", "dossier": ""}, {"ch": 323, "src": "img/5ba6aedb.webp", "fiche": "riz-parfume", "legende": "Deux bols de riz", "dossier": ""}, {"ch": 324, "src": "img/674a1201.webp", "fiche": "daikon-varietes", "legende": "Le daikon géant", "dossier": ""}, {"ch": 325, "src": "img/1d65f58d.webp", "fiche": "daikon-steak", "legende": "Le steak de daikon", "dossier": ""}, {"ch": 326, "src": "img/785983d6.webp", "fiche": "hiratake", "legende": "Des nameko sur une souche", "dossier": ""}, {"ch": 327, "src": "img/135c77ce.webp", "fiche": "yubeshi", "legende": "Le yubeshi tranché", "dossier": ""}, {"ch": 328, "src": "img/234d4e88.webp", "fiche": "aji-oshizushi", "legende": "Le sushi pressé de chinchard", "dossier": ""}, {"ch": 329, "src": "img/f925e8fa.webp", "fiche": "kamo-nanban", "legende": "Le kamo nanban", "dossier": ""}, {"ch": 330, "src": "img/63805465.webp", "fiche": "riz-de-marque", "legende": "Un bol de riz", "dossier": ""}, {"ch": 331, "src": "img/ee174178.webp", "fiche": "korokke", "legende": "Les croquettes", "dossier": ""}, {"ch": 332, "src": "img/aede991f.webp", "fiche": "pesticides-apres-recolte", "legende": "Les grains en cargo", "dossier": ""}, {"ch": 333, "src": "img/02751451.webp", "fiche": "funazushi", "legende": "Le funazushi", "dossier": ""}, {"ch": 334, "src": "img/9c07f581.webp", "fiche": "riz-de-marque", "legende": "La rizière", "dossier": ""}, {"ch": 335, "src": "img/e4912c34.webp", "fiche": "wasanbon", "legende": "Le sucre pétri à la main", "dossier": ""}, {"ch": 336, "src": "img/547ddd57.webp", "fiche": "oie-pie", "legende": "Les oies sur les braises", "dossier": ""}, {"ch": 337, "src": "img/cdb70c4a.webp", "fiche": "cuisine-aborigene", "legende": "La tortue cuite dans sa carapace", "dossier": ""}, {"ch": 338, "src": "img/0bbd1564.webp", "fiche": "barramundi", "legende": "Le barramundi à la coriandre", "dossier": ""}, {"ch": 339, "src": "img/0b5fdfb4.webp", "fiche": "fugu", "legende": "Le fugu en tranches fines", "dossier": ""}, {"ch": 340, "src": "img/5f3fef42.webp", "fiche": "onigiri", "legende": "Onigiri aux cinq garnitures", "dossier": ""}, {"ch": 341, "src": "img/aeb2e295.webp", "fiche": "iburigakko", "legende": "Les daikon pendus au-dessus du foyer", "dossier": ""}, {"ch": 342, "src": "img/080ba843.webp", "fiche": "hotaru-ika", "legende": "Les calmars lucioles", "dossier": ""}, {"ch": 343, "src": "img/75fcbea5.webp", "fiche": "aliments-alcalins", "legende": "Un repas varié", "dossier": ""}, {"ch": 180, "src": "img/ba7aa486.webp", "fiche": "matsutake", "legende": "Matsutake sur fougères", "dossier": ""}, {"ch": 180, "src": "img/59d6a550.webp", "fiche": "matsutake", "legende": "Grillés sur la braise", "dossier": ""}, {"ch": 180, "src": "img/7a097711.webp", "fiche": "matsutake", "legende": "Dobin-mushi", "dossier": ""}, {"ch": 191, "src": "img/fcc81e1c.webp", "fiche": "", "legende": "La grive, oiseau protégé", "dossier": ""}, {"ch": 191, "src": "img/8bffdfe5.webp", "fiche": "", "legende": "Les filets à oiseaux des braconniers", "dossier": ""}, {"ch": 191, "src": "img/a8cab0d0.webp", "fiche": "bento-jubako", "legende": "Le plateau du dîner chez Kaibara", "dossier": ""}, {"ch": 269, "src": "img/a8a69a74.webp", "fiche": "", "legende": "La table du menu de l'Ultime", "dossier": ""}, {"ch": 269, "src": "img/ffe43356.webp", "fiche": "", "legende": "Côtelettes d'agneau, nouilles et petits plats", "dossier": ""}, {"ch": 270, "src": "img/f2b9fd65.webp", "fiche": "", "legende": "Une assiette au dîner", "dossier": ""}, {"ch": 270, "src": "img/bee4bb8a.webp", "fiche": "", "legende": "Le plat sous sa cloche", "dossier": ""}, {"ch": 92, "src": "img/50b41f62.webp", "fiche": "eau", "legende": "Une montagne de glace pilée", "dossier": "eau"}, {"ch": 92, "src": "img/55dbc30a.webp", "fiche": "eau", "legende": "Des dômes de glace pilée en coupelle", "dossier": "eau"}, {"ch": 92, "src": "img/d88bc27a.webp", "fiche": "eau", "legende": "Un bloc de glace de cent mille ans", "dossier": "eau"}, {"ch": 92, "src": "img/7e877aa9.webp", "fiche": "whisky", "legende": "Un seul bloc de glace claire dans le verre", "dossier": "eau"}, {"ch": 98, "src": "img/58cf0c83.webp", "fiche": "glutamate-ajoute", "legende": "Gâteaux aux fraises en vitrine", "dossier": "glutamate"}, {"ch": 98, "src": "img/ae6a790b.webp", "fiche": "glutamate-ajoute", "legende": "Gâteau décoré d'un ruban", "dossier": "glutamate"}, {"ch": 98, "src": "img/79ede25a.webp", "fiche": "glutamate-ajoute", "legende": "Vitrine de gâteaux simples", "dossier": "glutamate"}, {"ch": 98, "src": "img/395620d5.webp", "fiche": "glutamate-ajoute", "legende": "Une part de gâteau au chocolat", "dossier": "glutamate"}, {"ch": 105, "src": "img/37d8f89c.webp", "fiche": "riz", "legende": "Le riz complet, noir et sec", "dossier": "riz"}, {"ch": 105, "src": "img/0510cb89.webp", "fiche": "riz", "legende": "Le riz blanc fumant", "dossier": "riz"}, {"ch": 106, "src": "img/4af00cdb.webp", "fiche": "riz", "legende": "Un grain de riz complet", "dossier": "riz"}, {"ch": 106, "src": "img/ac180eec.webp", "fiche": "riz", "legende": "Un champ de légumes", "dossier": "riz"}, {"ch": 106, "src": "img/3792cb83.webp", "fiche": "riz", "legende": "Des porcs élevés en plein air", "dossier": "riz"}, {"ch": 344, "src": "img/bd516c29.webp", "fiche": "ramen", "legende": "La camionnette-échoppe de ramen", "dossier": ""}, {"ch": 345, "src": "img/45fb75d0.webp", "fiche": "ramen", "legende": "Égoutter les nouilles", "dossier": ""}, {"ch": 346, "src": "img/a58bed02.webp", "fiche": "bouillon-ramen", "legende": "Remplir les bols de bouillon", "dossier": ""}, {"ch": 347, "src": "img/6cebc010.webp", "fiche": "bouillon-ramen", "legende": "La poule entière du bouillon", "dossier": ""}, {"ch": 348, "src": "img/b4f9e8ad.webp", "fiche": "kansui", "legende": "Les trois préparations de kansui", "dossier": ""}, {"ch": 349, "src": "img/e269aed8.webp", "fiche": "fabrication-chukamen", "legende": "La perche de bambou", "dossier": ""}, {"ch": 350, "src": "img/eac37535.webp", "fiche": "shoyu-ramen", "legende": "Le bol terminé", "dossier": ""}, {"ch": 351, "src": "img/589d2a96.webp", "fiche": "ramen", "legende": "Les clients reviennent", "dossier": ""}, {"ch": 352, "src": "img/ecbffd41.webp", "fiche": "umami", "legende": "Cinq flacons pour une réponse", "dossier": ""}, {"ch": 28, "src": "img/1bf161c1.webp", "fiche": "nigirizushi", "legende": "Le marché aux poissons de Tsukiji", "dossier": ""}, {"ch": 28, "src": "img/9032e1d2.webp", "fiche": "nigirizushi", "legende": "Le comptoir d’un restaurant de sushi", "dossier": ""}, {"ch": 28, "src": "img/0a4286d7.webp", "fiche": "nigirizushi", "legende": "Un nigiri tenu du bout des doigts", "dossier": ""}, {"ch": 33, "src": "img/048ee3ce.webp", "fiche": "tabac-et-gout", "legende": "Les plats servis chez le cuisinier", "dossier": ""}, {"ch": 33, "src": "img/d392263b.webp", "fiche": "tobiuo", "legende": "Un poisson volant sur la planche", "dossier": ""}, {"ch": 33, "src": "img/1cef8a67.webp", "fiche": "tobiuo", "legende": "Le poisson lavé en tranches fines", "dossier": ""}, {"ch": 33, "src": "img/68cc85ea.webp", "fiche": "fenpi", "legende": "Une galette de fécule en feuilles minces", "dossier": ""}, {"ch": 53, "src": "img/49526760.webp", "fiche": "tomate-mure", "legende": "Une tomate mûrie sur pied, coupée", "dossier": ""}, {"ch": 54, "src": "img/453dfbf8.webp", "fiche": "riz-pates-desserts", "legende": "Coupe d’une glace légère et d’une glace dense", "dossier": ""}, {"ch": 54, "src": "img/23cbe840.webp", "fiche": "riz-pates-desserts", "legende": "Une glace sans air, lourde en bouche", "dossier": ""}, {"ch": 55, "src": "img/189b7922.webp", "fiche": "riz-pates-desserts", "legende": "Une fraise mûre à point", "dossier": ""}, {"ch": 56, "src": "img/d01ed0f4.webp", "fiche": "nigirizushi", "legende": "Prendre le riz et le poisson", "dossier": ""}, {"ch": 56, "src": "img/94bc1cc7.webp", "fiche": "nigirizushi", "legende": "Les gestes du sushiya de près", "dossier": ""}, {"ch": 88, "src": "img/d95efda3.webp", "fiche": "riz-pates-desserts", "legende": "Des cartons de lait", "dossier": ""}, {"ch": 353, "src": "img/ba18a027.webp", "fiche": "yakitori", "legende": "Brochettes de poulet sur le gril", "dossier": ""}, {"ch": 354, "src": "img/e7028890.webp", "fiche": "biwa", "legende": "Un panier de biwa", "dossier": ""}, {"ch": 355, "src": "img/c6372923.webp", "fiche": "sesame", "legende": "Des graines de sésame", "dossier": ""}, {"ch": 356, "src": "img/f65b463c.webp", "fiche": "champagne", "legende": "La flûte à champagne", "dossier": ""}, {"ch": 357, "src": "img/3dae5dae.webp", "fiche": "onsen-yudofu", "legende": "La marmite de tofu", "dossier": ""}, {"ch": 358, "src": "img/fb5e17e4.webp", "fiche": "ayu", "legende": "L’ayu de la Nagara", "dossier": ""}, {"ch": 359, "src": "img/61673607.webp", "fiche": "shijimi", "legende": "Un panier de shijimi", "dossier": ""}, {"ch": 360, "src": "img/03cffae6.webp", "fiche": "ayu", "legende": "Les ayu grillés", "dossier": ""}, {"ch": 361, "src": "img/86b01652.webp", "fiche": "pasteque", "legende": "Des tranches de pastèque", "dossier": ""}, {"ch": 362, "src": "img/9ca1de02.webp", "fiche": "myoga", "legende": "Le myōga émincé", "dossier": ""}, {"ch": 363, "src": "img/c81cf13c.webp", "fiche": "saumon-tasmanie", "legende": "Les saumons de Tasmanie", "dossier": ""}, {"ch": 364, "src": "img/0bc4478f.webp", "fiche": "miel", "legende": "Le miel de leatherwood", "dossier": ""}, {"ch": 365, "src": "img/73953193.webp", "fiche": "emeu-steak-pomme-poire", "legende": "L’émeu aux fruits", "dossier": ""}, {"ch": 366, "src": "img/8b72fd45.webp", "fiche": "veau-de-lait-steak", "legende": "Le veau de lait grillé", "dossier": ""}, {"ch": 367, "src": "img/c587c606.webp", "fiche": "poisson-decoupe", "legende": "La pointe de l’ikejime", "dossier": ""}, {"ch": 368, "src": "img/a7369c7a.webp", "fiche": "satsumaimo-gohan", "legende": "Le riz à la patate douce", "dossier": ""}, {"ch": 369, "src": "img/9196c646.webp", "fiche": "umazura-usuzukuri", "legende": "Le poisson-bourse en deux façons", "dossier": ""}, {"ch": 370, "src": "img/18073719.webp", "fiche": "kanbutsu", "legende": "Frais et séché", "dossier": ""}, {"ch": 371, "src": "img/94b72878.webp", "fiche": "homard-negi-gingembre", "legende": "Le homard à la ciboule", "dossier": ""}, {"ch": 372, "src": "img/cba3eec9.webp", "fiche": "flaedlesuppe", "legende": "La soupe aux lanières de crêpe", "dossier": ""}, {"ch": 373, "src": "img/20cd0576.webp", "fiche": "soupe-pain-jaune", "legende": "Le consommé au pain", "dossier": ""}, {"ch": 374, "src": "img/a0160051.webp", "fiche": "mirugai-shabu-shabu", "legende": "Le mirugai à pocher", "dossier": ""}, {"ch": 375, "src": "img/e6a25bf2.webp", "fiche": "yamaimo-nukazuke", "legende": "L’igname au son", "dossier": ""}, {"ch": 376, "src": "img/b17c17aa.webp", "fiche": "yaki-udon", "legende": "Les udon sautés d’Ochiyo", "dossier": ""}, {"ch": 377, "src": "img/41793dd3.webp", "fiche": "datemaki", "legende": "Le datemaki", "dossier": ""}, {"ch": 378, "src": "img/c6dd5450.webp", "fiche": "osechi", "legende": "Les spécialités régionales", "dossier": ""}, {"ch": 379, "src": "img/6b828199.webp", "fiche": "zoni-ise-ebi", "legende": "Le zōni à la langouste", "dossier": ""}, {"ch": 380, "src": "img/bb7c1d9d.webp", "fiche": "sake-chahan", "legende": "Le riz sauté au saumon", "dossier": ""}, {"ch": 381, "src": "img/5fd444bc.webp", "fiche": "sake-ruibe", "legende": "Le saumon congelé tranché, en ruibe", "dossier": ""}, {"ch": 382, "src": "img/096907a2.webp", "fiche": "inaka-shiruko", "legende": "Le shiruko au mochi grillé", "dossier": ""}, {"ch": 383, "src": "img/bbb7e3e2.webp", "fiche": "tapioca-shiruko", "legende": "Le shiruko aux perles de tapioca", "dossier": ""}, {"ch": 384, "src": "img/90951c4e.webp", "fiche": "asagayu-hyotei", "legende": "Le plateau du gruau du matin", "dossier": ""}, {"ch": 385, "src": "img/04faddd2.webp", "fiche": "tonyu-dashi-an", "legende": "Le bol garni de tranches de youtiao", "dossier": ""}, {"ch": 386, "src": "img/b3229cd5.webp", "fiche": "pain-frais", "legende": "Pain, beurre et marmelade", "dossier": ""}, {"ch": 387, "src": "img/b9479e3f.webp", "fiche": "petit-dejeuner-japonais", "legende": "Le petit-déjeuner japonais de Yūzan", "dossier": ""}, {"ch": 388, "src": "img/0e459186.webp", "fiche": "hotate-gratin", "legende": "Le gratin en coquille", "dossier": ""}, {"ch": 389, "src": "img/d82df556.webp", "fiche": "namako-sunomono", "legende": "Une grande jatte de concombre de mer au vinaigre", "dossier": ""}, {"ch": 390, "src": "img/c1d8c779.webp", "fiche": "nanohana-zuke", "legende": "Les boutons de colza salés pour une nuit", "dossier": ""}, {"ch": 391, "src": "img/742d3a57.webp", "fiche": "sugomori-pain-soupe", "legende": "La tasse : pain, jaune d’œuf et consommé", "dossier": ""}, {"ch": 392, "src": "img/8e318c80.webp", "fiche": "amadai", "legende": "La pêche d’amadai blancs", "dossier": ""}, {"ch": 393, "src": "img/3ad9b9bc.webp", "fiche": "wakasa-yaki", "legende": "L’amadai rouge grillé à la mode de Wakasa", "dossier": ""}, {"ch": 394, "src": "img/4112f779.webp", "fiche": "boeuf-choix", "legende": "Un faux-filet de Sanda grillé au charbon, au sel seul", "dossier": ""}, {"ch": 395, "src": "img/206d6bab.webp", "fiche": "sandwichs-professeur", "legende": "Les sandwichs portés au bureau", "dossier": ""}, {"ch": 396, "src": "img/d9da3cd6.webp", "fiche": "udonsuki", "legende": "Les garnitures de l’udonsuki", "dossier": ""}, {"ch": 397, "src": "img/7af48740.webp", "fiche": "litchi", "legende": "Les litchis d’un rouge vif sur la branche", "dossier": ""}, {"ch": 398, "src": "img/230b1208.webp", "fiche": "crabe-spanner", "legende": "Le spanner crab, à la carapace en éventail", "dossier": ""}, {"ch": 399, "src": "img/47401d72.webp", "fiche": "autruche-steak-poivre-vert", "legende": "Le steak d’autruche au poivre vert", "dossier": ""}, {"ch": 400, "src": "img/843eff94.webp", "fiche": "barramundi-paperbark", "legende": "Le barramundi découvert dans son écorce", "dossier": ""}, {"ch": 401, "src": "img/54c51318.webp", "fiche": "sachertorte", "legende": "Le gâteau au chocolat du salon de thé", "dossier": ""}, {"ch": 402, "src": "img/6e606b33.webp", "fiche": "sachertorte", "legende": "La part de Sachertorte", "dossier": ""}, {"ch": 403, "src": "img/4629f6f8.webp", "fiche": "suzuki-ushio-jiru", "legende": "La soupe claire de bar au sel", "dossier": ""}, {"ch": 404, "src": "img/965bbbf5.webp", "fiche": "chou-bouillon-rosanjin", "legende": "Le chou seul dans son bouillon", "dossier": ""}, {"ch": 405, "src": "img/8033f320.webp", "fiche": "champignons", "legende": "Chapeau ouvert et chapeau fermé", "dossier": ""}, {"ch": 406, "src": "img/c11cc8d7.webp", "fiche": "terrine-foie-volaille", "legende": "Terrine de foies de volaille", "dossier": ""}, {"ch": 407, "src": "img/3cdb4c4c.webp", "fiche": "pattes-poulet-douchi", "legende": "Pattes de poulet à la cantonaise", "dossier": ""}, {"ch": 408, "src": "img/7b07036c.webp", "fiche": "hamo-kuzutataki", "legende": "Les incisions serrées du honekiri", "dossier": ""}, {"ch": 409, "src": "img/766b539b.webp", "fiche": "junsai", "legende": "Junsai au sudachi et wasabi", "dossier": ""}, {"ch": 410, "src": "img/34b72e3a.webp", "fiche": "porc-whisky", "legende": "Côte de porc aux oignons et shiitaké", "dossier": ""}, {"ch": 411, "src": "img/ad027d79.webp", "fiche": "ebi-shinjo-caviar", "legende": "La surprise : du caviar au cœur", "dossier": ""}, {"ch": 412, "src": "img/60ec5e59.webp", "fiche": "kohada", "legende": "Nigiri de shinko", "dossier": ""}, {"ch": 413, "src": "img/746f33bc.webp", "fiche": "bouze-sushi", "legende": "Nigiri de bōze et sudachi", "dossier": ""}, {"ch": 414, "src": "img/3c55c03c.webp", "fiche": "suppon-nabe", "legende": "La marmite ronde sur feu de coke", "dossier": ""}, {"ch": 415, "src": "img/f0278be7.webp", "fiche": "suppon-karaage", "legende": "Karaage de tortue et agrume", "dossier": ""}, {"ch": 416, "src": "img/2255ece7.webp", "fiche": "kaki-saison", "legende": "Huîtres ouverte et fermée", "dossier": ""}, {"ch": 417, "src": "img/819c1350.webp", "fiche": "haze-tempura", "legende": "Tempura de gobie", "dossier": ""}, {"ch": 418, "src": "img/404af490.webp", "fiche": "haze-wan", "legende": "Bol clair de gobie et yuzu", "dossier": ""}, {"ch": 419, "src": "img/efaf6454.webp", "fiche": "garlic-rice-gyu-don", "legende": "Le bol de bœuf terminé", "dossier": ""}, {"ch": 420, "src": "img/40b5b0ac.webp", "fiche": "tofu-kakushi-yakumi", "legende": "Le tofu nappé, d’apparence banale", "dossier": ""}, {"ch": 421, "src": "img/787485b7.webp", "fiche": "tofu-kakushi-yakumi", "legende": "Injecter la macération à la pipette", "dossier": ""}, {"ch": 435, "src": "img/e58b324c.webp", "fiche": "aji-himono", "legende": "Le petit-déjeuner japonais de Yûko", "dossier": ""}, {"ch": 436, "src": "img/ff925242.webp", "fiche": "fugu", "legende": "Les tranches de fugu et la marmite", "dossier": ""}, {"ch": 437, "src": "img/e85549c7.webp", "fiche": "yakitori", "legende": "Les brochettes sur la braise", "dossier": ""}, {"ch": 440, "src": "img/ad9c38df.webp", "fiche": "shojin", "legende": "Le plateau de cuisine du temple", "dossier": ""}, {"ch": 441, "src": "img/fc99116d.webp", "fiche": "sukiyaki", "legende": "Le sukiyaki dans sa marmite de fonte", "dossier": ""}, {"ch": 442, "src": "img/6bebf5cc.webp", "fiche": "pigeon-roti", "legende": "La salade de poitrine de pigeon", "dossier": ""}, {"ch": 443, "src": "img/53ed3e27.webp", "fiche": "aigamo-orange", "legende": "Le canard rôti à l’orange", "dossier": ""}, {"ch": 444, "src": "img/3bff5892.webp", "fiche": "aigamo-kunsei", "legende": "Le canard fumé", "dossier": ""}, {"ch": 422, "src": "img/e3f3964a.webp", "fiche": "shime-saba-sandwich", "legende": "Le sandwich au maquereau mariné", "dossier": ""}, {"ch": 423, "src": "img/903dbb11.webp", "fiche": "carpaccio-agneau", "legende": "Le carpaccio d’agneau aux copeaux de mozzarella", "dossier": ""}, {"ch": 424, "src": "img/55b682b8.webp", "fiche": "sencha", "legende": "La boîte à thé, la théière et les bols", "dossier": ""}, {"ch": 425, "src": "img/11db28e6.webp", "fiche": "konpeito", "legende": "Les grains qui roulent dans la bassine", "dossier": ""}, {"ch": 426, "src": "img/f52af9e1.webp", "fiche": "nama-fu-atsuage", "legende": "Le faux tofu frit, en nama-fu", "dossier": ""}, {"ch": 427, "src": "img/91747762.webp", "fiche": "hirame-karei", "legende": "Le cardeau en tranches fines au ponzu", "dossier": ""}, {"ch": 428, "src": "img/771cb1b6.webp", "fiche": "okara-hijiki", "legende": "L’okara à la carotte et à la hijiki", "dossier": ""}, {"ch": 430, "src": "img/8b86ba10.webp", "fiche": "kujira", "legende": "Trois tranches de queue de baleine crue", "dossier": ""}, {"ch": 431, "src": "img/c5fe5184.webp", "fiche": "repas-souzai-yuzan", "legende": "Le plateau « souverain » : un repas ordinaire", "dossier": ""}, {"ch": 432, "src": "img/0c3c4ec8.webp", "fiche": "oeuf-truffe", "legende": "La sauce à la truffe versée dans l’œuf", "dossier": ""}, {"ch": 433, "src": "img/e2a88b83.webp", "fiche": "soupe-ultime-suppon", "legende": "La soupe claire ambrée", "dossier": ""}, {"ch": 434, "src": "img/f57a2a3f.webp", "fiche": "kaiseki", "legende": "Le repas kaiseki", "dossier": ""}, {"ch": 445, "src": "img/cef46a61.webp", "fiche": "riz-thai", "legende": "Le riz thaï long, servi à l’assiette", "dossier": ""}, {"ch": 446, "src": "img/a8e1d975.webp", "fiche": "riz-thai", "legende": "La cocotte-minute, l’une des cuissons essayées", "dossier": ""}, {"ch": 447, "src": "img/d595eee8.webp", "fiche": "riz-thai", "legende": "Un sauté gras, qui va bien au riz long", "dossier": ""}, {"ch": 448, "src": "img/57993894.webp", "fiche": "riz-thai-bouilli", "legende": "Le riz jeté dans l’eau bouillante", "dossier": ""}, {"ch": 449, "src": "img/92e3dee0.webp", "fiche": "hamaguri", "legende": "Les hamaguri grillés sur la braise", "dossier": ""}, {"ch": 450, "src": "img/2b6ab027.webp", "fiche": "takenoko-sugata-yaki", "legende": "La pousse entière dans le gril à couvercle", "dossier": ""}, {"ch": 451, "src": "img/8488894d.webp", "fiche": "takenoko-sugata-yaki", "legende": "La pousse rôtie, tranchée et servie avec du tamari", "dossier": ""}, {"ch": 452, "src": "img/01426dd0.webp", "fiche": "takenoko-poulet-farci", "legende": "On farcit la pousse de poulet", "dossier": ""}, {"ch": 453, "src": "img/d764e6b4.webp", "fiche": "gomoku-gohan", "legende": "Le riz aux cinq garnitures", "dossier": ""}, {"ch": 454, "src": "img/5b1033c8.webp", "fiche": "gyu-misozuke", "legende": "Le bentō de bœuf au miso", "dossier": ""}, {"ch": 455, "src": "img/a990d6ac.webp", "fiche": "mul-kimchi", "legende": "Le bouillon de mul-kimchi", "dossier": ""}, {"ch": 456, "src": "img/81d2dfaa.webp", "fiche": "goma-dofu", "legende": "Junsai et goma-dōfu", "dossier": ""}, {"ch": 458, "src": "img/ffca8604.webp", "fiche": "hamo-kuzutataki", "legende": "Le hamo ébouillanté (otoshi)", "dossier": ""}, {"ch": 459, "src": "img/c4835d7b.webp", "fiche": "beignets-fromage-italiens", "legende": "Les beignets italiens au fromage", "dossier": ""}, {"ch": 460, "src": "img/2e69e2c3.webp", "fiche": "fromages", "legende": "Camembert et brie", "dossier": ""}, {"ch": 461, "src": "img/d14cbb34.webp", "fiche": "yoppara-ebi", "legende": "Les crevettes vivantes sous le couvercle", "dossier": ""}, {"ch": 462, "src": "img/11219586.webp", "fiche": "uzura-dango", "legende": "La boulette de caille en bouillon", "dossier": ""}, {"ch": 463, "src": "img/9589dd86.webp", "fiche": "uzura-medama-caviar", "legende": "L’œuf de caille sur caviar", "dossier": ""}, {"ch": 464, "src": "img/864c547a.webp", "fiche": "roti-boeuf-vin-rouge", "legende": "Le rôti de bœuf tranché et sa sauce", "dossier": ""}, {"ch": 466, "src": "img/cbe010f9.webp", "fiche": "jagaimo-potage", "legende": "Le potage de pommes de terre", "dossier": ""}, {"ch": 467, "src": "img/f0c33e3a.webp", "fiche": "daikon-suppon", "legende": "Le daikon sur le plat de Kenzan et Kōrin", "dossier": ""}, {"ch": 468, "src": "img/b2d93abe.webp", "fiche": "ika-dango-ankake", "legende": "Les boulettes de calmar en sauce liée", "dossier": ""}, {"ch": 469, "src": "img/49b076de.webp", "fiche": "mizutaki", "legende": "La marmite de poulet", "dossier": ""}, {"ch": 471, "src": "img/fdc0622d.webp", "fiche": "udon-tempura-korokke", "legende": "L’udon à la croquette et au tempura", "dossier": ""}, {"ch": 472, "src": "img/d290a9e4.webp", "fiche": "soba", "legende": "Le tempura soba du comptoir", "dossier": ""}, {"ch": 473, "src": "img/421790b0.webp", "fiche": "aramaki-jake", "legende": "Le saumon salé aramaki sur des feuilles de bambou", "dossier": ""}, {"ch": 474, "src": "img/2eb09eca.webp", "fiche": "aramaki-jake", "legende": "Saumon argenté et saumon en livrée de frai", "dossier": ""}, {"ch": 475, "src": "img/15a61c00.webp", "fiche": "cuisine-de-guerre", "legende": "Les boulettes de son", "dossier": ""}, {"ch": 476, "src": "img/2df342a2.webp", "fiche": "gyu-teriyaki-herbes", "legende": "Le menu de bœuf teriyaki", "dossier": ""}, {"ch": 477, "src": "img/b9ba8722.webp", "fiche": "gyu-teriyaki-herbes", "legende": "La menthe et la coriandre sur le bœuf", "dossier": ""}, {"ch": 479, "src": "img/89eb9b22.webp", "fiche": "consomme-tomate-the", "legende": "Le consommé dans sa marmite", "dossier": ""}, {"ch": 480, "src": "img/45b159e8.webp", "fiche": "sushi-thon-akami", "legende": "Cinq sushi de thon maigre", "dossier": ""}, {"ch": 481, "src": "img/997aad85.webp", "fiche": "nori-nita-ankake", "legende": "Le riz au nori juste mijoté", "dossier": ""}, {"ch": 482, "src": "img/85fe184b.webp", "fiche": "pot-au-feu", "legende": "Le pot-au-feu servi dans sa marmite", "dossier": ""}, {"ch": 483, "src": "img/c412ca62.webp", "fiche": "niku-yasai-itame", "legende": "Le sauté de porc et chou chinois", "dossier": ""}, {"ch": 484, "src": "img/4b097c57.webp", "fiche": "suya-yuba", "legende": "Le faux canard de yuba", "dossier": ""}, {"ch": 485, "src": "img/4e10a441.webp", "fiche": "udon", "legende": "Les udon lisses égouttés sur un tamis", "dossier": ""}, {"ch": 486, "src": "img/2eb5511c.webp", "fiche": "kagami-mochi-okaki", "legende": "Les morceaux de mochi frits et salés", "dossier": ""}, {"ch": 487, "src": "img/a80dcf01.webp", "fiche": "jibuni", "legende": "Le dressage dans un bol peu profond", "dossier": ""}, {"ch": 488, "src": "img/935928dd.webp", "fiche": "otoro-sumibiyaki", "legende": "L’ōtoro grillé, tranché comme un sashimi", "dossier": ""}, {"ch": 489, "src": "img/bc770ef5.webp", "fiche": "kuro-hanpen", "legende": "Les kuro hanpen de Yaizu", "dossier": ""}, {"ch": 490, "src": "img/811c3b56.webp", "fiche": "gomoku-shabu-shabu", "legende": "La marmite de shabu-shabu", "dossier": ""}, {"ch": 491, "src": "img/efcef17a.webp", "fiche": "cafe-eau-froide", "legende": "Le goutte-à-goutte d’eau froide", "dossier": ""}, {"ch": 492, "src": "img/42204607.webp", "fiche": "sawara-misozuke", "legende": "Le poisson enveloppé dans le miso", "dossier": ""}, {"ch": 493, "src": "img/89940d34.webp", "fiche": "hamaguri-shinjo-wan", "legende": "La quenelle de palourde en bol", "dossier": ""}, {"ch": 494, "src": "img/4fe450d3.webp", "fiche": "sanbai-zojo", "legende": "L’alcool ajouté pendant la guerre", "dossier": ""}, {"ch": 495, "src": "img/2afe4697.webp", "fiche": "ginjo-shu", "legende": "La cuisson du riz à la vapeur au koshiki", "dossier": ""}, {"ch": 496, "src": "img/d78ab559.webp", "fiche": "sake-classement", "legende": "Le saké fragile gardé au froid", "dossier": ""}, {"ch": 497, "src": "img/0bfde81d.webp", "fiche": "nigori-zake", "legende": "Le saké trouble versé", "dossier": ""}, {"ch": 498, "src": "img/422bfa5c.webp", "fiche": "junmai-shu", "legende": "Des junmai de petites brasseries", "dossier": ""}, {"ch": 499, "src": "img/54d562a2.webp", "fiche": "jambon-sandwich-americain", "legende": "Le sandwich au jambon en nombreuses tranches", "dossier": ""}, {"ch": 500, "src": "img/83f3dcbd.webp", "fiche": "yagara", "legende": "Le yagara en bouillon clair", "dossier": ""}, {"ch": 501, "src": "img/57393a73.webp", "fiche": "tachiuo", "legende": "Le poisson enveloppé dans une feuille", "dossier": ""}, {"ch": 502, "src": "img/01d1232c.webp", "fiche": "gopchang-guk", "legende": "La soupe d’abats rouge de piment", "dossier": ""}, {"ch": 503, "src": "img/fd24e879.webp", "fiche": "akebi-miso-age", "legende": "Les akebi farcis servis", "dossier": ""}, {"ch": 504, "src": "img/85efa221.webp", "fiche": "doner-kebab", "legende": "La broche verticale de viande", "dossier": ""}, {"ch": 505, "src": "img/a08e053f.webp", "fiche": "coco-sashimi", "legende": "Le « sashimi » blanc sur feuille de shiso", "dossier": ""}, {"ch": 506, "src": "img/d34f3ef1.webp", "fiche": "yose-tororo", "legende": "Le carré d’igname dans le bouillon", "dossier": ""}, {"ch": 507, "src": "img/ed27af24.webp", "fiche": "maguro-nakaochi", "legende": "Le thon haché servi au shiso", "dossier": ""}, {"ch": 508, "src": "img/5d64e9e4.webp", "fiche": "tako", "legende": "Le poulpe massé à la main", "dossier": ""}, {"ch": 509, "src": "img/0c7a658e.webp", "fiche": "ayu-sugatazushi", "legende": "Le sushi d’ayu coupé en bouchées", "dossier": ""}, {"ch": 510, "src": "img/b423c570.webp", "fiche": "wagashi", "legende": "Des pâtisseries japonaises variées", "dossier": ""}, {"ch": 511, "src": "img/e2203d78.webp", "fiche": "anko", "legende": "La cuisson des haricots au grand chaudron", "dossier": ""}, {"ch": 512, "src": "img/6ec9db83.webp", "fiche": "niboto", "legende": "La marmite de nibōtō au miso", "dossier": ""}, {"ch": 513, "src": "img/3e6418bc.webp", "fiche": "kiritanpo", "legende": "Les broches de riz devant la braise", "dossier": ""}, {"ch": 514, "src": "img/34c288e4.webp", "fiche": "kiritanpo-nabe", "legende": "La marmite sur la braise à Ōdate", "dossier": ""}, {"ch": 515, "src": "img/b118d992.webp", "fiche": "tai-shabu-nabe", "legende": "Le plat de daurade et de légumes", "dossier": ""}, {"ch": 517, "src": "img/d1c734f0.webp", "fiche": "agneau-mouton", "legende": "Les côtes d’agneau grillées", "dossier": ""}, {"ch": 518, "src": "img/a4bd48ec.webp", "fiche": "kinmedai-nabe", "legende": "Les morceaux passés dans le bouillon frémissant", "dossier": ""}, {"ch": 519, "src": "img/80180e40.webp", "fiche": "unshu-mikan", "legende": "Deux sortes de mandarines en paniers", "dossier": ""}, {"ch": 520, "src": "img/0558b786.webp", "fiche": "ika-sumi-jiru", "legende": "Le bol de soupe noire", "dossier": ""}, {"ch": 521, "src": "img/3c5e078e.webp", "fiche": "konnyaku", "legende": "L’assiette de sashimi de konjac", "dossier": ""}, {"ch": 522, "src": "img/240023be.webp", "fiche": "champagne-float", "legende": "Le champagne et son sorbet", "dossier": ""}, {"ch": 523, "src": "img/8f53bd41.webp", "fiche": "caviar-service-russe", "legende": "Un faux caviar et ses garnitures", "dossier": ""}, {"ch": 524, "src": "img/8ff7f1cf.webp", "fiche": "kinkan-aka-wain", "legende": "Un kumquat au vin rouge dans sa coupe", "dossier": ""}, {"ch": 525, "src": "img/d2e73dd5.webp", "fiche": "chocolat-somen", "legende": "La coupe de sōmen au chocolat", "dossier": ""}, {"ch": 526, "src": "img/9aa6827b.webp", "fiche": "ha-kau", "legende": "Les ha-kau dans leur panier", "dossier": ""}, {"ch": 527, "src": "img/54d710c0.webp", "fiche": "shamo", "legende": "Un coq shamo", "dossier": ""}, {"ch": 528, "src": "img/d26d5d4a.webp", "fiche": "shamo", "legende": "Deux coqs qui se battent", "dossier": ""}, {"ch": 529, "src": "img/0bb6e6db.webp", "fiche": "sekihan-manju", "legende": "Le riz rouge à l’intérieur", "dossier": ""}, {"ch": 530, "src": "img/d0f8b09f.webp", "fiche": "kushikatsu", "legende": "Les kushikatsu sortis de la friture", "dossier": ""}, {"ch": 531, "src": "img/6a71d3d2.webp", "fiche": "wasabi", "legende": "Une râpe à gros grain pour le wasabi", "dossier": ""}, {"ch": 532, "src": "img/0a5e5036.webp", "fiche": "teppanyaki-steak", "legende": "Le steak sur la plaque", "dossier": ""}, {"ch": 533, "src": "img/6e8cd767.webp", "fiche": "motsu-nabe-yomogi", "legende": "La marmite d’abats à la mode d’Okinawa", "dossier": ""}, {"ch": 534, "src": "img/cfd7831a.webp", "fiche": "milk-pudding", "legende": "Le pudding au lait démoulé", "dossier": ""}, {"ch": 535, "src": "img/7113b610.webp", "fiche": "kabocha-kinton", "legende": "Le kinton de potiron et le flan", "dossier": ""}, {"ch": 536, "src": "img/e0eccb88.webp", "fiche": "onigiri", "legende": "Les boules de riz de Kurita : riz du matin, sel marin et vieux umeboshi", "dossier": ""}, {"ch": 537, "src": "img/30200b40.webp", "fiche": "migas-oeufs-frits", "legende": "Les œufs posés sur le pain", "dossier": ""}, {"ch": 538, "src": "img/71da216e.webp", "fiche": "champignons", "legende": "Salade de champignons de Paris crus", "dossier": ""}, {"ch": 539, "src": "img/2cab50bb.webp", "fiche": "champignons-farcis-gratin", "legende": "Les deux champignons sortis du four", "dossier": ""}, {"ch": 540, "src": "img/6d9f8f64.webp", "fiche": "soba", "legende": "Le soba froid sur son tamis et sa sauce", "dossier": ""}, {"ch": 541, "src": "img/628fc8f1.webp", "fiche": "soba", "legende": "Le sarrasin cultivé en Tasmanie", "dossier": ""}, {"ch": 542, "src": "img/5c311f58.webp", "fiche": "truite-de-mer-confite", "legende": "La truite de mer sous sa couche de kombu", "dossier": ""}, {"ch": 543, "src": "img/9d1e36ff.webp", "fiche": "wallaby-steak", "legende": "Steak de wallaby, igname et épinards", "dossier": ""}, {"ch": 544, "src": "img/ff20f4a7.webp", "fiche": "crabe-geant-tasmanie", "legende": "Le crabe géant de Tasmanie sur son plat de fête", "dossier": ""}, {"ch": 545, "src": "img/4cac1e20.webp", "fiche": "tsukemono", "legende": "Les tsukemono des régions du Japon", "dossier": ""}, {"ch": 546, "src": "img/d8aa7d0b.webp", "fiche": "pie-champignons", "legende": "La tourte aux champignons", "dossier": ""}, {"ch": 547, "src": "img/0eb1896f.webp", "fiche": "negi-mochi-chinois", "legende": "La galette au poireau à la chinoise", "dossier": ""}, {"ch": 548, "src": "img/20e3578c.webp", "fiche": "funazushi", "legende": "Le funazushi tranché sur son plat", "dossier": ""}, {"ch": 549, "src": "img/6c2e8cca.webp", "fiche": "soba", "legende": "Le soba nouveau sur son tamis", "dossier": ""}, {"ch": 550, "src": "img/5001da49.webp", "fiche": "eau", "legende": "Les bassins d'une station de traitement", "dossier": ""}, {"ch": 551, "src": "img/3d9b2123.webp", "fiche": "mizumeshi", "legende": "L'eau versée sur le riz froid", "dossier": ""}, {"ch": 552, "src": "img/03b4d86a.webp", "fiche": "suzuki-arai", "legende": "Lever les filets de bar", "dossier": ""}, {"ch": 553, "src": "img/4d53197e.webp", "fiche": "suzuki-arai", "legende": "L'arai préparé à table", "dossier": ""}, {"ch": 554, "src": "img/f3b820ab.webp", "fiche": "gyu-nanban-age", "legende": "Le bœuf frit sur la demi-glace qui bout", "dossier": ""}, {"ch": 555, "src": "img/4f0ec735.webp", "fiche": "unagi-tsukudani", "legende": "Le tsukudani d'anguille au sanshō", "dossier": ""}, {"ch": 556, "src": "img/07a86e20.webp", "fiche": "tamago-dofu", "legende": "Le tamago-dofu lisse servi frais", "dossier": ""}, {"ch": 557, "src": "img/842af7df.webp", "fiche": "negi-tori-nabe", "legende": "Les negi, vedettes de la marmite", "dossier": ""}, {"ch": 558, "src": "img/cd237fc2.webp", "fiche": "shirasu-aburaage-don", "legende": "Le riz aux shirasu, aburaage et daikon", "dossier": ""}, {"ch": 559, "src": "img/ac5fb2b6.webp", "fiche": "hango-gohan", "legende": "Le riz dressé dans le couvercle intérieur", "dossier": ""}, {"ch": 560, "src": "img/0d8966ba.webp", "fiche": "umitanago", "legende": "Les umitanago mijotés", "dossier": ""}, {"ch": 561, "src": "img/35d15edb.webp", "fiche": "kobato-karaage", "legende": "Le pigeonneau frit, peau craquante", "dossier": ""}, {"ch": 562, "src": "img/07e5a321.webp", "fiche": "poulet-croustillant", "legende": "Le poulet frit découpé", "dossier": ""}, {"ch": 563, "src": "img/b57ecd6d.webp", "fiche": "kushikatsu", "legende": "Les bouchées piquées autour de l'huile", "dossier": ""}, {"ch": 564, "src": "img/76676061.webp", "fiche": "pajeon-busan", "legende": "La galette de Busan terminée", "dossier": ""}, {"ch": 565, "src": "img/90adfbe7.webp", "fiche": "jarret-boeuf-vin-rouge", "legende": "Le jarret fondant servi", "dossier": ""}, {"ch": 566, "src": "img/8c910c24.webp", "fiche": "chibusa-kushiyaki", "legende": "La brochette de tétine, blanche et grasse", "dossier": ""}, {"ch": 567, "src": "img/7c62c12c.webp", "fiche": "meat-pie-otoshi", "legende": "La tourte à la viande individuelle", "dossier": ""}, {"ch": 568, "src": "img/f1af31fc.webp", "fiche": "kabu-teba-farci", "legende": "Le navet farci d'ailes de poulet", "dossier": ""}, {"ch": 569, "src": "img/d1e81ce3.webp", "fiche": "fugu", "legende": "Le sashimi de fugu en chrysanthème", "dossier": ""}, {"ch": 570, "src": "img/41fa5145.webp", "fiche": "fugu", "legende": "La tranche tirée d'un seul geste", "dossier": ""}, {"ch": 571, "src": "img/4468f8f8.webp", "fiche": "pain-perdu-pancake", "legende": "Le sirop d'érable versé sur la galette froide", "dossier": ""}, {"ch": 572, "src": "img/ee3a374d.webp", "fiche": "himeji-butter-yaki", "legende": "Les rougets japonais au beurre", "dossier": ""}, {"ch": 573, "src": "img/4d94a507.webp", "fiche": "shiozake-kasuzuke", "legende": "Le menu tout saumon", "dossier": ""}, {"ch": 574, "src": "img/4111e1ca.webp", "fiche": "potage-poireaux-pommes-de-terre", "legende": "Le potage et son dôme de purée", "dossier": ""}, {"ch": 575, "src": "img/b158f7cc.webp", "fiche": "raifort-sashimi", "legende": "Les racines de raifort", "dossier": ""}, {"ch": 577, "src": "img/a5c86d74.webp", "fiche": "soupe-feves", "legende": "La soupe de fèves à la ciboulette", "dossier": ""}, {"ch": 578, "src": "img/4fa8c521.webp", "fiche": "tsukune-oyakodon", "legende": "Le bol aux boulettes et au mitsuba", "dossier": ""}, {"ch": 579, "src": "img/4d3ffd09.webp", "fiche": "oyako-katsudon", "legende": "Le katsudon de poulet", "dossier": ""}, {"ch": 580, "src": "img/81463fc2.webp", "fiche": "ume-chazuke-tenjin", "legende": "L’ochazuke à l’umeboshi et au nori", "dossier": ""}, {"ch": 599, "src": "img/a75c1ea4.webp", "fiche": "spaghetti-truffe-blanche", "legende": "Les spaghetti à la julienne de truffe blanche", "dossier": ""}, {"ch": 600, "src": "img/53b46581.webp", "fiche": "su", "legende": "On dépose le voile de bactéries sur la nouvelle cuve", "dossier": ""}, {"ch": 601, "src": "img/f18b4363.webp", "fiche": "ika-koban-age", "legende": "Les galettes de calmar frites", "dossier": ""}, {"ch": 602, "src": "img/e5353234.webp", "fiche": "the-noir", "legende": "Des feuilles de Darjeeling entières", "dossier": ""}, {"ch": 603, "src": "img/2a3048fb.webp", "fiche": "the-noir", "legende": "La cueillette en altitude à Sri Lanka", "dossier": ""}, {"ch": 604, "src": "img/5f09ea64.webp", "fiche": "the-noir", "legende": "Les bourgeons argentés dans le thé fini", "dossier": ""}, {"ch": 605, "src": "img/45c15efa.webp", "fiche": "sansho", "legende": "Un ebi-imo mijoté coiffé de kinome", "dossier": ""}, {"ch": 606, "src": "img/6032024a.webp", "fiche": "lau-hai-san", "legende": "Fruits de mer, nouilles et bouillon sur la table", "dossier": ""}, {"ch": 607, "src": "img/33eb9d33.webp", "fiche": "kaki-omelette", "legende": "Une part d’omelette aux huîtres", "dossier": ""}];

const DOSSIERS_EN={
"eau": {
"titre": "Water quality",
"manga": "From the very first story, water decides the taste of tofu, dashi, rice and tea; the chlorine in tap water is singled out. The subject returns with ice cream (volume 11) and sake brewing (volume 19). Volume 60 announces a duel over water.",
"recul": ""
},
"industriel": {
"titre": "Industrial farming and manufacturing",
"manga": "The manga contrasts mass-produced goods (intensively reared chicken, tofu, canteen milk heated to very high temperature) with the work of artisans and farmers.",
"recul": ""
},
"curry": {
"titre": "Where does curry come from?",
"manga": "Home-made powder (volume 5), thick Japanese curry against Indian curries (volume 12), then a long duel on the origins and spice blends (volume 24).",
"recul": "Curry reached Japan from India by way of Great Britain, at the end of the Edo period and the start of Meiji. The Japanese navy, trained on British lines, helped to spread it. The flour-thickened sauce is a Japanese hallmark.",
"srcn": [
"Japanese navy (Ministry of Defense)",
"Macaroni, history of curry",
"Embassy of Japan in France"
]
},
"pesticides": {
"titre": "Pesticides and imported fruit",
"manga": "Pesticide-free vegetables for the hamburger (volume 9), citrus treated after harvest (volume 14), imported rice (volume 36), then neonicotinoids and bees (volume 105).",
"recul": ""
},
"glutamate": {
"titre": "Glutamate and additives",
"manga": "Added glutamate is criticised during a broth test (volume 9); then come the additives in pastry (volume 11) and in noodles (volume 38).",
"recul": "The FAO/WHO expert committee did not consider it necessary to set a daily intake limit for glutamate. The European agency (EFSA) proposed one in 2017: 30 mg per kilo of body weight per day. The scientific debate on this figure continues.",
"srcn": [
"JECFA evaluation (PubMed)",
"EFSA opinion 2017 (PMC)"
]
},
"coree": {
"titre": "Korea through the table",
"manga": "Artisan kimchi against hotel kimchi (volume 10), Korean pancakes (volume 19), then a Korean cooking duel (volume 22).",
"recul": ""
},
"riz": {
"titre": "Rice: brown, white, imported",
"manga": "Brown rice against white rice, with health and farming arguments (volume 12); then the \"rice war\" between Japan and the United States over imports and post-harvest pesticides (volume 36).",
"recul": "In 1993, a poor harvest forced Japan to import rice urgently. The GATT agreements then imposed a minimum import volume, applied from 1995.",
"srcn": [
"nippon.com",
"Ministry of Agriculture (MAFF)"
]
},
"baleine": {
"titre": "Whaling",
"manga": "Five chapters in volume 13 defend whale as a Japanese culinary heritage against opponents of whaling. The subject returns in several volumes (post-war cooking, regional cuisines).",
"recul": "Commercial whaling has been under an international moratorium since the 1980s. In 2014, the International Court of Justice ruled that the Japanese programme in the Antarctic was not scientific. Japan left the Whaling Commission and resumed commercial whaling on 1 July 2019, in its own waters. Opponents invoke the protection of species.",
"srcn": [
"Harvard International Review",
"NPR"
]
},
"cuisine-maison": {
"titre": "Home cooking being lost",
"manga": "The family table (volume 15), then homes without a kitchen knife and the decline of home cooking (volume 33).",
"recul": ""
},
"cru": {
"titre": "Raw meat",
"manga": "A whole duel around raw beef (1988).",
"recul": "In April 2011, a yukhoe food poisoning at a grill restaurant chain killed five people in Japan. Standards for raw beef came into force in October 2011, and raw beef liver was banned in July 2012.",
"srcn": [
"Ministry of Health (MHLW)"
]
},
"biere": {
"titre": "The \"dry\" beer war",
"manga": "Two chapters criticise the craze for dry beers, their recipe and lack of taste, against all-malt beers.",
"recul": ""
},
"tchernobyl": {
"titre": "Chernobyl and food from Europe",
"manga": "According to articles on the animated version of the spaghetti duel, the story rules out Italian ingredients because of Chernobyl fallout. This anime episode is no longer broadcast.",
"recul": "The accident dates from 26 April 1986. Japan set a limit of 370 Bq/kg of caesium for imported food and sent back lots above it. Products such as dried Italian mushrooms were still being refused in 2001.",
"srcn": [
"ATOMICA (Japan Atomic Energy Agency)",
"MHLW, lot refused in 2001",
"Article on the withdrawn episodes"
]
},
"nagara": {
"titre": "The Nagara estuary dam",
"manga": "The manga takes a stand against the dam, for the sake of the shijimi clam and the ayu (volume 39), and returns to it in volume 104.",
"recul": "All the gates have been operating since July 1995. Local studies blame the dam for the fall in shijimi and ayu; the operator points to lower flood levels and fresh water for the towns.",
"srcn": [
"Aichi committee",
"Water agency, 30-year review"
]
},
"chien": {
"titre": "Eating dog, whale or nothing",
"manga": "A debate on what people accept to eat from one culture to another: dog in Canton, whale, vegetarianism.",
"recul": ""
},
"securite": {
"titre": "Food safety",
"manga": "Nine chapters on safety: imported products, tsukemono, instant soups, takeaway food, soy sauce, seeds.",
"recul": ""
},
"environnement": {
"titre": "Food and the environment",
"manga": "Dams and rivers, Toyosu market, nuclear power, then GMOs, neonicotinoids, pasture farming and managed forests.",
"recul": "",
"srcn": [
"Publisher's presentation (volume 105)"
]
},
"seisme": {
"titre": "After the 2011 earthquake",
"manga": "The recovery of fishers, growers and artisans in the affected areas.",
"recul": ""
},
"fukushima": {
"titre": "Fukushima",
"manga": "Two volumes on the region, its dishes, contamination and the return to production. One passage shows nosebleeds attributed to radiation.",
"recul": "This passage caused a heated controversy in 2014: protests from the town of Futaba, ministers and the prefecture, for whom no link was established. The publisher printed opinions for and against, changed lines in volume 111, and the series was suspended. The author maintained his position in a book in 2015.",
"srcn": [
"Imidas encyclopedia"
]
}
};
if(typeof LANGUE!=='undefined'&&LANGUE==='en'){for(const d of DOSSIERS){const e=DOSSIERS_EN[d.id];if(!e)continue;const{srcn,...t}=e;Object.assign(d,t);if(srcn)d.sources=d.sources.map((s,i)=>[srcn[i]||s[0],s[1]])}}
