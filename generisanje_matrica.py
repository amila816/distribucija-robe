#generisanje matrica udaljenosti i vremena
#mala instanca, 25 marketa i 1 distributivni centar

import csv
import requests
import json

lokacije = []

with open("podaci/lokacije.csv", "r", encoding="utf-8-sig") as fajl:
    citac = csv.DictReader(fajl)

    for lokacija in citac:
        if lokacija["lat"] and lokacija["lng"]:
            lokacija["ID"] = int(lokacija["ID"])
            lokacija["lat"] = float(lokacija["lat"])
            lokacija["lng"] = float(lokacija["lng"])

            lokacije.append(lokacija)

#dodali naknadno btw
# Provjera odgovaraju li ID-jevi indeksima matrica
for i in range(len(lokacije)):
    if lokacije[i]["ID"] != i:
        raise ValueError("Redoslijed ID-jeva lokacija nije ispravan.")


#pravimo string svih koordinata za OSRM
koordinate = ""
for market in lokacije:
    koordinate += str(market["lng"]) + "," + str(market["lat"]) + ";"
koordinate = koordinate[:-1]

#sad saljemo zahtjev OSRM serveru
url = f"https://router.project-osrm.org/table/v1/driving/{koordinate}?annotations=distance,duration"

response = requests.get(url, timeout=60)
response.raise_for_status()
podaci = response.json()

#provjera uspjesnosti OSRM izracunavanja
if podaci["code"] != "Ok":
    raise RuntimeError("OSRM nije uspješno izračunao matrice.")


#izdvajanje matrica
matrica_udaljenosti = podaci["distances"]
matrica_vremena = podaci["durations"]



#provjera ispravnosti matrica
n = len(lokacije)

if (len(matrica_udaljenosti) != n or len(matrica_vremena) != n):
    raise ValueError("neispravan broj redova matrica.")

for i in range(n):
    if (len(matrica_udaljenosti[i]) != n or len(matrica_vremena[i]) != n):
        raise ValueError("Neispravan broj kolona matrica.")


for i in range(n):
    for j in range(n):

        # Provjera nedostajucih vrijednosti
        if (matrica_vremena[i][j] is None or matrica_udaljenosti[i][j] is None):
            raise ValueError(f"Ruta od {i} do {j} nije dostupna.")

        # Provjera vrijednosti na glavnoj dijagonali
        if i == j:
            if (matrica_vremena[i][j] != 0 or matrica_udaljenosti[i][j] != 0):
                raise ValueError("Neispravna vrijednost na dijagonali.")

        # Provjera vrijednosti izvan glavne dijagonale
        else:
            if (matrica_vremena[i][j] <= 0 or matrica_udaljenosti[i][j] <= 0):
                raise ValueError(f"Neispravna vrijednost na poziciji [{i}][{j}].")

        # Konverzija u kilometre i minute
        matrica_udaljenosti[i][j] /= 1000
        matrica_vremena[i][j] /= 60



# CUVANJE MATRICA

with open("podaci/matrica_udaljenosti_mala.json", "w", encoding="utf-8") as fajl:
    json.dump(matrica_udaljenosti, fajl, indent=4)

with open("podaci/matrica_vremena_mala.json", "w", encoding="utf-8") as fajl:
    json.dump(matrica_vremena, fajl, indent=4)
