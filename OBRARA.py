#obrada, ciscenje podataka, uklanjanje duplikata
#lokacije su sa zvanicne stranice Konzuma, ali preciznost svih koordinata nije potpuno potvrđena

import json
import csv


#ucitavanje originalnih podataka
with open("podaci/podaci_raw.json", "r", encoding="utf-8") as fajl:
    podaci = json.load(fajl)


#provjera prisutnosti koordinata
fali_koord_brojac = 0
obje_dobre_brojac = 0
filtrirani_podaci = []

for market in podaci:
    if(market["lat"] == 0 or market["lng"] == 0 or market["lat"] is None or market["lng"] is None):
        fali_koord_brojac += 1
    else:
        obje_dobre_brojac += 1
        filtrirani_podaci.append(market.copy())


#provjera pribliznih geografskih granica BiH
izvan_granica_brojac = 0

for market in filtrirani_podaci:
    if(market["lat"] < 42.5 or market["lat"] > 45.3 or market["lng"] < 15.7 or market["lng"] > 19.7):
        print(market["name"], market["city"], market["lat"], market["lng"])
        izvan_granica_brojac += 1


#provjera duplikata - poslovnice sa identicnim koordinatama
brojac_identicnih = 0

for i in range(len(filtrirani_podaci)):
    for j in range(i+1, len(filtrirani_podaci)):
        if(filtrirani_podaci[i]["lat"] == filtrirani_podaci[j]["lat"] and filtrirani_podaci[i]["lng"] == filtrirani_podaci[j]["lng"]):
            brojac_identicnih += 1

            print(filtrirani_podaci[i]["name"], filtrirani_podaci[i]["address"], filtrirani_podaci[i]["city"])
            print(filtrirani_podaci[j]["name"], filtrirani_podaci[j]["address"], filtrirani_podaci[j]["city"])
            print("\n\n")


#uklanjanje prethodno identifikovanih problematicnih zapisa
za_uklanjanje = [
    "0202", "0055", "0251", "0209", "0098", "0295",
    "0071", "0018", "0041", "0006", "Testna"
]

ocisceni_podaci = []

for market in filtrirani_podaci:
    if(market["name"] not in za_uklanjanje):
        #koristi se copy da dobijemo nezavisnu kopiju
        ocisceni_podaci.append(market.copy())


#ponovna provjera jedinstvenosti koordinata i sifri nakon ciscenja
identicne_koordinate = 0
identicne_sifre = 0

for i in range(len(ocisceni_podaci)):
    for j in range(i+1, len(ocisceni_podaci)):

        if(ocisceni_podaci[i]["lat"] == ocisceni_podaci[j]["lat"] and ocisceni_podaci[i]["lng"] == ocisceni_podaci[j]["lng"]):
            identicne_koordinate += 1

        if(ocisceni_podaci[i]["name"] == ocisceni_podaci[j]["name"]):
            identicne_sifre += 1


#ispis rezultata obrade podataka
print("\nREZULTATI OBRADE PODATAKA")
print("\n\n")
print("Ukupan broj originalnih zapisa:", len(podaci))
print("Nedostaju koordinate:", fali_koord_brojac)
print("Prisutne obje koordinate:", obje_dobre_brojac)
print("Broj lokacija izvan geografskog raspona:", izvan_granica_brojac)
print("Broj parova sa identicnim koordinatama:", brojac_identicnih)
print("Broj uklonjenih problematicnih zapisa:", len(filtrirani_podaci) - len(ocisceni_podaci))
print("Broj ociscenih lokacija:", len(ocisceni_podaci))
print("Identicne koordinate nakon ciscenja:", identicne_koordinate)
print("Identicne sifre nakon ciscenja:", identicne_sifre)


#provjera ispravnosti ociscenih podataka
if(izvan_granica_brojac > 0):
    raise ValueError("Postoje lokacije izvan predvidjenog geografskog raspona.")

if(identicne_koordinate > 0):
    raise ValueError("Postoje duplikati koordinata nakon ciscenja.")

if(identicne_sifre > 0):
    raise ValueError("Postoje duplikati sifri nakon ciscenja.")

if(len(ocisceni_podaci) < 100):
    raise ValueError("Velika instanca mora imati najmanje 100 marketa.")


#distributivni centar
distributivni_centar = {
    "ime": "Distributivni centar",
    "adresa": "KAMENOLOM BR. 10",
    "grad": "SARAJEVO",
    "lat": 43.83500800576693,
    "lng": 18.265940237321935
}


#izdvajanje samo onih atributa koji su nam potrebni
konacni_podaci = []

for market in ocisceni_podaci:
    novi_market = {
        "sifra": market["name"],
        "adresa": market["address"],
        "grad": market["city"],
        "radno_vrijeme": market["hours"],
        "lat": market["lat"],
        "lng": market["lng"]
    }

    konacni_podaci.append(novi_market)


#zapisivanje ociscenih podataka
with open("podaci/podaci_ocisceni.json", "w", encoding="utf-8") as fajl:
    json.dump(konacni_podaci, fajl, ensure_ascii=False, indent=4)


#zapisivanje distributivnog centra
with open("podaci/distributivni_centar.json", "w", encoding="utf-8") as fajl:
    json.dump(distributivni_centar, fajl, ensure_ascii=False, indent=4)


#cuvanje lokacija velike instance u csv fajlu
with open("podaci/lokacije_velika.csv", "w", encoding="utf-8-sig", newline="") as fajl:
    pisanje = csv.writer(fajl)

    #zaglavlje CSV fajla
    pisanje.writerow(["ID", "GRAD", "ADRESA", "lat", "lng"])

    #dodavanje distributivnog centra
    pisanje.writerow([
        0,
        distributivni_centar["grad"],
        distributivni_centar["adresa"],
        distributivni_centar["lat"],
        distributivni_centar["lng"]
    ])

    #dodavanje marketa
    for i in range(len(konacni_podaci)):
        market = konacni_podaci[i]

        pisanje.writerow([
            i+1,
            market["grad"],
            market["adresa"],
            market["lat"],
            market["lng"]
        ])


print("\nObrada podataka uspjesno zavrsena.")
print("Broj marketa velike instance:", len(konacni_podaci))
print("Ukupan broj lokacija:", len(konacni_podaci) + 1)