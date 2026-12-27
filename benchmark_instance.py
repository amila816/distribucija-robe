import json
import math
from model import dopustiva_ruta, dopustivo_rjesenje


#ucitavanje podataka iz solomon fajla
def ucitaj_solomon(naziv):
    lokacije = []
    marketi = []
    broj_vozila = 0
    kapacitet = 0
    dc_otvaranje = 0
    dc_zatvaranje = 0

    with open(f"benchmark/solomon/{naziv}.txt", "r", encoding="utf-8") as fajl:
        for linija in fajl:
            podaci = linija.split()
            #preskacemo prazne linije
            if(len(podaci) == 0):
                continue
            #preskacemo tekst
            if not podaci[0].isdigit():
                continue

            #ucitavanje broja vozila i kapaciteta
            if(len(podaci) == 2):
                broj_vozila = int(podaci[0])
                kapacitet = int(podaci[1])

            #ucitavanje lokacija
            elif(len(podaci) == 7):
                lokacija = {
                    "ID": int(podaci[0]),
                    "x": int(podaci[1]),
                    "y": int(podaci[2])
                }

                lokacije.append(lokacija)

                #distributivni centar
                if(lokacija["ID"] == 0):
                    dc_otvaranje = int(podaci[4])
                    dc_zatvaranje = int(podaci[5])

                #marketi
                else:
                    market = {
                        "id": int(podaci[0]),
                        "kolicina": int(podaci[3]),
                        "prozor_od": int(podaci[4]),
                        "prozor_do": int(podaci[5]),
                        "istovar": int(podaci[6]),
                        "dozvoljena_vozila": [1]
                    }
                    marketi.append(market)

    return lokacije, marketi, broj_vozila, kapacitet, dc_otvaranje, dc_zatvaranje


#generisanje matrica udaljenosti i vremena
def generisi_matrice(lokacije):
    n = len(lokacije)
    matrica_udaljenosti = []
    matrica_vremena = []

    for i in range(n):
        red_udaljenosti = []
        red_vremena = []
        for j in range(n):
            razlika_x = lokacije[i]["x"] - lokacije[j]["x"]
            razlika_y = lokacije[i]["y"] - lokacije[j]["y"]

#vrijeme putovanja i udaljenost su jednaki
            udaljenost = math.sqrt(razlika_x**2 + razlika_y**2)

            red_udaljenosti.append(udaljenost)
            red_vremena.append(udaljenost)
        matrica_udaljenosti.append(red_udaljenosti)
        matrica_vremena.append(red_vremena)

    return matrica_udaljenosti, matrica_vremena




#ucitavanje flote benchmark instance
def ucitaj_flotu(naziv, broj_vozila, kapacitet, marketi, matrica_udaljenosti):

    #liu shen instance
    if(naziv == "R101A" or naziv == "C201A"):
        with open(f"benchmark/liu_shen/flota_{naziv}.json", "r", encoding="utf-8") as fajl:
            flota = json.load(fajl)

        #svi tipovi vozila imaju pristup svim marketima
        tipovi_vozila = []
        for vozilo in flota:
            tipovi_vozila.append(vozilo["tip"])

        for market in marketi:
            market["dozvoljena_vozila"] = tipovi_vozila.copy()

    #solomon instance
    else:
        #pronalazak najvece udaljenosti u matrici
        najveca_udaljenost = 0
        for red in matrica_udaljenosti:
            if(max(red) > najveca_udaljenost):
                najveca_udaljenost = max(red)

        fiksni_trosak = 2 * len(marketi) * najveca_udaljenost + 1

        flota = [
            {
                "tip": 1,
                "naziv": "Standardno vozilo",
                "kapacitet": kapacitet,
                "fiksni_trosak": fiksni_trosak,
                "trosak_po_km": 1,
                "broj": broj_vozila
            }
        ]

    return flota



#pomocna funkcija za sortiranje marketa
def kraj_prozora(market):
    return market["prozor_do"]


#generisanje pocetnog dopustivog rjesenja
def generisi_pocetno_rjesenje(marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje):
    rjesenje = []

    #sortiranje marketa prema kraju vremenskog prozora
    sortirani_marketi = marketi.copy()
    sortirani_marketi.sort(key=kraj_prozora)

    #broj koristenih vozila svakog tipa
    broj_koristenih = {}

    for vozilo in flota:
        broj_koristenih[vozilo["tip"]] = 0
        
    for market in sortirani_marketi:
        najbolja_ruta = None
        najbolja_pozicija = None
        najmanje_povecanje = float("inf")

        #pokusavamo umetnuti market u postojecu rutu
        for i in range(len(rjesenje)):
            ruta = rjesenje[i]["ruta"]
            for j in range(1, len(ruta)):
                probno_vozilo = rjesenje[i].copy()
                probno_vozilo["ruta"] = ruta.copy()
                probno_vozilo["ruta"].insert(j, market["id"])

                if dopustiva_ruta(probno_vozilo, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje):
                    prethodna = ruta[j-1]
                    sljedeca = ruta[j]
                    novi_market = market["id"]

                    povecanje = (matrica_udaljenosti[prethodna][novi_market] + matrica_udaljenosti[novi_market][sljedeca] - matrica_udaljenosti[prethodna][sljedeca])

                    if(povecanje < najmanje_povecanje):
                        najmanje_povecanje = povecanje
                        najbolja_ruta = i
                        najbolja_pozicija = j

        #ako smo pronasli odgovarajucu postojecu rutu
        if najbolja_ruta is not None:

            rjesenje[najbolja_ruta]["ruta"].insert(najbolja_pozicija, market["id"])

        #ako nismo, otvaramo novu rutu
        else:
            odabrano_vozilo = None
            for vozilo in flota:
                if(broj_koristenih[vozilo["tip"]] >= vozilo["broj"]):
                    continue
                if(vozilo["tip"] not in market["dozvoljena_vozila"]):
                    continue
                if(vozilo["kapacitet"] < market["kolicina"]):
                    continue
                if(odabrano_vozilo is None or vozilo["kapacitet"] > odabrano_vozilo["kapacitet"]):
                    odabrano_vozilo = vozilo

            if odabrano_vozilo is None:
                raise ValueError("Nema odgovarajuceg slobodnog vozila.")

            tip = odabrano_vozilo["tip"]
            broj_koristenih[tip] += 1

            novo_vozilo = {
                "id": odabrano_vozilo["naziv"][0] + str(broj_koristenih[tip]),
                "tip": tip,
                "polazak": dc_otvaranje,
                "ruta": [0, market["id"], 0]
            }

            if not dopustiva_ruta(novo_vozilo, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje):
                raise ValueError(f"Ruta za market {market['id']} nije dopustiva.")

            rjesenje.append(novo_vozilo)

    #provjera kompletnog rjesenja
    if not dopustivo_rjesenje(rjesenje, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje):
        raise ValueError("Pocetno rjesenje nije dopustivo.")

    return rjesenje



#ovom fjom pozivamo sve prethodne fje zajedno
def ucitaj_benchmark(naziv):
    #provjera naziva instance
    dozvoljene_instance = ["C101", "C201", "R101", "RC202", "R101A", "C201A"]

    if(naziv not in dozvoljene_instance):
        raise ValueError("Nepostojeca benchmark instanca.")

    #odredjivanje originalnog Solomon fajla
    if(naziv == "R101A" or naziv == "C201A"):
        naziv_solomon = naziv[:-1]
    else:
        naziv_solomon = naziv

    #ucitavanje lokacija i marketa
    lokacije, marketi, broj_vozila, kapacitet, dc_otvaranje, dc_zatvaranje = ucitaj_solomon(naziv_solomon)

    #provjera redoslijeda ID-jeva lokacija
    for i in range(len(lokacije)):
        if(lokacije[i]["ID"] != i):
            raise ValueError("Neispravan redoslijed lokacija.")

    #generisanje matrica
    matrica_udaljenosti, matrica_vremena = generisi_matrice(lokacije)

    #ucitavanje odgovarajuce flote
    flota = ucitaj_flotu(naziv, broj_vozila, kapacitet, marketi, matrica_udaljenosti)

    #generisanje pocetnog rjesenja
    pocetno_rjesenje = generisi_pocetno_rjesenje(
        marketi, flota, matrica_udaljenosti, matrica_vremena,
        dc_otvaranje, dc_zatvaranje
    )

    return lokacije, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje, pocetno_rjesenje


