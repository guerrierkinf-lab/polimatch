# PoliMatch

Quiz politique façon appli de rencontre : on swipe oui ou non sur 25 vrais votes de l'Assemblée nationale (17e législature), puis on découvre l'accord avec chaque groupe et chaque député, et avec le député de sa circonscription.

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
- `const CC={...}` : communes par département et circonscription.
- `const CP={...}` : codes postaux, dans le même ordre que `CC` (format décrit dans `tools/build_postaux.py`).
- `Q` : fiche de chaque scrutin (`th` thème, `q` question, `c` contexte court, `m` mesures, `a` arguments, `n` note, `src` sources). Les clés sont les numéros de scrutin.
- `GM`, `GORD` : couleurs et ordre des groupes. `TH` : thèmes.
- Écrans : accueil (`ob`), quiz (`qz`), matchs (`ms`), détail d'un groupe (`gd`), résultats (`res`), élections (`el`).
- `EL` : page élections (dates, candidats, propositions par thème avec source). Mise à jour à la main ; changer `EL.maj` à chaque relecture. Remplacer les candidats déclarés par la liste officielle du Conseil constitutionnel, attendue le 9 mars 2027.
- Partie en cours : réponses gardées dans `localStorage` (`pm-partie`), sur l'appareil seulement. « Recommencer » les efface ; elles sont ignorées si la liste des scrutins change.
- Mode nuit : variables CSS sous `:root[data-theme=dark]`, choix gardé dans `localStorage` (`pm-theme`), réglage du téléphone par défaut. Ne pas écrire de couleur en dur ; pour un texte à la couleur d'un groupe, utiliser `var(--t-XXX)` (contraste d'au moins 4,5 en mode jour).

## Règles de calcul

- Réponse : +1 (oui) ou -1 (non). Position d'un groupe : majorité entre pour et contre, avec au moins 5 voix ; sinon pas de position. Le champ `positionMajoritaire` des données de l'Assemblée est faux dans certains cas : toujours recalculer à partir de `decompteVoix`.
- Accord = part des votes communs où la réponse égale la position. Les abstentions et absences sont ignorées.
- Niveaux : Coup de coeur à partir de 80 %, Super Like à partir de 65 %, Match à partir de 50 %, avec au moins 8 votes (`MINV`).
- Députés : au moins 8 votes communs, classés par borne basse de Wilson.
- Groupe NI (non inscrits) exclu de la comparaison. Motions de censure et amendements exclus (pas de contenu exploitable).
- Le groupe UDR a deux identifiants d'organe (`PO872880` et `PO847173`), tous deux rattachés à UDR.

## Mettre à jour les données

```sh
sh tools/download_data.sh              # télécharge dans ./data
python3 tools/build_dataset.py data    # data/dataset.json (vérifie que les totaux de groupes égalent les totaux officiels)
pip install openpyxl
python3 tools/build_communes.py data   # data/communes.json
python3 tools/build_postaux.py data    # ajoute les communes fusionnées ou renommées, puis data/postaux.json
python3 tools/inject_data.py data      # réécrit les lignes DATA, CC et CP de index.html
```

## Ajouter ou changer une question

1. Choisir un scrutin sur https://www.assemblee-nationale.fr (scrutin public sur un texte entier ou un article, pas une motion de censure) et ajouter son numéro à `SEL` dans `tools/build_dataset.py`.
2. Relancer les commandes ci-dessus.
3. Ajouter sa fiche dans `Q` de `index.html` (lire le dossier législatif avant d'écrire la question et le contexte ; la question doit être précise et neutre).
4. Choisir des votes qui divisent : sur beaucoup de textes, centre et droite votent pareil.

## Tester en local

```sh
python3 -m http.server 8000   # puis http://localhost:8000
```

## Limites connues

- Un oui à tout rapproche du bloc majoritaire, car la plupart des textes retenus ont été adoptés.
- Pour certains textes (Corse, rétention, réponses immédiates), le contexte vient du texte déposé ou de la version finale ; la version votée peut différer.
- La table des circonscriptions date de 2017 ; les communes fusionnées ou renommées depuis sont ajoutées à partir du Code officiel géographique, sauf une trentaine de cas douteux (le site propose alors le choix manuel).
- Photos des députés : servies par l'Assemblée, avec repli sur les initiales.

Données : Assemblée nationale (data.assemblee-nationale.fr), ministère de l'Intérieur (data.gouv.fr), INSEE et La Poste (codes postaux, via `@etalab/decoupage-administratif`, Licence Ouverte). Outil de découverte, pas un sondage ni une consigne de vote.
