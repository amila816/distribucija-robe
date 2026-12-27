import csv
import statistics
import matplotlib.pyplot as plt

# Ucitavanje rezultata eksperimenata
rezultati_ts = []
rezultati_sa = []
velicina = "velika"

with open(f"rezultati/eksperimenti_{velicina}.csv", "r", encoding="utf-8") as fajl:
    citac = csv.DictReader(fajl)

    for rezultat in citac:
        rezultat["seed"] = int(rezultat["seed"])
        rezultat["najbolji_trosak"] = float(rezultat["najbolji_trosak"])
        rezultat["vrijeme"] = float(rezultat["vrijeme"])

        if (rezultat["algoritam"] == "Tabu Search"):
            rezultati_ts.append(rezultat)
        else:
            rezultati_sa.append(rezultat)


# Izdvajanje podataka za grafikone
seedovi_ts = []
seedovi_sa = []
troskovi_ts = []
troskovi_sa = []
vremena_ts = []
vremena_sa = []

for rezultat in rezultati_ts:
    seedovi_ts.append(rezultat["seed"])
    troskovi_ts.append(rezultat["najbolji_trosak"])
    vremena_ts.append(rezultat["vrijeme"])

for rezultat in rezultati_sa:
    seedovi_sa.append(rezultat["seed"])
    troskovi_sa.append(rezultat["najbolji_trosak"])
    vremena_sa.append(rezultat["vrijeme"])


#PRVI GRAFIK-poredjenje troskova po seedovima

plt.figure(figsize=(10, 5))

plt.plot(seedovi_ts, troskovi_ts, marker="o", label="Tabu Search")
plt.plot(seedovi_sa, troskovi_sa, marker="o", label="Simulated Annealing")

plt.xlabel("Seed")
plt.ylabel("Najbolji pronadjeni trosak (KM)")
plt.title(f"Poredjenje troskova po seedovima - {velicina} instanca")

plt.xticks(seedovi_ts)
plt.legend()
plt.grid(alpha=0.3)
plt.tight_layout()

plt.savefig(f"rezultati/troskovi_po_seedovima_{velicina}.png", dpi=300)
plt.close()


#DRUGI GRAFIK-poredjenje statistickih pokazatelja troska

statistika_ts = [
    min(troskovi_ts),
    statistics.mean(troskovi_ts),
    max(troskovi_ts)
]

statistika_sa = [
    min(troskovi_sa),
    statistics.mean(troskovi_sa),
    max(troskovi_sa)
]

pozicije = [0, 1, 2]
sirina = 0.35

plt.figure(figsize=(10, 5))

plt.bar(
    [x - sirina / 2 for x in pozicije],
    statistika_ts,
    width=sirina,
    label="Tabu Search"
)

plt.bar(
    [x + sirina / 2 for x in pozicije],
    statistika_sa,
    width=sirina,
    label="Simulated Annealing"
)

plt.xticks(pozicije, ["Najbolji", "Prosjecni", "Najgori"])
plt.ylabel("Trosak (KM)")
plt.title(f"Poredjenje statistickih pokazatelja troska - {velicina} instanca")

plt.legend()
plt.tight_layout()

plt.savefig(f"rezultati/statistika_troskova_{velicina}.png", dpi=300)
plt.close()


#TRECI GRAFIK-pporedjenje prosjecnog vremena izvrsavanja

prosjecno_vrijeme_ts = statistics.mean(vremena_ts)
prosjecno_vrijeme_sa = statistics.mean(vremena_sa)

plt.figure(figsize=(8, 5))

plt.bar(
    ["Tabu Search", "Simulated Annealing"],
    [prosjecno_vrijeme_ts, prosjecno_vrijeme_sa],
    color=["tab:blue", "tab:orange"]
)

plt.ylabel("Prosjecno vrijeme (s)")
plt.title(f"Poredjenje prosjecnog vremena izvrsavanja - {velicina} instanca")

plt.tight_layout()

plt.savefig(f"rezultati/vrijeme_izvrsavanja_{velicina}.png", dpi=300)
plt.close()

print("Svi grafikoni uspjesno kreirani.")