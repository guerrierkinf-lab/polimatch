"""Contrôle que répondre toujours « oui » (ou toujours « non ») ne rapproche d'aucun groupe.

Lit index.html et affiche, par thème et pour le quiz classique de 25, la part des votes
où chaque groupe répond « oui » à la question posée. S'arrête en erreur hors de 40 à 60 %,
sauf pour un groupe à moins de 8 votes dans le thème : l'application ne le classe pas.

Usage : python3 tools/biais.py
"""
import json,re,sys
s=open('index.html',encoding='utf-8').read()
js=lambda n:json.loads(re.search(r'(?m)^const '+n+r'=(\{.*\});$',s)[1])
V=js('DATA')['V'];QT=js('QT')
Q={int(n):(q['th'],'r' in q) for n,q in QT.items()}
base=[(int(n),t,bool(r)) for n,t,r in re.findall(r"(?m)^ (\d+):\{th:'(\w+)',(r:1,)?q:",s)]
assert len(base)==25 and len(Q)+25==len(V)
Q.update({n:(t,r) for n,t,r in base})
G=['LFI','GDR','ECOS','SOC','LIOT','DEM','EPR','HOR','DR','UDR','RN']
def part(vs,g):
    o=n=0
    for v in vs:
        p,c,ab=v['g'].get(g,[0,0,0])
        if p+c<5 or p==c or ab>p+c:continue
        n+=1;o+=(p>c)!=Q[v['n']][1]
    return 100*o/n,n
ens={t:[v for v in V if Q[v['n']][0]==t] for t in ('eco','env','soc','sec','imm','ins')}
ens['classique']=[v for v in V if v['n'] in {b[0] for b in base}];ens['toutes']=V
print(f"{'% de oui':10}{'n':>4}{'inv.':>5}"+''.join(f'{g:>6}' for g in G));bad=[]
for nom,vs in ens.items():
    p=[part(vs,g) for g in G];bad+=[f'{nom} {g} {x:.0f} %' for g,(x,n) in zip(G,p) if n>=8 and not 40<=x<=60]   # moins de 8 votes : groupe jamais classé
    print(f"{nom:10}{len(vs):4}{sum(Q[v['n']][1] for v in vs):5}"+''.join(f'{x:6.0f}' for x,_ in p))
if bad:sys.exit('Déséquilibre : '+', '.join(bad))
