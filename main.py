
import random
from instance import ucitaj_instancu
from model import ukupni_trosak, dopustivo_rjesenje
from tabu import tabu_search
from simulirano_taljenje import simulirano_taljenje
import time


#odabir instance
velicina = "velika"

#ucitavanje podataka odabrane instance
lokacije, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje, pocetno_rjesenje = ucitaj_instancu(velicina)

#trosak pocetnog rjesenja
pocetni_trosak = ukupni_trosak(
    pocetno_rjesenje, flota, matrica_udaljenosti
)

#zajednicki budzet evaluacija za oba algoritma
budzet_evaluacija = 2001

#ponovljivost rezultata
random.seed(42)

#pocetak mjerenja vremena
pocetak = time.perf_counter()

#pokretanje tabu seracha
najbolje, najbolji_trosak, historija_trenutnog, historija_najboljeg, broj_evaluacija_ts = tabu_search(pocetno_rjesenje, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje, max_iteracija=200, broj_susjeda=30, tabu_trajanje=10, max_evaluacija=budzet_evaluacija)

#vrijeme izvrsavanja tabu search algoritma
vrijeme_ts = time.perf_counter() - pocetak

print("Pocetni trosak:", round(pocetni_trosak, 2), "KM")
print("Najbolji trosak:", round(najbolji_trosak, 2), "KM")

print("Broj izvrsenih iteracija:", len(historija_trenutnog) - 1)
print("Broj evaluacija:", broj_evaluacija_ts)
print("Vrijeme izvrsavanja:", round(vrijeme_ts, 4), "s")

print("Pocetni broj vozila:", len(pocetno_rjesenje))
print("Konacni broj vozila:", len(najbolje))

print("Dopustivost najboljeg rjesenja:", dopustivo_rjesenje(najbolje, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje))
#najbolje pronadjeno rjesenje
print("\nNAJBOLJE RJESENJE:")
for vozilo in najbolje:
    print(vozilo)


#TEST SIMULIRANOG TALJENJA!!
print("\nSIMULIRANO TALJENJE")

random.seed(42)

#pocetak mjerenja vremena
pocetak = time.perf_counter()

najbolje_sa, najbolji_trosak_sa, historija_trenutnog_sa, historija_najboljeg_sa, historija_temperature, broj_evaluacija_sa = simulirano_taljenje( pocetno_rjesenje, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje, max_iteracija=2000, pocetna_temperatura=100, faktor_hladjenja=0.997, min_temperatura=0.1, max_evaluacija=budzet_evaluacija)

#vrijeme izvrsavanja simuliranog taljenja
vrijeme_sa = time.perf_counter() - pocetak

#rezultati simuliranog taljenja
print("Najbolji trosak:", round(najbolji_trosak_sa, 2), "KM")
print("Broj izvrsenih iteracija:", len(historija_trenutnog_sa) - 1)
print("Broj evaluacija:", broj_evaluacija_sa)
print("Vrijeme izvrsavanja:", round(vrijeme_sa, 4), "s")
print("Konacni broj vozila:", len(najbolje_sa))
print("Konacna temperatura:", round(historija_temperature[-1], 4))

print("Usteda:", round(pocetni_trosak - najbolji_trosak_sa, 2), "KM")

print("Poboljsanje:", round(
    (pocetni_trosak - najbolji_trosak_sa) / pocetni_trosak * 100, 2
), "%")

print("Dopustivost najboljeg rjesenja:", dopustivo_rjesenje(
    najbolje_sa, marketi, flota, matrica_vremena,
    dc_otvaranje, dc_zatvaranje
))

print("\nNAJBOLJE RJESENJE - SIMULIRANO KALJENJE:")

for vozilo in najbolje_sa:
    print(vozilo)


#krajnji rezultati
print("\nPREGLED REZULTATA")
print("Pocetni trosak:", round(pocetni_trosak, 2), "KM")
print("Tabu Search:", round(najbolji_trosak, 2), "KM")
print("Simulated Annealing:", round(najbolji_trosak_sa, 2), "KM")


print("Usteda:", round(pocetni_trosak - najbolji_trosak, 2), "KM")
print("Poboljsanje:", round((pocetni_trosak - najbolji_trosak) / pocetni_trosak * 100, 4), "%")