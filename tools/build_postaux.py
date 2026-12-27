"""Complète data/communes.json et construit data/postaux.json (codes postaux).

Usage : python3 tools/build_postaux.py [dossier_data]
Prérequis : sh tools/download_data.sh puis python3 tools/build_communes.py
Source : paquet officiel @etalab/decoupage-administratif (Licence Ouverte), qui
reprend le Code officiel géographique de l'INSEE et les codes postaux de La Poste.
Plusieurs millésimes servent à suivre les communes fusionnées ou renommées depuis 2017.

- « Teil (Le) » devient « Le Teil ».
- Une commune nouvelle ou renommée est ajoutée avec les circonscriptions de toutes
  ses anciennes communes. En cas de doute, rien n'est ajouté.
- postaux.json suit l'ordre exact de communes.json : une entrée par commune, séparées
  par des virgules ; « / » sépare plusieurs codes ; « 400 » = préfixe du département + 400 ;
  entrée vide = code inconnu.
"""
import json,re,sys,collections,unicodedata
D=sys.argv[1] if len(sys.argv)>1 else 'data'
VERS=['6.1.0','1.1.1','0.7.0','0.3.0']   # du plus récent au plus ancien
ALIAS={'La Réunion':'Réunion','Polynésie française':'Polynésie Française','Wallis et Futuna':'Wallis-et-Futuna','Saint-Martin':'Saint-Barthélemy et Saint-Martin','Saint-Barthélemy':'Saint-Barthélemy et Saint-Martin'}
# Noms de la table du ministère écrits autrement que dans le Code officiel géographique
# (code INSEE=nom), vérifiés un par un.
AUTRES=[x.split('=') for x in (
  '98802=Boulouparis|98817=Mont-Dore|98809=Ile des Pins|98737=Puka Puka|98715=Faa a|02333=Fresnes|02224=Courcelles-sur-Vesles|02240=Croix-Fonsommes|'
  '02319=Fonsommes|05039=Chauffayer|05139=Le Dévoluy|06128=Saint-Paul|07103=Intres|07165=Les Nonières|07233=Saint-Etienne-de-Serres|08165=Faux|'
  '08386=Saint-Loup-Champagne|10263=Neuville-sur-Vannes|12133=Luc|14355=Pont-sur-Seulles|16339=Auge St Medard|'
  '16053=Bors(Canton de Baignes-Sainte-Radegonde)|16052=Bors(Canton de Montmoreau-Saint-Cybard)|17388=Saint-Quantin-de-Rançannes|17377=Saint-Ouen|'
  '19090=Gumont|19013=Aubazine|19171=Reygades|19177=Rosiers-de-Juilac|2A215=Pianotolli-Caldarello|22183=Les Moulins|23129=La Mazière-aux-Bonshommes|'
  '23216=Saint-Martin-le-Château|24429=Saint-Jory-Lasbloux|24177=Faux|25368=Marchaux|25558=Tarcenay|26030=La Bâtie-des-Fonts|26291=Saint-Andéol en Quint|'
  '29182=Plouégat-Guerrand|30339=Valleraugue|30249=Saint-Dionizy|31471=Saint-Béat|31479=Saint-Ferréol|31492=Saint-Julien|32041=Bellegarde-Adoulins|'
  "32126=Estampes-Castelfranc|32327=Pouyloubrin|32387=Saint-Loube-Amades|32264=Monclar-d'Armagnac|37254=Tauxigny|38216=Malleval|38005=Allemont|"
  '38280=Notre-Dame-de-Vaux|38444=Saint-Pierre-de-Méarotz|38348=Ruy|39196=Deux Fays (les)|39575=Villey (le)|39583=Vosbles|39376=Le Moutoux|'
  '39461=Rix-Trebief|40145=Larrivière|40197=Morcenx|40210=Onesse-et-Laharie|41096=Le Gault-Perche|41193=Romilly du Perche|41110=Langon|'
  '41222=Saint-Loup sur Cher|44003=Ancenis|45145=Ferrières|45124=Desmont|48061=Florac 3 Rivières|49323=Verrière-en-Anjou|50597=Tirepied|52376=Pancey|'
  '53232=Saint-Léger-en-charnie|53161=Montsûrs-Saint Céneré|54032=Autrey-sur-Madon|54084=Bonvillers (Mont)|55150=Demange-aux-Eaux|55296=Lisle-en-Rigault|'
  '55118=Cléry-Grand|55119=Cléry-Petit|55471=Saulmory-et-Villefranche|56236=Saint-Servant-sur-Oust|56173=Pluméliau|60099=Braisnes|60150=Chiry-Ourscamps|'
  '61007=Athis Val de Rouve|61050=Cours-Maugis-sur-Huisne|62671=Pronville|63103=Châtelguyon|63255=Nonette-Orsonette|63219=Mazayes|64479=Saint-Girons|'
  '65024=Argelès|67539=Wingersheim les 4 bans|68030=Bergholtz-zell|68178=Lautenbach-zell|68276=Rimbach-zell|69056=Chessy-les-Mines|'
  '69188=Saint-Clément-sous-Valsonne|69185=Saint-Christophe-la-Montagne|70491=Seveux|72121=Douillet-le-Joly|72219=Neuvy-en-Champagne|'
  '72256=Rouez-en-Champagne|72004=Amné-en-Champagne|72133=Fillé-sur-Sarthe|73229=Saint-Christophe-La-Grotte|73072=Champlaurent|'
  '73220=Saint-Alban-des-Hurtières|73237=Saint-Georges-des-Hurtières|74289=Vallières|74162=Marcellaz-en-Faucigny|74014=Arâches|76087=Berville|'
  '77109=Chenoise|79164=Maisonnais|79185=Mougon-Thorigné|79212=Plibou|79221=Prissé-la-Charrière|80791=Vers-sur-Selles|81094=Frayssines|81217=Puycelci|'
  '83114=Saint-Martin|83094=Plan-de-la-Tour|88413=Saint-Dié|88465=Capavenir|89159=Etaules|91525=Roinville-sous-Dourdan|91338=Limours en Hurepoix|'
  '94056=Périgny-sur-Yerres|95308=Hérouville'
).split('|')]
def norm(t):
    t=t.lower().replace('œ','oe').replace('æ','ae')
    t=''.join(c for c in unicodedata.normalize('NFD',t) if not unicodedata.combining(c))
    return re.sub('[^a-z0-9]+',' ',t).strip()
def article(n):
    m=re.fullmatch(r"(.+?) ?\((Le|La|Les|L')\)",n)
    return n if not m else m[2]+('' if m[2]=="L'" else ' ')+m[1]
load=lambda v,f:json.load(open(f'{D}/cog/{v}/package/data/{f}.json',encoding='utf-8'))
depn={d['code']:ALIAS.get(d['nom'],d['nom']) for d in load(VERS[0],'departements')}
cog={v:load(v,'communes') for v in VERS}
now={c['code']:c for c in cog[VERS[0]] if c['type']=='commune-actuelle'}
suite={}                             # ancien code -> code suivant
noms=collections.defaultdict(list)   # (département, nom) -> codes, du plus récent au plus ancien
for v in VERS:
    for c in cog[v]:
        if c['type']=='arrondissement-municipal':continue
        code=c['code'];cible=c.get('chefLieu') or c.get('nouveauCode') or c.get('pole')
        if cible and cible!=code:suite.setdefault(code,cible)
        for a in c.get('anciensCodes') or []:
            if a!=code:suite.setdefault(a,code)
        d=depn.get(c.get('departement'))
        if d and code not in noms[d,norm(c['nom'])]:noms[d,norm(c['nom'])].append(code)
def actuel(code):
    vus=set()
    while code not in now and code in suite and code not in vus:
        vus.add(code);code=suite[code]
    return code if code in now else None
autres={(depn[now[actuel(c)]['departement']],n):actuel(c) for c,n in AUTRES}
def trouve(dep,nom):
    if (dep,nom) in autres:return autres[dep,nom]
    for c in noms.get((dep,norm(nom)),[]):
        a=actuel(c)
        if a:return a
cc=json.load(open(f'{D}/communes.json',encoding='utf-8'))
# « Faux » (Ardennes, Dordogne) est lu comme la valeur « False » dans le fichier Excel
cc={d:{k:[article('Faux' if n=='False' else n) for n in l] for k,l in g.items()} for d,g in cc.items()}
circ=collections.defaultdict(set);connus=set();flou=set()
for d,g in cc.items():
    for k,l in g.items():
        for n in l:
            connus.add((d,norm(n)));a=trouve(d,n)
            if a:circ[a].update(map(int,k.split(',')))
            else:flou.add(d)   # département avec un nom non reconnu
# anciennes communes de chaque commune actuelle (noms de tous les millésimes)
parts=collections.defaultdict(set)
for v in VERS:
    for c in cog[v]:
        if c['type'] in('commune-deleguee','commune-associee','commune-absorbee','commune-actuelle'):
            a=actuel(c['code']);d=depn.get(c.get('departement'))
            if a and d and c['code']!=a:parts[a].add((d,norm(c['nom']),c['code']))
ajout=0;refus=[]
for code,c in now.items():
    d=depn.get(c.get('departement'))
    if d not in cc or (d,norm(c['nom'])) in connus:continue
    # toutes les anciennes communes doivent être dans la table (par nom ou autre nom du même code)
    par_code=collections.defaultdict(list)
    for dd,n,co in parts[code]:par_code[co].append((dd,n) in connus)
    # un nom absent n'était plus une commune en 2017, sauf si un nom du département reste non reconnu
    if not circ[code] or d in flou and not all(any(x) for x in par_code.values()):refus.append(c['nom']);continue
    cc[d].setdefault(','.join(map(str,sorted(circ[code]))),[]).append(c['nom']);ajout+=1
cc={d:{k:sorted(l) for k,l in g.items()} for d,g in cc.items()}
cp={};sans=[]
for d,g in cc.items():
    pre=next((c[:2] for c,n in depn.items() if n==d),'')
    pre={'2A':'20','2B':'20'}.get(pre,pre);cp[d]={'':pre}
    for k,l in g.items():
        out=[]
        for n in l:
            a=trouve(d,n);codes=sorted(now[a].get('codesPostaux') or []) if a else []
            if not codes:sans.append((d,n))
            out.append('/'.join(x[2:] if x[:2]==pre else x for x in codes))
        cp[d][k]=','.join(out)
for nom,x in(('communes',cc),('postaux',cp)):
    json.dump(x,open(f'{D}/{nom}.json','w',encoding='utf-8'),ensure_ascii=False,separators=(',',':'))
fr=[x for x in sans if x[0]!='Français établis hors de France']
print(ajout,'communes ajoutées ;',len(refus),'non ajoutées :',refus)
print(len(fr),'communes de France sans code postal :',fr)
