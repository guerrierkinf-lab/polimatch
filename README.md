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
- `GM`, `GORD` : couleurs et ordre des groupes. `TH` : thèmes.
- Écrans : accueil (`ob`), quiz (`qz`), matchs (`ms`), détail d'un groupe (`gd`), récapitulatif par thème (`rc`), résultats (`res`), élections (`el`).
- `EL` : page élections (dates, candidats, propositions par thème avec source). Mise à jour à la main ; changer `EL.maj` à chaque relecture. Remplacer les candidats déclarés par la liste officielle du Conseil constitutionnel, attendue le 9 mars 2027.
- Partie en cours : réponses gardées dans `localStorage` (`pm-partie`), sur l'appareil seulement. « Recommencer » les efface ; elles sont ignorées si une des questions n'existe plus.
- Session : `L` (positions dans `DATA.V` des questions posées), `NV` (leur nombre), `ans` (réponses, dans l'ordre de `L`), `kind` (thème, ou vide en classique). `draw()` tire les questions : les 25 votes de base en classique, complétés en équilibrant les thèmes pour 50 et 100 ; par thème, les questions sans réponse d'abord.
- Réponses par thème : gardées dans `localStorage` (`pm-themes`, `{numéro de scrutin: 1 ou -1}`), sur l'appareil seulement. Le récapitulatif est proposé, jamais imposé.
- Mode nuit : variables CSS sous `:root[data-theme=dark]`, choix gardé dans `localStorage` (`pm-theme`), réglage du téléphone par défaut. Ne pas écrire de couleur en dur ; pour un texte à la couleur d'un groupe, utiliser `var(--t-XXX)` (contraste d'au moins 4,5 en mode jour).

## Règles de calcul

- Réponse : +1 (oui) ou -1 (non). Position d'un groupe : majorité entre pour et contre, avec au moins 5 voix ; sinon pas de position. Le champ `positionMajoritaire` des données de l'Assemblée est faux dans certains cas : toujours recalculer à partir de `decompteVoix`.
- Accord = part des votes communs où la réponse égale la position. Les abstentions et absences sont ignorées.
- Niveaux : Coup de coeur à partir de 80 %, Super Like à partir de 65 %, Match à partir de 50 %, avec au moins 8 votes (`MINV`).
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

1. Ajouter une ligne `numéro|question|en clair` sous le bon thème dans `tools/questions_theme.txt`. « Oui » doit toujours vouloir dire voter pour. Écrire à partir du texte officiel de l'amendement, pas de l'argumentaire de ses auteurs.
2. Lancer `amendements.py`, `build_dataset.py` puis `inject_data.py`. Un même numéro d'amendement sert à plusieurs textes : `amendements.py` exige le même numéro, la même date, le même résultat et le même auteur, et s'arrête s'il reste un doute.

## Changer une question du quiz classique de 25

1. Choisir un scrutin sur https://www.assemblee-nationale.fr (scrutin public sur un texte entier ou un article, pas une motion de censure) et ajouter son numéro à `SEL` dans `tools/build_dataset.py`.
2. Relancer les commandes ci-dessus.
3. Ajouter sa fiche dans `Q` de `index.html` (lire le dossier législatif avant d'écrire la question et le contexte ; la question doit être précise et neutre).
4. Choisir des votes qui divisent : sur beaucoup de textes, centre et droite votent pareil.

## Tester en local

```sh
python3 -m http.server 8000   # puis http://localhost:8000
```

## Limites connues

- Dans les votes sur amendements, les groupes du centre ont voté contre la plupart des propositions retenues : un non à tout rapproche d'eux. C'est écrit dans la partie « Méthode » de l'application.
- Aucun thème n'a 100 questions ; Sécurité, Immigration et Institutions en ont moins de 50.
- Quiz classique de 25 : un oui à tout rapproche du bloc majoritaire, car la plupart des textes retenus ont été adoptés.
- Pour certains textes (Corse, rétention, réponses immédiates), le contexte vient du texte déposé ou de la version finale ; la version votée peut différer.
- La table des circonscriptions date de 2017 ; les communes fusionnées ou renommées depuis sont ajoutées à partir du Code officiel géographique, sauf une trentaine de cas douteux (le site propose alors le choix manuel).
- Photos des députés : servies par l'Assemblée, avec repli sur les initiales.

Données : Assemblée nationale (data.assemblee-nationale.fr), ministère de l'Intérieur (data.gouv.fr), INSEE et La Poste (codes postaux, via `@etalab/decoupage-administratif`, Licence Ouverte). Outil de découverte, pas un sondage ni une consigne de vote.
