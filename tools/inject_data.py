"""Injecte data/dataset.json (const DATA=), data/communes.json (const CC=) et
data/postaux.json (const CP=) dans index.html.

Usage : python3 tools/inject_data.py [dossier_data]
"""
import json,re,sys
D=sys.argv[1] if len(sys.argv)>1 else 'data'
s=open('index.html',encoding='utf-8').read()
def put(s,name,path):
    js=open(path,encoding='utf-8').read().strip()
    pat=re.compile(r'const '+name+r'=.*?;\n',re.S)
    assert pat.search(s),name
    return pat.sub(lambda m:'const '+name+'='+js+';\n',s,count=1)
s=put(s,'DATA',f'{D}/dataset.json')
s=put(s,'CC',f'{D}/communes.json')
s=put(s,'CP',f'{D}/postaux.json')
open('index.html','w',encoding='utf-8').write(s)
print('index.html mis à jour')
