# PoliMatch

Quiz politique façon appli de rencontre : on swipe oui ou non sur 25, 50 ou 100 vrais votes de l'Assemblée nationale (17e législature), tous sujets mélangés ou sur un seul thème, puis on découvre l'accord avec chaque groupe et chaque député, et avec le député de sa circonscription.

Site : https://guerrierkinf-lab.github.io/polimatch/ (GitHub Pages, branche `main`, dossier racine). Chaque push sur `main` met le site à jour en 1 à 2 minutes.

## Fichiers

| Fichier | Rôle |
|---|---|
| `index.html` | Toute l'application (HTML, CSS, JS, données embarquées). Aucune dépendance, aucune étape de build. |
| `sw.js`, `manifest.webmanifest`, `icons/` | Installation sur l'écran d'accueil et mode hors ligne (PWA). |
| `tools/` | Scripts qui régénèrent les données embarquées. |
| `data/` | Données téléchargées (non versionnées). |

## Dans `index.html`

- `const DATA={V,D,P,N}` : `V` scrutins (totaux et voix par groupe), `D` députés `[id, nom, groupe, département, circonscription, votes]` (votes : une lettre par scrutin, `+` pour, `-` contre, `0` abstention, `.` absent), `P` présidents de groupe, `N` effectifs.
- `V[i].o` et `V[i].w` : texte officiel de l'amendement (600 caractères au plus) et groupe qui l'a proposé, pour les votes sur un amendement.
- `const QT={...}` : questions courtes `{th, q, c}`, générées depuis `tools/questions_theme.txt`. Ne pas les modifier dans `index.html`.
- `const CC={...}` : communes par département et circonscription.
- `const CP={...}` : codes postaux, dans le même ordre que `CC` (format décrit dans `tools/build_postaux.py`).
- `Q` : fiche détaillée des 25 votes du quiz classique (`th` thème, `q` question, `c` contexte court, `m` mesures, `a` arguments, `n` note, `src` sources). Les clés sont les numéros de scrutin.
- `FI` : « Le chiffre à connaître », par numéro de scrutin (voir plus bas).
- `GM`, `GORD` : couleurs et ordre des groupes. `TH` : thèmes.
- Écrans : accueil (`ob`), quiz (`qz`), matchs (`ms`), détail d'un groupe (`gd`), récapitulatif par thème (`rc`), verdict d'un rencard (`rd`), résultats (`res`), élections (`el`), fiche d'un candidat (`fc`), choix des propositions sans les noms (`bt`).
- `EL` : page élections (dates, candidats, propositions par thème avec source). Mise à jour à la main ; changer `EL.maj` à chaque relecture. Remplacer les candidats déclarés par la liste officielle du Conseil constitutionnel, attendue le 9 mars 2027.
- `EP` : programme de chaque candidat de `EL.c` (même clé) : `l` liens officiels, `e` état du programme, `m` mesures en plus du résumé, par thème, avec source et date. Trois mesures au plus par thème pour tous les candidats ; pas de mesure sans source ouverte et lue ; sources : le candidat, son parti ou un média identifié, jamais un comparateur. `edu` (École) n'apparaît que dans la fiche (écran `fc`), pas dans la comparaison ni dans le choix sans les noms. Dans `EL.o`, le troisième champ est le site du candidat ou de son parti.
- Bouton retour du téléphone : `hist()` garde une entrée d'historique hors de l'accueil, et `popstate` ferme l'écran affiché. Tout nouvel écran doit être ouvert avec `V()` et ajouté à la liste de `popstate`.
- `icons/partage.png` : image d'aperçu du lien partagé (1200 × 630).
- Partie en cours : réponses gardées dans `localStorage` (`pm-partie`), sur l'appareil seulement. « Recommencer » les efface ; elles sont ignorées si une des questions n'existe plus.
- Session : `L` (positions dans `DATA.V` des questions posées), `NV` (leur nombre), `ans` (réponses, dans l'ordre de `L`), `kind` (thème, ou vide en classique). `draw()` tire les questions : les 25 votes de base au premier quiz classique, puis surtout des questions pas encore vues (`pm-vus`, numéros seulement) ; 25 votes de base complétés en équilibrant les thèmes pour 50 et 100 ; par thème, les questions sans réponse d'abord.
- Réponses par thème : gardées dans `localStorage` (`pm-themes`, `{numéro de scrutin: 1 ou -1}`), sur l'appareil seulement. Le récapitulatif est proposé, jamais imposé.
- `TECH` : numéros des questions pointues ou très locales, jamais tirées en classique et tirées en dernier dans les thèmes.
- `PRIO` : sujets demandés par les lecteurs (salaires, déficit, agences de l'État, prix agricoles, médecins, hôpital, chômage, loyers, Mercosur). Environ 7 sur 10 sont tirés en premier, tant qu'ils n'ont pas été vus (pas tous, pour laisser `draw()` équilibrer), dès qu'une partie classique dépasse les 25 votes de base.
- Rencard : après un match, 30 questions avec un groupe au choix (5 par thème ; un thème à court de nouvelles questions est complété par les autres, et une question déjà vue ne revient qu'en dernier recours). `posV()` accepte aussi, pour le rencard seulement, une position à 3 ou 4 voix unanimes, car GDR et LIOT votent souvent à moins de 5. `drawRdv()` équilibre les « oui » et les « non » du groupe ; le vote des groupes reste caché jusqu'au verdict. `rdv` garde la partie du match pendant ce temps et la rend à la sortie. Réponses dans `localStorage` (`pm-rencards`), à part des matches et du récapitulatif, effacées par un nouveau quiz.
- Mode nuit : variables CSS sous `:root[data-theme=dark]`, choix gardé dans `localStorage` (`pm-theme`), réglage du téléphone par défaut. Bouton « Jour / Nuit » (`.thb`) rempli par `paintTheme()`. Ne pas écrire de couleur en dur ; pour un texte à la couleur d'un groupe, utiliser `var(--t-XXX)` (contraste d'au moins 4,5 en mode jour).

- `PY` : pour chaque groupe, le parti, le candidat soutenu à la présidentielle, le fait qui le prouve et sa source. À relire en même temps que `EL`. LIOT n'est pas un parti : il n'apparaît que dans les matches.
- Haut de l'écran des matches (`paintPy()`) : les partis à moins de 5 points du premier sont présentés ensemble. Sous 70 % d'accord (`PMIN`), on dit qu'aucun parti ne se détache et on ne cite aucun candidat ; les résultats complets et le texte de partage suivent la même règle. Au quiz de 25, répondre au hasard atteint 60 % environ 7 fois sur 10, et 70 % environ 1 fois sur 7. Les raisons (`pyWhy()`) sont les votes que les autres groupes partagent le moins, un par thème si possible. Jamais de consigne de vote.
- « Choisir sans voir les noms » (`openBt()`) : propositions de `EL` mélangées au hasard, une par candidat et par thème. Le classement compte les propositions gardées ; un candidat sans proposition sur un thème est signalé. Ne rien écrire dans `EL` qui trahisse le candidat (nom, « selon lui », parti). Rien n'est enregistré.

## Règles de calcul

- Réponse : +1 (pour) ou -1 (contre), toujours dans le sens du vote, aussi dans `localStorage`. « Oui » veut dire pour, sauf pour les questions retournées (`r:1`), où « oui » veut dire contre ; `sg(k)` fait la traduction à la saisie et à l'affichage.
- Équilibre : 89 questions sur 268 sont retournées et `draw()` garde le plus équilibré de 300 tirages, pour que répondre toujours « oui » ou toujours « non » ne rapproche d'aucun groupe. `python3 tools/biais.py` le contrôle et échoue hors de 40 à 60 % par groupe et par thème.
- Position d'un groupe : majorité entre pour et contre, avec au moins 5 voix et sans que les abstentions dépassent les voix pour et contre ; sinon pas de position (`posG()`). Le champ `positionMajoritaire` des données de l'Assemblée est faux dans certains cas : toujours recalculer à partir de `decompteVoix`.
- Accord = part des votes communs où la réponse égale la position. Les autres abstentions et les absences sont ignorées.
- Niveaux : Coup de cœur à partir de 85 %, Super Like à partir de 75 %, Match à partir de 65 % (répondre au hasard donne environ 50 %).
- Un groupe n'est classé (`ranked()`) que s'il a pris position sur au moins la moitié des questions répondues (25 votes suffisent), et jamais moins de 8 (`minG()`). Toujours passer par `ranked()` pour désigner un groupe en tête. À moins de 5 points d'écart, les groupes sont affichés ensemble.
- « Sans avis » vaut 0 : gardé dans `pm-partie`, jamais dans `pm-themes`, ignoré dans les calculs.
- Le bouton « i » ne montre ni le résultat, ni l'auteur de l'amendement, ni le champ `n` de `Q` : ils s'affichent après la réponse. Ne pas mettre le résultat dans `c`, `m` ou `a`.
- Rencard (`verdict()`) : vrai match à partir de 70 % d'accord sur les 30 questions, partagé au-dessus de 50 %, coïncidence à 50 % ou moins, pas de verdict à moins de 15 réponses. « Sans avis » est ignoré. Mêmes seuils pour les 11 groupes. En répondant au hasard, on obtient un vrai match environ une fois sur cinquante.
- Députés : au moins 8 votes communs, classés par borne basse de Wilson.
- Groupe NI (non inscrits) exclu de la comparaison. Motions de censure exclues. Amendements acceptés seulement si leur texte officiel est retrouvé avec certitude (voir plus bas).
- Le groupe UDR a deux identifiants d'organe (`PO872880` et `PO847173`), tous deux rattachés à UDR.

## Mettre à jour les données

```sh
sh tools/download_data.sh              # télécharge dans ./data
python3 tools/amendements.py data      # tools/amendements.json (si questions_theme.txt a changé)
python3 tools/build_dataset.py data    # data/dataset.json (vérifie que les totaux de groupes égalent les totaux officiels)
pip install openpyxl
python3 tools/build_communes.py data   # data/communes.json
python3 tools/build_postaux.py data    # ajoute les communes fusionnées ou renommées, puis data/postaux.json
python3 tools/inject_data.py data      # réécrit DATA et QT, et CC et CP si leurs fichiers existent
```

## Ajouter une question courte (thèmes, classique 50 et 100)

1. Ajouter une ligne `numéro|question|en clair` sous le bon thème dans `tools/questions_theme.txt`. « Oui » veut dire voter pour. Avec un `-` devant le numéro, « oui » veut dire voter contre : la question doit alors être l'exact contraire du vote. Écrire à partir du texte officiel de l'amendement, pas de l'argumentaire de ses auteurs.
2. Lancer `amendements.py`, `build_dataset.py` puis `inject_data.py`. Un même numéro d'amendement sert à plusieurs textes : `amendements.py` exige le même numéro, la même date, le même résultat et le même auteur, et s'arrête s'il reste un doute.
3. Lancer `python3 tools/biais.py`. S'il échoue, retourner une ou plusieurs questions du thème.

## Changer une question du quiz classique de 25

1. Choisir un scrutin sur https://www.assemblee-nationale.fr (scrutin public sur un texte entier ou un article, pas une motion de censure) et ajouter son numéro à `SEL` dans `tools/build_dataset.py`.
2. Relancer les commandes ci-dessus.
3. Ajouter sa fiche dans `Q` de `index.html` (lire le dossier législatif avant d'écrire la question et le contexte ; la question doit être précise et neutre ; `r:1` si « oui » veut dire voter contre), puis lancer `python3 tools/biais.py`.
4. Choisir des votes qui divisent : sur beaucoup de textes, centre et droite votent pareil.

## Ajouter ou mettre à jour un chiffre à connaître

L'encart apparaît après la réponse, jamais avant (ni sur la carte, ni sous le bouton « i »), et dans les résultats. Il est facultatif : pas de chiffre vraiment lié à la question, pas d'encart. Dans `FI` de `index.html` :

1. Décrire ce sur quoi porte le vote (combien de personnes, combien d'euros, quelle durée), jamais l'effet supposé d'un « oui » ou d'un « non ».
2. Ne jamais écrire « donc », « seulement », « déjà », ni renvoyer à la réponse : le texte doit rester juste si la question est retournée (`r:1`).
3. Donner l'année, une limite du chiffre (`l`) et la source primaire avec sa date de parution. Ne pas confondre « immigré » et « étranger ».
4. Le volet « Plus de détails » (`d` et `g`) donne l'évolution, la répartition et les définitions. Mêmes règles, et chaque valeur doit se trouver dans une des sources de `s`.
5. Le volet « Comment lire ce chiffre » (`a`) donne un constat tiré des chiffres, puis deux lectures opposées, de longueur proche, sans nommer de parti. La lecture plutôt de gauche et la lecture plutôt de droite passent en premier environ une fois sur deux chacune.
6. Relire une fois par an : les chiffres de l'Insee sur les impôts, le logement et la population sont remplacés chaque année.

## Tester en local

```sh
python3 -m http.server 8000   # puis http://localhost:8000
```

## Limites connues

- L'équilibre des questions n'est pas parfait : répondre toujours « oui » donne entre 37 et 63 % d'accord selon le groupe et le tirage (44 à 58 % pour le quiz classique de 25). Les groupes qui votent presque toujours ensemble (DEM, EPR et HOR surtout) restent difficiles à départager.
- Aucun thème n'a 100 questions ; Sécurité, Immigration et Institutions en ont moins de 50.
- Pour certains textes (Corse, rétention, réponses immédiates), le contexte vient du texte déposé ou de la version finale ; la version votée peut différer.
- La table des circonscriptions date de 2017 ; les communes fusionnées ou renommées depuis sont ajoutées à partir du Code officiel géographique, sauf une trentaine de cas douteux (le site propose alors le choix manuel).
- Photos des députés : servies par l'Assemblée, avec repli sur les initiales.

Données : Assemblée nationale (data.assemblee-nationale.fr), ministère de l'Intérieur (data.gouv.fr), INSEE et La Poste (codes postaux, via `@etalab/decoupage-administratif`, Licence Ouverte). Outil de découverte, pas un sondage ni une consigne de vote.
