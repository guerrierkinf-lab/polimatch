"""Construit data/dataset.json : votes de groupes et de députés pour les scrutins retenus.

Usage : python3 tools/build_dataset.py [dossier_data]   (défaut : data)
Prérequis : sh tools/download_data.sh
Pour changer les questions du quiz, modifier SEL (numéros de scrutins) puis
ajouter la fiche correspondante dans l'objet Q de index.html.
"""
import json,glob,collections,re,sys,os
DATA_DIR=sys.argv[1] if len(sys.argv)>1 else 'data'
SEL=[8280,1308,1624,1194,2653,2458,2957,2958,4758,6023,6736,7454,7987,7980,8279,8431,10102,1303,3054,2880,3260,8611,8610,9202,3182]
G={'PO845407':'EPR','PO845413':'LFI','PO845401':'RN','PO845485':'LIOT','PO845439':'ECOS','PO845419':'SOC','PO845470':'HOR','PO845454':'DEM','PO845425':'DR','PO872880':'UDR','PO847173':'UDR','PO840056':'NI','PO845514':'GDR'}
dep={};pres={}
for f in glob.glob(f'{DATA_DIR}/amo/json/acteur/*.json'):
    a=json.load(open(f))['acteur'];uid=a['uid']['#text']
    ms=a['mandats']['mandat']; ms=[ms] if isinstance(ms,dict) else ms
    grp=None;lieu=(None,None)
    for m in ms:
        if m.get('typeOrgane')=='GP' and not m.get('dateFin'):
            grp=G.get(m['organes']['organeRef'])
            if m['infosQualite']['codeQualite'] in('Président','Présidente'):
                pres[grp]=a['etatCivil']['ident']['prenom']+' '+a['etatCivil']['ident']['nom']
        if m.get('typeOrgane')=='ASSEMBLEE' and not m.get('dateFin'):
            l=((m.get('election') or {}).get('lieu') or {}); lieu=(l.get('departement'),l.get('numCirco'))
    dep[uid]=[uid[2:],a['etatCivil']['ident']['prenom']+' '+a['etatCivil']['ident']['nom'],grp,lieu[0] or '',lieu[1] or '']
votes=collections.defaultdict(dict);V=[]
for n in SEL:
    d=json.load(open(f'{DATA_DIR}/scr/json/VTANR5L17V{n}.json'))['scrutin']; dec=d['syntheseVote']['decompte']; grp={}
    for g in d['ventilationVotes']['organe']['groupes']['groupe']:
        k=G.get(g['organeRef']); dc=g['vote']['decompteVoix']
        if k:
            t=[int(dc['pour']),int(dc['contre']),int(dc['abstentions'])]
            grp[k]=[a+b for a,b in zip(grp.get(k,[0,0,0]),t)]
        dn=g['vote']['decompteNominatif']
        for key,val in (('pours','+'),('contres','-'),('abstentions','0')):
            x=dn.get(key)
            if not x:continue
            v=x['votant']; v=[v] if isinstance(v,dict) else v
            for e in v: votes[e['acteurRef']][n]=val
    assert sum(v[0] for v in grp.values())==int(dec['pour']) and sum(v[1] for v in grp.values())==int(dec['contre']),n
    V.append(dict(n=n,d=d['dateScrutin'],t=d['titre'],s=d['sort']['code'],p=int(dec['pour']),c=int(dec['contre']),a=int(dec['abstentions']),g=grp))
D=[r+[''.join(votes.get('PA'+r[0],{}).get(n,'.') for n in SEL)] for r in dep.values()]
D.sort(key=lambda r:(r[1].split()[-1],r[1]))
json.dump(dict(V=V,D=D,P=pres,N=dict(collections.Counter(r[2] for r in D))),open(f'{DATA_DIR}/dataset.json','w'),ensure_ascii=False,separators=(',',':'))
print(len(V),len(D),pres)
