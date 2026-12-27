import csv
import json
import requests
import time


#ucitavanje lokacija velike instance
lokacije = []

with open("podaci/lokacije_velika.csv", "r", encoding="utf-8-sig") as fajl:
    citac = csv.DictReader(fajl)

    for lokacija in citac:
        lokacija["ID"] = int(lokacija["ID"])
        lokacija["lat"] = float(lokacija["lat"])
        lokacija["lng"] = float(lokacija["lng"])

        lokacije.append(lokacija)


#broj lokacija
n = len(lokacije)


#inicijalizacija praznih matrica
matrica_udaljenosti = []
matrica_vremena = []

for i in range(n):
    matrica_udaljenosti.append([None] * n)
    matrica_vremena.append([None] * n)


#velicina jednog bloka
velicina_bloka = 50


print("Broj lokacija:", n)
print("Dimenzije matrica:", n, "x", n)

#provjera redoslijeda ID-jeva lokacija
for i in range(n):
    if(lokacije[i]["ID"] != i):
        raise ValueError("Neispravan redoslijed lokacija.")



#generisanje matrica u blokovima
for pocetak_i in range(0, n, velicina_bloka):
    for pocetak_j in range(0, n, velicina_bloka):

        kraj_i = min(pocetak_i + velicina_bloka, n)
        kraj_j = min(pocetak_j + velicina_bloka, n)

        #izdvajanje polaznih i odredisnih lokacija
        polazne = lokacije[pocetak_i:kraj_i]
        odredisne = lokacije[pocetak_j:kraj_j]

        koordinate = ""
        sources = ""
        destinations = ""

        #dodavanje koordinata polaznih lokacija
        for i in range(len(polazne)):
            koordinate += str(polazne[i]["lng"]) + "," + str(polazne[i]["lat"]) + ";"
            sources += str(i) + ";"

        #dodavanje koordinata odredisnih lokacija
        for j in range(len(odredisne)):
            koordinate += str(odredisne[j]["lng"]) + "," + str(odredisne[j]["lat"]) + ";"
            destinations += str(len(polazne) + j) + ";"

        #uklanjanje posljednjeg znaka ;
        koordinate = koordinate[:-1]
        sources = sources[:-1]
        destinations = destinations[:-1]

        #slanje zahtjeva OSRM serveru
        url = f"https://router.project-osrm.org/table/v1/driving/{koordinate}?sources={sources}&destinations={destinations}&annotations=distance,duration"

        response = requests.get(url, timeout=60)
        response.raise_for_status()

        podaci = response.json()

        if(podaci["code"] != "Ok"):
            raise RuntimeError("OSRM nije uspjesno izracunao blok matrice.")

        #izdvajanje dobijenih blokova
        blok_udaljenosti = podaci["distances"]
        blok_vremena = podaci["durations"]

        #upisivanje vrijednosti u glavne matrice
        for i in range(len(polazne)):
            for j in range(len(odredisne)):

                matrica_udaljenosti[pocetak_i + i][pocetak_j + j] = blok_udaljenosti[i][j]
                matrica_vremena[pocetak_i + i][pocetak_j + j] = blok_vremena[i][j]

        #pauza izmedju zahtjeva
        time.sleep(1.1)


#provjera dimenzija matrica
if(len(matrica_udaljenosti) != n or len(matrica_vremena) != n):
    raise ValueError("Neispravan broj redova matrica.")

for i in range(n):
    if(len(matrica_udaljenosti[i]) != n or len(matrica_vremena[i]) != n):
        raise ValueError("Neispravan broj kolona matrica.")


#provjera ispravnosti vrijednosti matrica
for i in range(n):
    for j in range(n):

        #provjera nedostajucih vrijednosti
        if(matrica_udaljenosti[i][j] is None or matrica_vremena[i][j] is None):
            raise ValueError(f"Ruta od {i} do {j} nije dostupna.")

        #provjera glavne dijagonale
        if(i == j):
            if(matrica_udaljenosti[i][j] != 0 or matrica_vremena[i][j] != 0):
                raise ValueError("Neispravna vrijednost na dijagonali.")

        #provjera vrijednosti izvan dijagonale
        else:
            if(matrica_udaljenosti[i][j] <= 0 or matrica_vremena[i][j] <= 0):
                raise ValueError(f"Neispravna vrijednost na poziciji [{i}][{j}].")

        #konverzija u kilometre i minute
        matrica_udaljenosti[i][j] /= 1000
        matrica_vremena[i][j] /= 60


print("Validacija matrica uspjesno zavrsena.")

#cuvanje matrice udaljenosti velike instance
with open("podaci/matrica_udaljenosti_velika.json", "w", encoding="utf-8") as fajl:
    json.dump(matrica_udaljenosti, fajl, indent=4)


#cuvanje matrice vremena velike instance
with open("podaci/matrica_vremena_velika.json", "w", encoding="utf-8") as fajl:
    json.dump(matrica_vremena, fajl, indent=4)


print("Matrice velike instance uspjesno sacuvane.")