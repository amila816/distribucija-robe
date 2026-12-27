#ovdje imamo ucitane sve podatke koji opisuju jednu instancu problema
#dakle, lokacije, matrice udaljenosti i vremena, flota i marketi

import json
import csv
from model import dopustivo_rjesenje


def ucitaj_instancu(velicina):
    #odabir instance
    if(velicina == "mala"):
        fajl_lokacije = "podaci/lokacije.csv"
        fajl_marketi = "podaci/marketi.json"
        fajl_flota = "podaci/flota.json"
    elif(velicina == "velika"):
        fajl_lokacije = "podaci/lokacije_velika.csv"
        fajl_marketi = "podaci/marketi_velika.json"
        fajl_flota = "podaci/flota_velika.json"
    else:
        raise ValueError("Nepostojeca velicina instance.")


    fajl_udaljenosti = f"podaci/matrica_udaljenosti_{velicina}.json"
    fajl_vremena = f"podaci/matrica_vremena_{velicina}.json"
    fajl_pocetno = f"podaci/pocetno_rjesenje_{velicina}.json"


    #ucitavanje geografskih lokacija
    lokacije = []
    with open(fajl_lokacije, "r", encoding="utf-8-sig") as fajl:
        citac = csv.DictReader(fajl)

        for lokacija in citac:
            if(lokacija["lat"] and lokacija["lng"]):
                lokacija["ID"] = int(lokacija["ID"])
                lokacija["lat"] = float(lokacija["lat"])
                lokacija["lng"] = float(lokacija["lng"])

                lokacije.append(lokacija)


    #ucitavanje matrica
    with open(fajl_udaljenosti, "r", encoding="utf-8") as fajl:
        matrica_udaljenosti = json.load(fajl)

    with open(fajl_vremena, "r", encoding="utf-8") as fajl:
        matrica_vremena = json.load(fajl)

    #ucitavanje dva fajla marketi.json i flota.json
    with open(fajl_marketi, "r", encoding="utf-8") as fajl:
        marketi = json.load(fajl)

    with open(fajl_flota, "r", encoding="utf-8") as fajl:
        flota = json.load(fajl)


    #ucitavanje pocetnog rjesenja
    with open(fajl_pocetno, "r", encoding="utf-8") as fajl:
        pocetno_rjesenje = json.load(fajl)


    #definisimo i radno vrijeme distributivnog centra
    dc_otvaranje = 300
    dc_zatvaranje = 1260


    #PROVJERE!!
    #provjera redoslijeda id-jeva lokacija
    for i in range(len(lokacije)):
        if(lokacije[i]["ID"] != i):
            raise ValueError("neispravan redoslijed lokacija.")


    #provjera jesul svi marketi iz marketi.json prisutni u lokacije.csv
    #i jesul im id-jevi jedinstveni
    #set() - to je struktura podataka koja ne dozvoljava duplikate - slicno kao set kod cpp
    id_marketa = []
    for market in marketi:
        id_marketa.append(market["id"])

    #provjera duplikata
    if(len(id_marketa) != len(set(id_marketa))):
        raise ValueError("postoje duplikati ID-jeva marketa.")

    #provjera jel se podudaraju idjevi
    if(set(id_marketa) != set(range(1, len(lokacije)))):
        raise ValueError("ID-jevi marketa i lokacija se ne podudaraju.")


    #provjera dimenzija matrica
    n = len(lokacije)

    if(len(matrica_udaljenosti) != n or len(matrica_vremena) != n):
        raise ValueError("Neispravan broj redova matrica.")
    for i in range(n):
        if(len(matrica_udaljenosti[i]) != n or len(matrica_vremena[i]) != n):
            raise ValueError("Neispravan broj kolona matrica.")


    #provjera podataka o floti - jesul kapaciteti pozitivni, troskovi nenegativni
    #i jel broj raspolozivih vozila validan

    tipovi_vozila = []

    for vozilo in flota:
        if(vozilo["kapacitet"] <= 0):
            raise ValueError("Neispravan kapacitet vozila.")
        if(vozilo["fiksni_trosak"] < 0 or vozilo["trosak_po_km"] < 0):
            raise ValueError("Neispravan trosak vozila.")
        if(not isinstance(vozilo["broj"], int) or vozilo["broj"] < 0):
            raise ValueError("Neispravan broj vozila.")

        tipovi_vozila.append(vozilo["tip"])

    if(len(tipovi_vozila) != len(set(tipovi_vozila))):
        raise ValueError("Postoje duplikati tipova vozila.")


    #provjera podataka o marketima - kolicina robe, vremenski prozor, vrijeme istovara, dozvoljene tipove vozila
    for market in marketi:
        if(market["kolicina"] <= 0):
            raise ValueError("Neispravna kolicina robe.")
        if(market["istovar"] <= 0):
            raise ValueError("Neispravno vrijeme istovara.")
        if not(dc_otvaranje <= market["prozor_od"] < market["prozor_do"] <= dc_zatvaranje):
            raise ValueError("Neispravan vremenski prozor.")
        if(len(market["dozvoljena_vozila"]) == 0):
            raise ValueError("Market nema dozvoljenih vozila.")
        for tip in market["dozvoljena_vozila"]:
            if(tip not in tipovi_vozila):
                raise ValueError("Nepostojeci tip vozila.")


    #provjera mozel svaki market primiti svu robu odjednom
    #za svaki market idemo kroz sve tipove vozila i trazimo bar jedan koji ima pristup tom marketu, ima dovoljan kapacitet, raspoloziv je u floti.
    #ako takvo vozilo ne postoji, instanca sigurno nema dopustivo rjesenje
    for market in marketi:
        postoji_vozilo = False
        for vozilo in flota:
            if(vozilo["tip"] in market["dozvoljena_vozila"] and vozilo["kapacitet"] >= market["kolicina"] and vozilo["broj"] > 0):
                postoji_vozilo = True
                break

        if not postoji_vozilo:
            raise ValueError(f"Market {market['id']} nema odgovarajuce vozilo.")


    #provjera dopustivosti pocetnog rjesenja
    if not dopustivo_rjesenje(pocetno_rjesenje, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje):
        raise ValueError("Pocetno rjesenje nije dopustivo.")


    print("Ucitana instanca:", velicina)
    print("Broj marketa:", len(marketi))
    print("Validacija ulaznih podataka uspjesna.")


    return lokacije, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje, pocetno_rjesenje


