import glob
from pathlib import Path
from pprint import pprint
from bs4 import BeautifulSoup

import xmltodict
import csv
import re
import tqdm
import json

SUBDIR_SEANCES = "curated"
MOMENT_SEANCES = "2021-04-01"
LABEL_SEANCES = "Lutte contre le dérèglement climatique"
OUTPUT_PATH = "corpus_convention_climat.csv"

GROUPE = {
    "PA609520": "La République en Marche",
    "PA721764": "La République en Marche",
    "PA720242": "La République en Marche",
    "PA759830": "La République en Marche",
    "PA722236": "La République en Marche",
    "PA729332": "La République en Marche"
}

docs = [Path(p).read_text() for p in glob.glob(f"./docs/{SUBDIR_SEANCES}/*.xml")]
docs = [BeautifulSoup(p, "xml") for p in docs]


def get_paroles(docs):
    for doc in tqdm.tqdm(docs, total=len(docs)):
        id_syceron = None
        for sommaire in doc.select("compteRendu metadonnees sommaire sommaire1"):
            titreStruct = sommaire.select_one("titreStruct")
            intitule = titreStruct.select_one("intitule").text
            syceron = titreStruct["id_syceron"]

            if intitule == LABEL_SEANCES:
                id_syceron = syceron

        if not id_syceron: continue

        related = False
        for point in doc.select("contenu point"):
            niv = int(point["nivpoint"])

            if niv == 1:
                if point["id_syceron"] == id_syceron:
                    related = True
                else:
                    related = False

            if not related:
                continue

            for paragraphe in point.select("paragraphe"):

                if paragraphe.get("roledebat"):
                    continue

                nom = paragraphe.select_one("orateurs orateur nom")
                if nom and "président" in nom.text:
                    continue


                acteur = paragraphe.get("id_acteur")
                if not acteur: continue

                texte = paragraphe.select_one("texte").text

                yield {
                    "acteur": acteur,
                    "nom": nom.text if nom else None,
                    "parole": texte.replace('\n', ' ')
                }


ID = re.compile(r'\/([A-Za-z0-9]+?)\.json')
def prepare_acteur_organe(moment):
    docs_organe = glob.glob("./docs/organe/*.json")
    docs_acteur = glob.glob("./docs/acteur/*.json")

    organes = {}
    for p in docs_organe:
        id = ID.search(p).group(1)
        data = json.loads(Path(p).read_text())
        organes[id] = data["organe"]["libelle"]

    acteurs = {}
    for p in docs_acteur:
        id = ID.search(p).group(1)
        #print(id)
        data = json.loads(Path(p).read_text())
        mandats = data["acteur"]["mandats"]["mandat"]

        groupes = []
        mandats = mandats if type(mandats) == list else [mandats]
        for m in mandats:
            try:
                if m["typeOrgane"] == "GP":
                    org = m["organes"]["organeRef"]

                    #legislature = int(m["legislature"])
                    debut = m["dateDebut"]
                    fin = m["dateFin"]

                    if debut <= moment <= fin:
                        groupes.append(org)

            except Exception as e:
                print(m)

        if len(groupes) > 1:
            print(groupes)
        if len(groupes) > 0:
            org = groupes[0]
            acteurs[id] = organes[org]
        else:
            org = None
            acteurs[id] = None

    return acteurs


groupes = prepare_acteur_organe(moment=MOMENT_SEANCES)
with open(OUTPUT_PATH, "w") as export:
    writer  = csv.DictWriter(export, fieldnames=["groupe", "acteur", "nom", "parole"])
    writer.writeheader()
    for dico in get_paroles(docs):
        # Groupe politique
        groupe = groupes.get(dico["acteur"])

        if not groupe:
            groupe = GROUPE.get(dico["acteur"])

        if not groupe:
            continue

        #if not groupe: continue
        dico.update({
            "groupe": groupe
        })

        writer.writerow(dico)


