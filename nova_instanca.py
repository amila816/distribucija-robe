import requests
import random
import math
import copy
from model import dopustivo_rjesenje
from benchmark_instance import generisi_pocetno_rjesenje


#generisanje matrica udaljenosti i vremena nove instance
def generisi_matrice(lokacije):

    n = len(lokacije)

    if(n < 2):
        raise ValueError("Potrebno je odabrati DC i najmanje jedan market.")

    koordinate = ""

    for lokacija in lokacije:
        koordinate += str(lokacija["lng"]) + "," + str(lokacija["lat"]) + ";"

    koordinate = koordinate[:-1]

    #slanje zahtjeva OSRM serveru
    url = f"https://router.project-osrm.org/table/v1/driving/{koordinate}?annotations=distance,duration"

    response = requests.get(url, timeout=60)
    response.raise_for_status()

    podaci = response.json()

    if(podaci["code"] != "Ok"):
        raise ValueError("OSRM nije uspjesno izracunao matrice.")

    matrica_udaljenosti = podaci["distances"]
    matrica_vremena = podaci["durations"]

    #provjera dimenzija matrica
    if(len(matrica_udaljenosti) != n or len(matrica_vremena) != n):
        raise ValueError("Neispravan broj redova matrica.")

    for i in range(n):

        if(len(matrica_udaljenosti[i]) != n or len(matrica_vremena[i]) != n):
            raise ValueError("Neispravan broj kolona matrica.")

        for j in range(n):

            if(matrica_udaljenosti[i][j] is None or matrica_vremena[i][j] is None):
                raise ValueError(f"Ruta od {i} do {j} nije dostupna.")

            if(i == j):
                if(matrica_udaljenosti[i][j] != 0 or matrica_vremena[i][j] != 0):
                    raise ValueError("Neispravna vrijednost na dijagonali.")

            else:
                if(matrica_udaljenosti[i][j] <= 0 or matrica_vremena[i][j] <= 0):
                    raise ValueError(f"Neispravna udaljenost ili vrijeme izmedju lokacija {i} i {j}.")

            #konverzija u kilometre i minute
            matrica_udaljenosti[i][j] /= 1000
            matrica_vremena[i][j] /= 60

    return matrica_udaljenosti, matrica_vremena


#generisanje kompletne nove instance
def generisi_novu_instancu(lokacije, seed=42):

    lokacije = copy.deepcopy(lokacije)

    generator = random.Random(seed)

    #generisanje matrica
    matrica_udaljenosti, matrica_vremena = generisi_matrice(lokacije)

    #radno vrijeme DC-a
    dc_otvaranje = 300
    dc_zatvaranje = 1260

    marketi = []

    #generisanje podataka o marketima
    for lokacija in lokacije[1:]:

        kategorija = generator.randint(1, 100)

        #manji marketi
        if(kategorija <= 20):
            kolicina = generator.randint(2, 9) * 100
            dozvoljena_vozila = [1]

        #srednji marketi
        elif(kategorija <= 55):
            kolicina = generator.randint(5, 30) * 100
            dozvoljena_vozila = [1, 2]

        #veci marketi
        else:
            kolicina = generator.randint(10, 60) * 100
            dozvoljena_vozila = [1, 2, 3]

        istovar = 10 + kolicina // 100

        market = {
            "id": lokacija["ID"],
            "kolicina": kolicina,
            "prozor_od": dc_otvaranje,
            "prozor_do": dc_zatvaranje,
            "istovar": istovar,
            "dozvoljena_vozila": dozvoljena_vozila
        }

        marketi.append(market)

    #definisanje flote
    flota = [
        {
            "tip": 1,
            "naziv": "Kombi",
            "kapacitet": 1000,
            "fiksni_trosak": 60,
            "trosak_po_km": 0.55,
            "broj": len(marketi)
        },
        {
            "tip": 2,
            "naziv": "Manji kamion",
            "kapacitet": 3500,
            "fiksni_trosak": 100,
            "trosak_po_km": 0.90,
            "broj": len(marketi)
        },
        {
            "tip": 3,
            "naziv": "Veliki kamion",
            "kapacitet": 10000,
            "fiksni_trosak": 160,
            "trosak_po_km": 1.40,
            "broj": len(marketi)
        }
    ]

    #generisanje pocetnog rjesenja
    pocetno_rjesenje = generisi_pocetno_rjesenje(marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje)
    #odredjivanje broja raspolozivih vozila
    for vozilo in flota:
        broj_koristenih = 0
        for v in pocetno_rjesenje:
            if(v["tip"] == vozilo["tip"]):
                broj_koristenih += 1

        vozilo["broj"] = broj_koristenih + 2
    #generisanje vremenskih prozora na osnovu pocetnih ruta
    for vozilo in pocetno_rjesenje:
        ruta = vozilo["ruta"]
        trenutno_vrijeme = vozilo["polazak"]
        for i in range(1, len(ruta) - 1):
            prethodna = ruta[i-1]
            trenutna = ruta[i]
            trenutno_vrijeme += matrica_vremena[prethodna][trenutna]
            for market in marketi:
                if(market["id"] == trenutna):
                    market["prozor_od"] = max(dc_otvaranje, int(trenutno_vrijeme) - generator.randint(30, 90))
                    market["prozor_do"] = min(dc_zatvaranje, math.ceil(trenutno_vrijeme) + generator.randint(60, 180))
                    trenutno_vrijeme += market["istovar"]
                    break

    #zavrsna provjera dopustivosti
    if not dopustivo_rjesenje(pocetno_rjesenje, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje):
        raise ValueError("Pocetno rjesenje nove instance nije dopustivo.")

    return lokacije, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje, pocetno_rjesenje






#provjera izmijenjenih podataka i generisanje novog pocetnog rjesenja
def izmijeni_instancu(lokacije, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje):
    #provjera radnog vremena DC-a
    if not (0 <= dc_otvaranje < dc_zatvaranje <= 1440):
        raise ValueError("Neispravno radno vrijeme distributivnog centra.")
    #provjera flote
    for vozilo in flota:
        if(vozilo["kapacitet"] <= 0):
            raise ValueError("Kapacitet vozila mora biti pozitivan.")
        if(vozilo["fiksni_trosak"] < 0 or vozilo["trosak_po_km"] < 0):
            raise ValueError("Troskovi vozila ne smiju biti negativni.")
        if(vozilo["fiksni_trosak"] == 0 and vozilo["trosak_po_km"] == 0):
            raise ValueError("Vozilo mora imati barem jedan pozitivan trosak.")
        if(vozilo["broj"] < 0):
            raise ValueError("Broj vozila ne smije biti negativan.")

    #provjera marketa
    for market in marketi:
        if(market["kolicina"] <= 0):
            raise ValueError(f"Market {market['id']} ima neispravnu kolicinu robe.")
        if(market["istovar"] <= 0):
            raise ValueError(f"Market {market['id']} ima neispravno vrijeme istovara.")
        if not (dc_otvaranje <= market["prozor_od"] < market["prozor_do"] <= dc_zatvaranje):
            raise ValueError(f"Market {market['id']} ima neispravan vremenski prozor.")
        if(len(market["dozvoljena_vozila"]) == 0):
            raise ValueError(f"Market {market['id']} nema dozvoljenih vozila.")
        for tip in market["dozvoljena_vozila"]:
            if(tip not in [1, 2, 3]):
                raise ValueError("Nepostojeci tip vozila.")

        #provjera postoji li odgovarajuce vozilo
        postoji = False
        for vozilo in flota:
            if(vozilo["tip"] in market["dozvoljena_vozila"] and vozilo["kapacitet"] >= market["kolicina"] and vozilo["broj"] > 0):
                postoji = True
                break
        if not postoji:
            raise ValueError(f"Market {market['id']} nema odgovarajuce vozilo.")
    #generisanje pocetnog rjesenja za izmijenjene podatke
    pocetno_rjesenje = generisi_pocetno_rjesenje(marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje)
    #provjera dopustivosti
    if not dopustivo_rjesenje(pocetno_rjesenje, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje):
        raise ValueError("Nije pronadjeno dopustivo pocetno rjesenje.")

    return lokacije, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje, pocetno_rjesenje