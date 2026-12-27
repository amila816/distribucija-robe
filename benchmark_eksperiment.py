import random
import time
import csv
from benchmark_instance import ucitaj_benchmark
from model import ukupni_trosak, dopustivo_rjesenje, duzina_rute
from tabu import tabu_search
from simulirano_taljenje import simulirano_taljenje


#racunanje ukupne udaljenosti kompletnog rjesenja
def ukupna_udaljenost(rjesenje, matrica_udaljenosti):
    udaljenost = 0
    for vozilo in rjesenje:
        udaljenost += duzina_rute(vozilo["ruta"], matrica_udaljenosti)

    return udaljenost


#parametri eksperimenata
instance = ["C101", "C201", "R101", "RC202", "R101A", "C201A"]
algoritmi = ["Tabu Search", "Simulated Annealing"]
budzet_evaluacija = 2001
broj_pokretanja = 10
seedovi = list(range(1, broj_pokretanja + 1))
rezultati = []


#eksperimenti za sve benchmark instance
for naziv in instance:
    #ucitavanje instance
    lokacije, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje, pocetno_rjesenje = ucitaj_benchmark(naziv)

    pocetni_trosak = ukupni_trosak(pocetno_rjesenje, flota, matrica_udaljenosti)
    pocetna_udaljenost = ukupna_udaljenost(pocetno_rjesenje, matrica_udaljenosti)

    print("\nBENCHMARK INSTANCA:", naziv)
    

    #pokretanje oba algoritma
    for algoritam in algoritmi:
        #pokretanje algoritma sa razlicitim seedovima
        for seed in seedovi:
            random.seed(seed)
            pocetak = time.perf_counter()
            if(algoritam == "Tabu Search"):
                najbolje, najbolji_trosak, historija_trenutnog, historija_najboljeg, broj_evaluacija = tabu_search(pocetno_rjesenje, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje, max_iteracija=200, broj_susjeda=30, tabu_trajanje=10, max_evaluacija=budzet_evaluacija)

            else:

                najbolje, najbolji_trosak, historija_trenutnog, historija_najboljeg, historija_temperature, broj_evaluacija = simulirano_taljenje(pocetno_rjesenje, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje, max_iteracija=2000, pocetna_temperatura=100, faktor_hladjenja=0.997, min_temperatura=0.1, max_evaluacija=budzet_evaluacija)

            vrijeme = time.perf_counter() - pocetak

            udaljenost = ukupna_udaljenost(najbolje, matrica_udaljenosti)

            dopustivo = dopustivo_rjesenje(najbolje, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje)

            #cuvanje rezultata jednog pokretanja
            rezultat = {
                "instanca": naziv,
                "algoritam": algoritam,
                "seed": seed,
                "pocetni_broj_vozila": len(pocetno_rjesenje),
                "broj_vozila": len(najbolje),
                "pocetna_udaljenost": pocetna_udaljenost,
                "udaljenost": udaljenost,
                "pocetni_trosak": pocetni_trosak,
                "najbolji_trosak": najbolji_trosak,
                "vrijeme": vrijeme,
                "broj_evaluacija": broj_evaluacija,
                "broj_iteracija": len(historija_trenutnog) - 1,
                "dopustivo": dopustivo
            }

            rezultati.append(rezultat)

            #ispis rezultata
            print(algoritam,"  Seed:", seed,"  Vozila:", len(najbolje),"  Udaljenost:", round(udaljenost, 2), "  Fja cilja:", round(najbolji_trosak, 2), "  Vrijeme:", round(vrijeme, 4), "s", "  Dopustivo:", dopustivo)


#cuvanje rezultata u CSV fajl
kolone = [
    "instanca",
    "algoritam",
    "seed",
    "pocetni_broj_vozila",
    "broj_vozila",
    "pocetna_udaljenost",
    "udaljenost",
    "pocetni_trosak",
    "najbolji_trosak",
    "vrijeme",
    "broj_evaluacija",
    "broj_iteracija",
    "dopustivo"
]

with open("rezultati/benchmark_eksperimenti_2001.csv", "w", encoding="utf-8", newline="") as fajl:

    pisanje = csv.DictWriter(fajl, fieldnames=kolone)

    pisanje.writeheader()
    pisanje.writerows(rezultati)


print("\nUkupan broj izvrsenih eksperimenata:", len(rezultati))
print("Rezultati benchmark eksperimenata uspjesno sacuvani.")