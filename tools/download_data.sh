#!/bin/sh
# Télécharge les données ouvertes nécessaires dans ./data (non versionné).
# Sources : data.assemblee-nationale.fr (17e législature) et data.gouv.fr.
set -e
mkdir -p data/scr data/amo data/geo
cd data
curl -fL -o scrutins.zip "https://data.assemblee-nationale.fr/static/openData/repository/17/loi/scrutins/Scrutins.json.zip"
unzip -q -o scrutins.zip -d scr
curl -fL -o amo.zip "https://data.assemblee-nationale.fr/static/openData/repository/17/amo/deputes_actifs_mandats_actifs_organes/AMO10_deputes_actifs_mandats_actifs_organes.json.zip"
unzip -q -o amo.zip -d amo
curl -fL -o geo/circos.xlsx "https://static.data.gouv.fr/resources/circonscriptions-legislatives-table-de-correspondance-des-communes-et-des-cantons-pour-les-elections-legislatives-de-2012-et-sa-mise-a-jour-pour-les-elections-legislatives-2017/20170411-141128/Table_de_correspondance_circo_legislatives2017-1.xlsx"
echo "OK : données dans ./data"
