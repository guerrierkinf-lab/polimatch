#!/bin/sh
# Télécharge les données ouvertes nécessaires dans ./data (non versionné).
# Sources : data.assemblee-nationale.fr (17e législature) data.gouv.fr et @etalab/decoupage-administratif (npm).
set -e
mkdir -p data/scr data/amo data/geo
cd data
curl -fL -o scrutins.zip "https://data.assemblee-nationale.fr/static/openData/repository/17/loi/scrutins/Scrutins.json.zip"
unzip -q -o scrutins.zip -d scr
curl -fL -o amo.zip "https://data.assemblee-nationale.fr/static/openData/repository/17/amo/deputes_actifs_mandats_actifs_organes/AMO10_deputes_actifs_mandats_actifs_organes.json.zip"
unzip -q -o amo.zip -d amo
# environ 400 Mo, lu sans décompresser par tools/amendements.py
curl -fL -o am.zip "https://data.assemblee-nationale.fr/static/openData/repository/17/loi/amendements_div_legis/Amendements.json.zip"
curl -fL -o geo/circos.xlsx "https://static.data.gouv.fr/resources/circonscriptions-legislatives-table-de-correspondance-des-communes-et-des-cantons-pour-les-elections-legislatives-de-2012-et-sa-mise-a-jour-pour-les-elections-legislatives-2017/20170411-141128/Table_de_correspondance_circo_legislatives2017-1.xlsx"
# INSEE (communes) et La Poste (codes postaux), repris par Etalab ; anciens millésimes pour suivre les fusions
for v in 6.1.0 1.1.1 0.7.0 0.3.0; do
  mkdir -p cog/$v
  curl -fL "https://registry.npmjs.org/@etalab/decoupage-administratif/-/decoupage-administratif-$v.tgz" | tar xz -C cog/$v
done
echo "OK : données dans ./data"
