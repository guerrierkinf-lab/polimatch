"""Retrouve le texte officiel des amendements votés et l'écrit dans tools/amendements.json.

Usage : python3 tools/amendements.py [dossier_data]   (défaut : data)
Prérequis : sh tools/download_data.sh (scrutins et amendements)

Un scrutin ne cite que le numéro et l'auteur de l'amendement ; or un même numéro
sert à plusieurs textes. L'appariement exige donc le même numéro, la même date,
le même résultat et le même auteur, et un seul amendement possible. Sinon le
script s'arrête : ne pas publier une question dont le vote n'est pas certain.
"""
import collections,html,json,re,sys,unicodedata,zipfile
from datetime import date,timedelta
from questions import lire
D=sys.argv[1] if len(sys.argv)>1 else 'data'
norm=lambda s:''.join(c for c in unicodedata.normalize('NFD',html.unescape(s or '').lower()) if c.isalnum())
propre=lambda s:re.sub(r'\s+',' ',html.unescape(re.sub(r'<[^>]+>',' ',s or ''))).strip()
TIT=re.compile(r"(?:l['’]amendement|le sous-amendement)[^n]*?(?:de suppression |de rétablissement )?n° ?(\d+) (?:\(.*?\) )?(?:rect[^ ]* )?d[eu]s? ?(.*?)(?: et (?:l|d)es? .*?| et .*?identi.*?)? (?:à|après|avant|au|aux) ")
cherche={}
for n in lire():
    r=json.load(open(f'{D}/scr/json/VTANR5L17V{n}.json'))['scrutin'];t=r['titre'].replace('\xa0',' ')
    if t.startswith(("l'ensemble","la proposition de résolution")):continue
    m=TIT.match(t);assert m,(n,t)
    d=date.fromisoformat(r['dateScrutin'])
    cherche[n]=dict(num=m[1],who=norm(re.sub(r'^(M\.|Mme|MM\.|Mmes) ?','',m[2]).split(',')[0])[:12],res=r['sort']['code'][:5].lower(),j={d.isoformat(),(d+timedelta(1)).isoformat()})
par=collections.defaultdict(list)
for n,c in cherche.items():
    for j in c['j']:par[(c['num'],j)].append(n)
jours={j.encode() for c in cherche.values() for j in c['j']};PAT=re.compile(b'"dateSort": ?"('+b'|'.join(sorted(jours))+b')')
trouve=collections.defaultdict(list)
z=zipfile.ZipFile(f'{D}/am.zip')
for f in z.namelist():
    if not f.endswith('.json'):continue
    b=z.read(f)
    if not PAT.search(b):continue
    a=json.loads(b)['amendement'];cv=a['cycleDeVie']
    if a['identification'].get('prefixeOrganeExamen')!='AN':continue   # séance publique, pas une commission
    num=(re.search(r'\d+',a['identification'].get('numeroLong') or '') or [''])[0]
    for n in par.get((num,cv['dateSort'][:10]),[]):
        c=cherche[n];s=cv.get('sort')
        if not isinstance(s,str) or not s.lower().startswith(c['res']):continue
        si=a['signataires'];aut=si['auteur'];gouv='gouv' in str(aut.get('typeAuteur','')).lower()
        if not (gouv and 'gouv' in c['who'] or c['who'] in norm(si.get('libelle'))):continue
        txt=propre(((a.get('corps') or {}).get('contenuAuteur') or {}).get('dispositif'))
        g=aut.get('groupePolitiqueRef')
        trouve[n].append(dict(uid=a['uid'],num=num,g='GOUV' if gouv else g if isinstance(g,str) else None,o=txt))
mauvais=[n for n in cherche if len(trouve[n])!=1]
assert not mauvais,('appariement incertain',[(n,len(trouve[n])) for n in mauvais])
json.dump({n:trouve[n][0] for n in sorted(cherche)},open('tools/amendements.json','w'),ensure_ascii=False,indent=0)
print(len(cherche),'amendements appariés')
