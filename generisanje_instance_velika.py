import csv
import json
import random
import math
from model import dopustiva_ruta, dopustivo_rjesenje, ukupni_trosak


random.seed(42)


#ucitavanje lokacija velike instance
lokacije = []
with open("podaci/lokacije_velika.csv", "r", encoding="utf-8-sig") as fajl:
    citanje = csv.DictReader(fajl)

    for lokacija in citanje:
        lokacija["ID"] = int(lokacija["ID"])
        lokacija["lat"] = float(lokacija["lat"])
        lokacija["lng"] = float(lokacija["lng"])

        lokacije.append(lokacija)


#radno vrijeme distributivnog centra
dc_otvaranje = 300
dc_zatvaranje = 1260


#generisanje podataka o marketima
marketi = []
for lokacija in lokacije:
    #preskacemo distributivni centar
    if(lokacija["ID"] == 0):
        continue

    #nasumican odabir kategorije marketa
    kategorija = random.randint(1, 100)

    #manji marketi - 20%
    if(kategorija <= 20):
        kolicina = random.randint(2, 9) * 100
        dozvoljena_vozila = [1]

    #srednji marketi - 35%
    elif(kategorija <= 55):
        kolicina = random.randint(5, 30) * 100
        dozvoljena_vozila = [1, 2]

    #veci marketi - 45%
    else:
        kolicina = random.randint(10, 60) * 100
        dozvoljena_vozila = [1, 2, 3]


    #racunanje vremena istovara
    istovar = 10 + kolicina // 100

    novi_market = {
        "id": lokacija["ID"],
        "kolicina": kolicina,
        "prozor_od": dc_otvaranje,
        "prozor_do": dc_zatvaranje,
        "istovar": istovar,
        "dozvoljena_vozila": dozvoljena_vozila
    }

    marketi.append(novi_market)

#provjera
print("Broj generisanih marketa:", len(marketi))

#definisanje tipova vozila
flota = [
    {
        "tip": 1,
        "naziv": "Kombi",
        "kapacitet": 1000,
        "fiksni_trosak": 60,
        "trosak_po_km": 0.55,
        "broj": 0
    },
    {
        "tip": 2,
        "naziv": "Manji kamion",
        "kapacitet": 3500,
        "fiksni_trosak": 100,
        "trosak_po_km": 0.90,
        "broj": 0
    },
    {
        "tip": 3,
        "naziv": "Veliki kamion",
        "kapacitet": 10000,
        "fiksni_trosak": 160,
        "trosak_po_km": 1.40,
        "broj": 0
    }
]

#ucitavanje matrice udaljenosti
with open("podaci/matrica_udaljenosti_velika.json", "r", encoding="utf-8") as fajl:
    matrica_udaljenosti = json.load(fajl)


#ucitavanje matrice vremena
with open("podaci/matrica_vremena_velika.json", "r", encoding="utf-8") as fajl:
    matrica_vremena = json.load(fajl)


#POCETNO RJESENJE!!
pocetno_rjesenje = []
neposjeceni = marketi.copy() #lista marketa koje jos nismo rasporedili ni u jednu rutu
broj_koristenih = {1: 0, 2: 0, 3: 0}
oznake = {1: "K", 2: "M", 3: "V"}







while(len(neposjeceni) > 0):
    #biramo prvo market sa najmanje dozvoljenih tipova vozila
    prvi_market = neposjeceni[0]
    for market in neposjeceni:
        if(len(market["dozvoljena_vozila"]) < len(prvi_market["dozvoljena_vozila"])):
            prvi_market = market


    #biramo najvece dozvoljeno vozilo
    odabrano_vozilo = None

    for vozilo in flota:
        if(vozilo["tip"] in prvi_market["dozvoljena_vozila"] and vozilo["kapacitet"] >= prvi_market["kolicina"]):
            if(odabrano_vozilo is None or vozilo["kapacitet"] > odabrano_vozilo["kapacitet"]):
                odabrano_vozilo = vozilo

    if(odabrano_vozilo is None):
        raise ValueError("Ne postoji odgovarajuce vozilo za market.")


    #kreiranje novog vozila i njegove rute
    tip = odabrano_vozilo["tip"]
    broj_koristenih[tip] += 1
 
    novo_vozilo = {
        "id": oznake[tip] + str(broj_koristenih[tip]),
        "tip": tip,
        "polazak": dc_otvaranje,
        "ruta": [0, prvi_market["id"], 0]
    }


    #provjera dopustivosti pocetne rute
    if not dopustiva_ruta(novo_vozilo, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje):
        raise ValueError(f"Nije moguce posjetiti market {prvi_market['id']}.")


    #uklanjanje marketa iz liste neposjecenih
    neposjeceni.remove(prvi_market)


    #pokusavamo dodati jos marketa u istu rutu
    while(len(neposjeceni) > 0):

        najbolji_market = None
        najmanja_udaljenost = float("inf")
        trenutna_lokacija = novo_vozilo["ruta"][-2] #posljednji market u trenutnoj ruti

        for market in neposjeceni:
            #kreiranje probnog vozila sa prosirenom rutom
            probno_vozilo = novo_vozilo.copy()
            probno_vozilo["ruta"] = novo_vozilo["ruta"][:-1] + [market["id"], 0]

            #provjera dopustivosti prosirene rute
            if(dopustiva_ruta(probno_vozilo, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje)):
                udaljenost = matrica_udaljenosti[trenutna_lokacija][market["id"]] #ako je ova probna ruta dopustiva, treba nam udaljenost od posljednjeg marketa u postojecoj ruti do ovog trenutnog marketa

                #najblizi dopustivi market
                if(udaljenost < najmanja_udaljenost):
                    najmanja_udaljenost = udaljenost
                    najbolji_market = market


        #ako ne mozemo vise dodati nijedan market, zavrsavamo rutu
        if(najbolji_market is None):
            break

        #dodavanje najboljeg marketa prije povratka u DC
        novo_vozilo["ruta"].insert(len(novo_vozilo["ruta"]) - 1, najbolji_market["id"])
        neposjeceni.remove(najbolji_market)

    #dodavanje zavrsene rute u pocetno rjesenje
    pocetno_rjesenje.append(novo_vozilo)




print("\nPOCETNO RJESENJE:")

for vozilo in pocetno_rjesenje:
    print(vozilo)

print("Ukupan broj koristenih vozila:", len(pocetno_rjesenje))
print("Broj koristenih vozila po tipovima:", broj_koristenih)





#dodajemo jos 2 vozila svakog tipa jwe firma ima 89 vozila
for vozilo in flota:
    vozilo["broj"] = broj_koristenih[vozilo["tip"]] + 2


#generisanje vremenskih prozora na osnovu pocetnih ruta
for vozilo in pocetno_rjesenje:
    ruta = vozilo["ruta"]
    trenutno_vrijeme = vozilo["polazak"] #to je 300 = 5am

    for i in range(1, len(ruta) - 1):
        #preskacemo prvi i posljednji el - dc
        prethodna_lokacija = ruta[i-1]
        trenutna_lokacija = ruta[i]

        #racunamo vrijeme dolaska
        trenutno_vrijeme += matrica_vremena[prethodna_lokacija][trenutna_lokacija]

        #trazimo odgovarajuci markett
        for market in marketi:
            if(market["id"] == trenutna_lokacija):
                #generisanje vremenskog prozora
                market["prozor_od"] = max(dc_otvaranje, int(trenutno_vrijeme) - random.randint(30, 90))
                market["prozor_do"] = min(dc_zatvaranje, math.ceil(trenutno_vrijeme) + random.randint(60, 180))
                #dodajemo vrijeme istovara
                trenutno_vrijeme += market["istovar"]
                break






#provjera dopustivosti pocetnog rjesenja
if not dopustivo_rjesenje(pocetno_rjesenje, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje):
    raise ValueError("Pocetno rjesenje velike instance nije dopustivo.")

print("Pocetno rjesenje velike instance je dopustivo.")

pocetni_trosak = ukupni_trosak(pocetno_rjesenje, flota, matrica_udaljenosti)

print("Pocetni trosak velike instance:", round(pocetni_trosak, 2), "KM")





#cuvanje podataka o marketima
with open("podaci/marketi_velika.json", "w", encoding="utf-8") as fajl:
    json.dump(marketi, fajl, indent=4)
#cuvanje podataka o floti
with open("podaci/flota_velika.json", "w", encoding="utf-8") as fajl:
    json.dump(flota, fajl, indent=4)
#cuvanje pocetnog rjesenja
with open("podaci/pocetno_rjesenje_velika.json", "w", encoding="utf-8") as fajl:
    json.dump(pocetno_rjesenje, fajl, indent=4)

print("Podaci velike instance uspjesno sacuvani.")