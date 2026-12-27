"""Construit data/communes.json : commune -> circonscription(s), par département.

Usage : python3 tools/build_communes.py [dossier_data]   (nécessite openpyxl)
Source : table de correspondance du ministère de l'Intérieur (data.gouv.fr).
Le découpage des circonscriptions n'a pas changé depuis 2012 ; les communes
fusionnées depuis 2017 peuvent manquer (le site propose alors le choix manuel).
"""
import openpyxl,json,collections,sys
D=sys.argv[1] if len(sys.argv)>1 else 'data'
alias={'La Réunion':'Réunion','Polynésie française':'Polynésie Française','Wallis et Futuna':'Wallis-et-Futuna','Saint-Martin/Saint-Barthélemy':'Saint-Barthélemy et Saint-Martin'}
ws=openpyxl.load_workbook(f'{D}/geo/circos.xlsx',read_only=True).active
cm=collections.defaultdict(lambda:collections.defaultdict(set))
for r in ws.iter_rows(min_row=2,values_only=True):
    if r[0] is None:continue
    cm[alias.get(r[1],r[1])][str(r[3]).strip()].add(int(r[4]))
out={}
for dep,cs in cm.items():
    g=collections.defaultdict(list)
    for n,c in cs.items(): g[','.join(map(str,sorted(c)))].append(n)
    out[dep]={k:sorted(v) for k,v in g.items()}
json.dump(out,open(f'{D}/communes.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(out),'départements')
