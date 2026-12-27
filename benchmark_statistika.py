import csv
import statistics


#ucitavanje rezultata eksperimenata
rezultati = []
with open("rezultati/benchmark_eksperimenti_2001.csv", "r", encoding="utf-8") as fajl:
    citac = csv.DictReader(fajl)

    for rezultat in citac:
        rezultat["seed"] = int(rezultat["seed"])
        rezultat["broj_vozila"] = int(rezultat["broj_vozila"])
        rezultat["udaljenost"] = float(rezultat["udaljenost"])
        rezultat["najbolji_trosak"] = float(rezultat["najbolji_trosak"])
        rezultat["vrijeme"] = float(rezultat["vrijeme"])
        rezultat["broj_evaluacija"] = int(rezultat["broj_evaluacija"])
        rezultat["dopustivo"] = rezultat["dopustivo"] == "True"
        rezultati.append(rezultat)

#provjera ukupnog broja eksperimenata
if(len(rezultati) != 120):
    raise ValueError("Neispravan broj eksperimenata.")


#rezultati iz literature
solomon_reference = {
    "C101": [10, 828.94],
    "C201": [3, 591.56],
    "R101": [19, 1650.80],
    "RC202": [3, 1365.65]
}

liu_shen_reference = {
    "R101A": 4314.36,
    "C201A": 5695.02
}


instance = ["C101", "C201", "R101", "RC202", "R101A", "C201A"]
algoritmi = ["Tabu Search", "Simulated Annealing"]
statisticki_rezultati = []


#pomocne funkcije za odredjivanje najboljeg rjesenja
def kljuc_solomon(rezultat):
    return rezultat["broj_vozila"], rezultat["udaljenost"]

def kljuc_liu_shen(rezultat):
    return rezultat["najbolji_trosak"]


#statisticka analiza za svaku instancu i algoritam
for naziv in instance:
    for algoritam in algoritmi:
        grupa = []
        #izdvajanje odgovarajucih 10 rezultata
        for rezultat in rezultati:
            if(rezultat["instanca"] == naziv and rezultat["algoritam"] == algoritam):
                grupa.append(rezultat)

        if(len(grupa) != 10):
            raise ValueError("Neispravan broj pokretanja.")

        seedovi = []
        vozila = []
        udaljenosti = []
        troskovi = []
        vremena = []
        evaluacije = []
        sva_dopustiva = True

        for rezultat in grupa:
            seedovi.append(rezultat["seed"])
            vozila.append(rezultat["broj_vozila"])
            udaljenosti.append(rezultat["udaljenost"])
            troskovi.append(rezultat["najbolji_trosak"])
            vremena.append(rezultat["vrijeme"])
            evaluacije.append(rezultat["broj_evaluacija"])

            if not rezultat["dopustivo"]:
                sva_dopustiva = False

        #provjera seedova
        if(sorted(seedovi) != list(range(1, 11))):
            raise ValueError("Neispravni seedovi.")

        if not sva_dopustiva:
            raise ValueError("Postoji nedopustivo rjesenje.")

        #zajednicki statisticki pokazatelji
        statistika = {
            "instanca": naziv,
            "algoritam": algoritam,
            "broj_pokretanja": len(grupa),
            "prosjecni_broj_vozila": statistics.mean(vozila),
            "prosjecna_udaljenost": statistics.mean(udaljenosti),
            "devijacija_broja_vozila": statistics.stdev(vozila),
            "devijacija_udaljenosti": statistics.stdev(udaljenosti),
            "prosjecno_vrijeme": statistics.mean(vremena),
            "min_evaluacija": min(evaluacije),
            "max_evaluacija": max(evaluacije),
            "sva_dopustiva": sva_dopustiva
        }

        print("\nINSTANCA:", naziv)
        print("ALGORITAM:", algoritam)
        print("\n\n")

        #statistika za Solomon instance
        if(naziv in solomon_reference):
            najbolje = min(grupa, key=kljuc_solomon)
            najgore = max(grupa, key=kljuc_solomon)
            ref_vozila = solomon_reference[naziv][0]
            ref_udaljenost = solomon_reference[naziv][1]

            odstupanje_vozila = (
                (najbolje["broj_vozila"] - ref_vozila)
                / ref_vozila * 100
            )

            odstupanje_udaljenosti = None

            #udaljenosti direktno poredimo ako je broj vozila jednak
            if(najbolje["broj_vozila"] == ref_vozila):
                odstupanje_udaljenosti = ((najbolje["udaljenost"] - ref_udaljenost) / ref_udaljenost * 100)

            statistika["najbolji_broj_vozila"] = najbolje["broj_vozila"]
            statistika["najbolja_udaljenost"] = najbolje["udaljenost"]
            statistika["najgori_broj_vozila"] = najgore["broj_vozila"]
            statistika["najgora_udaljenost"] = najgore["udaljenost"]
            statistika["referentni_broj_vozila"] = ref_vozila
            statistika["referentna_udaljenost"] = ref_udaljenost
            statistika["odstupanje_vozila"] = odstupanje_vozila
            statistika["odstupanje_udaljenosti"] = odstupanje_udaljenosti

            print("Najbolji broj vozila:", najbolje["broj_vozila"])
            print("Najbolja udaljenost:", round(najbolje["udaljenost"], 2))

            print("Najgore rjesenje:", najgore["broj_vozila"],
                  "vozila,", round(najgore["udaljenost"], 2))

            print("Referentni broj vozila:", ref_vozila)
            print("Referentna udaljenost:", ref_udaljenost)

            print("Odstupanje broja vozila:", round(odstupanje_vozila, 2), "%")

            if odstupanje_udaljenosti is not None:
                print("Odstupanje udaljenosti:",
                      round(odstupanje_udaljenosti, 2), "%")
            else:
                print("Direktno poredjenje udaljenosti nije primjenjivo.")


        #statistika za Liu-Shen instance
        else:

            najbolje = min(grupa, key=kljuc_liu_shen)
            najgore = max(grupa, key=kljuc_liu_shen)

            referentni_trosak = liu_shen_reference[naziv]

            odstupanje_troska = (
                (najbolje["najbolji_trosak"] - referentni_trosak)
                / referentni_trosak * 100
            )

            statistika["najbolji_broj_vozila"] = najbolje["broj_vozila"]
            statistika["najbolja_udaljenost"] = najbolje["udaljenost"]

            statistika["najbolji_trosak"] = najbolje["najbolji_trosak"]
            statistika["najgori_trosak"] = najgore["najbolji_trosak"]
            statistika["prosjecni_trosak"] = statistics.mean(troskovi)
            statistika["devijacija_troska"] = statistics.stdev(troskovi)

            statistika["referentni_trosak"] = referentni_trosak
            statistika["odstupanje_troska"] = odstupanje_troska

            print("Najbolji trosak:", round(najbolje["najbolji_trosak"], 2))
            print("Najgori trosak:", round(najgore["najbolji_trosak"], 2))
            print("Prosjecni trosak:", round(statistics.mean(troskovi), 2))
            print("Standardna devijacija:", round(statistics.stdev(troskovi), 2))

            print("Referentni trosak:", referentni_trosak)
            print("Odstupanje troska:", round(odstupanje_troska, 2), "%")


        #zajednicki ispis statistike
        print("Prosjecni broj vozila:", round(statistics.mean(vozila), 2))
        print("Prosjecna udaljenost:", round(statistics.mean(udaljenosti), 2))
        print("Standardna devijacija broja vozila:", round(statistics.stdev(vozila), 2))
        print("Standardna devijacija udaljenosti:", round(statistics.stdev(udaljenosti), 2))

        print("Prosjecno vrijeme:", round(statistics.mean(vremena), 4), "s")
        print("Minimalan broj evaluacija:", min(evaluacije))
        print("Maksimalan broj evaluacija:", max(evaluacije))
        print("Sva rjesenja dopustiva:", sva_dopustiva)

        statisticki_rezultati.append(statistika)


#cuvanje statistickih rezultata
kolone = [
    "instanca",
    "algoritam",
    "broj_pokretanja",
    "najbolji_broj_vozila",
    "najbolja_udaljenost",
    "najgori_broj_vozila",
    "najgora_udaljenost",
    "prosjecni_broj_vozila",
    "prosjecna_udaljenost",
    "devijacija_broja_vozila",
    "devijacija_udaljenosti",
    "najbolji_trosak",
    "najgori_trosak",
    "prosjecni_trosak",
    "devijacija_troska",
    "referentni_broj_vozila",
    "referentna_udaljenost",
    "referentni_trosak",
    "odstupanje_vozila",
    "odstupanje_udaljenosti",
    "odstupanje_troska",
    "prosjecno_vrijeme",
    "min_evaluacija",
    "max_evaluacija",
    "sva_dopustiva"
]

with open("rezultati/benchmark_statistika.csv", "w", encoding="utf-8", newline="") as fajl:

    pisanje = csv.DictWriter(fajl, fieldnames=kolone)

    pisanje.writeheader()
    pisanje.writerows(statisticki_rezultati)


print("\nStatistika benchmark eksperimenata uspjesno sacuvana.")