"""Injecte data/dataset.json (const DATA=), les questions de
tools/questions_theme.txt (const QT=), data/communes.json (const CC=) et
data/postaux.json (const CP=) dans index.html. CC et CP restent tels quels si
leurs fichiers n'ont pas été reconstruits.

Usage : python3 tools/inject_data.py [dossier_data]
"""
import json,os,re,sys
from questions import lire
D=sys.argv[1] if len(sys.argv)>1 else 'data'
s=open('index.html',encoding='utf-8').read()
def put(s,name,js):
    pat=re.compile(r'const '+name+r'=.*?;\n',re.S)
    assert pat.search(s),name
    return pat.sub(lambda m:'const '+name+'='+js+';\n',s,count=1)
lis=lambda p:open(p,encoding='utf-8').read().strip()
s=put(s,'DATA',lis(f'{D}/dataset.json'))
s=put(s,'QT',json.dumps({n:dict(th=t,q=q,c=c,**({'r':1} if r else {})) for n,(t,q,c,r) in lire().items()},ensure_ascii=False,separators=(',',':')))
for name,f in (('CC',f'{D}/communes.json'),('CP',f'{D}/postaux.json')):
    if os.path.exists(f):s=put(s,name,lis(f))
    else:print(name,'inchangé :',f,'absent')
open('index.html','w',encoding='utf-8').write(s)
print('index.html mis à jour')
