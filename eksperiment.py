import random, time, statistics, csv
from instance import ucitaj_instancu
from model import ukupni_trosak, dopustivo_rjesenje
from tabu import tabu_search
from simulirano_taljenje import simulirano_taljenje


#odabir instance
velicina = "velika"

#ucitavanje podataka odabrane instance
lokacije, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje, pocetno_rjesenje = ucitaj_instancu(velicina)




pocetni_trosak = ukupni_trosak(pocetno_rjesenje, flota, matrica_udaljenosti)

#parametri eksperimenta
budzet_evaluacija = 2001
broj_pokretanja = 10

seedovi = list(range(1, broj_pokretanja + 1))
rezultati = []

#eksperimenti za tabu search
for seed in seedovi:
    random.seed(seed)
    pocetak = time.perf_counter()

    najbolje, najbolji_trosak, historija_trenutnog, historija_najboljeg, broj_evaluacija = tabu_search(pocetno_rjesenje, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje, max_iteracija=200, broj_susjeda=30, tabu_trajanje=10, max_evaluacija=budzet_evaluacija)
    vrijeme = time.perf_counter() - pocetak

    #cuvanje rezultata jednog pokretanja
    rezultat = {
        "algoritam": "Tabu Search",
        "seed": seed,
        "najbolji_trosak": najbolji_trosak,
        "vrijeme": vrijeme,
        "broj_evaluacija": broj_evaluacija,
        "broj_iteracija": len(historija_trenutnog) - 1,
        "broj_vozila": len(najbolje),
        "dopustivo": dopustivo_rjesenje( najbolje, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje)
    }

    rezultati.append(rezultat)
    print("Tabu Search | Seed:", seed,
          "| Trosak:", round(najbolji_trosak, 2),
          "| Vrijeme:", round(vrijeme, 4), "s")


    #eksperimenti za simulirano taljenje
for seed in seedovi:

    random.seed(seed)

    pocetak = time.perf_counter()

    najbolje, najbolji_trosak, historija_trenutnog, historija_najboljeg, historija_temperature, broj_evaluacija = simulirano_taljenje(
        pocetno_rjesenje,
        marketi,
        flota,
        matrica_udaljenosti,
        matrica_vremena,
        dc_otvaranje,
        dc_zatvaranje,
        max_iteracija=2000,
        pocetna_temperatura=100,
        faktor_hladjenja=0.997,
        min_temperatura=0.1,
        max_evaluacija=budzet_evaluacija
    )

    vrijeme = time.perf_counter() - pocetak

    #cuvanje rezultata jednog pokretanja
    rezultat = {
        "algoritam": "Simulated Annealing",
        "seed": seed,
        "najbolji_trosak": najbolji_trosak,
        "vrijeme": vrijeme,
        "broj_evaluacija": broj_evaluacija,
        "broj_iteracija": len(historija_trenutnog) - 1,
        "broj_vozila": len(najbolje),
        "dopustivo": dopustivo_rjesenje(
            najbolje, marketi, flota, matrica_vremena,
            dc_otvaranje, dc_zatvaranje
        )
    }

    rezultati.append(rezultat)

    print("Simulated Annealing | Seed:", seed, "| Trosak:", round(najbolji_trosak, 2), "| Vrijeme:", round(vrijeme, 4), "s")


#STATISTIKA

#razdvajanje rezultata prema algoritmu
rezultati_ts = []
rezultati_sa = []

for rezultat in rezultati:
    if (rezultat["algoritam"] == "Tabu Search"):
        rezultati_ts.append(rezultat)
    else:
        rezultati_sa.append(rezultat)

#racunanje statistickih pokazatelja
def statistika(rezultati_algoritma):

    troskovi = []
    vremena = []
    evaluacije = []

    for rezultat in rezultati_algoritma:
        troskovi.append(rezultat["najbolji_trosak"])
        vremena.append(rezultat["vrijeme"])
        evaluacije.append(rezultat["broj_evaluacija"])

    #racunanje statistickih pokazatelja troska
    najbolji = min(troskovi)
    najgori = max(troskovi)
    prosjecni = statistics.mean(troskovi)

    #standardna devijacija
    devijacija = statistics.stdev(troskovi)

    #prosjecno vrijeme izvrsavanja
    prosjecno_vrijeme = statistics.mean(vremena)

    #procentualno poboljsanje u odnosu na pocetno rjesenje
    poboljsanje = (pocetni_trosak - prosjecni) / pocetni_trosak * 100

    #provjera dopustivosti svih rjesenja
    sva_dopustiva = True

    for rezultat in rezultati_algoritma:
        if (rezultat["dopustivo"] == False):
            sva_dopustiva = False
            break

    #ispis statistike
    print("Broj pokretanja:", len(rezultati_algoritma))
    print("Najbolji trosak:", round(najbolji, 2), "KM")
    print("Najgori trosak:", round(najgori, 2), "KM")
    print("Prosjecni trosak:", round(prosjecni, 2), "KM")
    print("Standardna devijacija:", round(devijacija, 2), "KM")
    print("Prosjecno vrijeme:", round(prosjecno_vrijeme, 4), "s")
    print("Prosjecno poboljsanje:", round(poboljsanje, 4), "%")
    print("Minimalan broj evaluacija:", min(evaluacije))
    print("Maksimalan broj evaluacija:", max(evaluacije))
    print("Sva rjesenja dopustiva:", sva_dopustiva)


print("\nSTATISTIKA - TABU SEARCH")
print("--------------------------")
statistika(rezultati_ts)

print("\nSTATISTIKA - SIMULATED ANNEALING")
print("--------------------------")
statistika(rezultati_sa)


#cuvanje rezultata eksperimenata u csv fajl

kolone = [
    "algoritam",
    "seed",
    "najbolji_trosak",
    "vrijeme",
    "broj_evaluacija",
    "broj_iteracija",
    "broj_vozila",
    "dopustivo"
]

with open(f"rezultati/eksperimenti_{velicina}.csv", "w", encoding="utf-8", newline="") as fajl:

    pisanje = csv.DictWriter(fajl, fieldnames=kolone)

    pisanje.writeheader()

    pisanje.writerows(rezultati)

print("\nRezultati eksperimenata uspjesno sacuvani.")