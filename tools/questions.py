"""Lit tools/questions_theme.txt : {numéro de scrutin: (thème, question, contexte, retournée)}.

retournée : le numéro est précédé d'un « - », « oui » veut dire voter CONTRE."""
import os
def lire():
    q={};th=None
    for l in open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'questions_theme.txt'),encoding='utf-8'):
        l=l.strip()
        if not l or l[0]=='#':continue
        if l[0]=='[':th=l[1:-1];continue
        n,a,c=l.split('|');r=n[0]=='-';n=int(n.lstrip('-'))
        assert n not in q,f'scrutin {n} en double'
        assert th in('soc','sec','eco','env','imm','ins') and a.endswith('?'),l
        q[n]=(th,a,c,r)
    return q
