import csv
import matplotlib.pyplot as plt


#ucitavanje statistickih rezultata
rezultati = {}
with open("rezultati/benchmark_statistika.csv", "r", encoding="utf-8") as fajl:
    citac = csv.DictReader(fajl)

    for rezultat in citac:
        naziv = rezultat["instanca"]
        algoritam = rezultat["algoritam"]
        rezultati[(naziv, algoritam)] = rezultat


solomon = ["C101", "C201", "R101", "RC202"]
liu_shen = ["R101A", "C201A"]
sve_instance = solomon + liu_shen


#pomocna funkcija za izdvajanje podataka iz rezultata
def izdvoji_podatke(instance, algoritam, kolona):
    vrijednosti = []
    for naziv in instance:
        vrijednosti.append(float(rezultati[(naziv, algoritam)][kolona]))

    return vrijednosti


#pomocna funkcija za grupisane stubicaste grafikone
def poredjenje(ax, instance, kolona, referentna_kolona=None):
    vrijednosti_ts = izdvoji_podatke(instance, "Tabu Search", kolona)
    vrijednosti_sa = izdvoji_podatke(instance, "Simulated Annealing", kolona)

    pozicije = list(range(len(instance)))
    sirina = 0.25

    if referentna_kolona is not None:
        referentne = izdvoji_podatke(instance, "Tabu Search", referentna_kolona)

        stubovi_ts = ax.bar([x - sirina for x in pozicije], vrijednosti_ts, width=sirina, label="Tabu Search", color="tab:blue")
        stubovi_sa = ax.bar(pozicije, vrijednosti_sa, width=sirina, label="Simulated Annealing", color="tab:orange")
        stubovi_ref = ax.bar([x + sirina for x in pozicije], referentne, width=sirina, label="Referentno rjesenje", color="tab:green")

    else:

        stubovi_ts = ax.bar([x - sirina / 2 for x in pozicije], vrijednosti_ts, width=sirina, label="Tabu Search", color="tab:blue")
        stubovi_sa = ax.bar([x + sirina / 2 for x in pozicije], vrijednosti_sa, width=sirina, label="Simulated Annealing", color="tab:orange")
        stubovi_ref = None

    ax.set_xticks(pozicije)
    ax.set_xticklabels(instance)
    ax.grid(axis="y", alpha=0.3)
    ax.set_axisbelow(True)
    ax.legend()

    return stubovi_ts, stubovi_sa, stubovi_ref


#PRVI GRAFIK-broj vozila kod Solomon instanci
fig, ax = plt.subplots(figsize=(10, 5))

poredjenje(ax, solomon, "najbolji_broj_vozila", "referentni_broj_vozila")
ax.set_title("Poredjenje broja vozila - Solomon")
ax.set_ylabel("Broj vozila")

plt.tight_layout()
plt.savefig("rezultati/benchmark_solomon_vozila.png", dpi=300)
plt.close()


#DRUGI GRAFIK-ukupna udaljenost Solomon rjesenja
fig, ax = plt.subplots(figsize=(10, 5))
stubovi_ts, stubovi_sa, stubovi_ref = poredjenje(ax, solomon, "najbolja_udaljenost", "referentna_udaljenost")

#prikaz broja vozila iznad odgovarajucih stubova
vozila_ts = izdvoji_podatke(solomon, "Tabu Search", "najbolji_broj_vozila")
vozila_sa = izdvoji_podatke(solomon, "Simulated Annealing", "najbolji_broj_vozila")
vozila_ref = izdvoji_podatke(solomon, "Tabu Search", "referentni_broj_vozila")
ax.bar_label(stubovi_ts, labels=[str(int(x)) + " voz." for x in vozila_ts], padding=3, fontsize=8)
ax.bar_label(stubovi_sa, labels=[str(int(x)) + " voz." for x in vozila_sa], padding=3, fontsize=8)
ax.bar_label(stubovi_ref, labels=[str(int(x)) + " voz." for x in vozila_ref], padding=3, fontsize=8)
ax.margins(y=0.15)
ax.set_title("Udaljenosti najboljih Solomon rjesenja")
ax.set_ylabel("Ukupna udaljenost")

plt.tight_layout()
plt.savefig("rezultati/benchmark_solomon_udaljenosti.png", dpi=300)
plt.close()


#TRECI GRAFIK-troskovi kod Liu-Shen instanci
fig, ax = plt.subplots(1, 2, figsize=(13, 5))
poredjenje(ax[0], liu_shen, "najbolji_trosak", "referentni_trosak")
ax[0].set_title("Najbolji trosak")
ax[0].set_ylabel("Ukupni trosak")
poredjenje(ax[1], liu_shen, "prosjecni_trosak", "referentni_trosak")
ax[1].set_title("Prosjecni trosak")
ax[1].set_ylabel("Ukupni trosak")
fig.suptitle("Poredjenje troskova - Liu-Shen")

plt.tight_layout()
plt.savefig("rezultati/benchmark_liu_shen_troskovi.png", dpi=300)
plt.close()


#CETVRTI GRAFIK-procentualna odstupanja od literature
fig, ax = plt.subplots(1, 3, figsize=(18, 5))

#odstupanje broja vozila
poredjenje(ax[0], solomon, "odstupanje_vozila")
ax[0].set_title("Odstupanje broja vozila")
ax[0].set_ylabel("Odstupanje (%)")

#odstupanje udaljenosti kada je broj vozila jednak referenci
poredjenje(ax[1], ["C201"], "odstupanje_udaljenosti")
ax[1].set_title("Odstupanje udaljenosti - C201")
ax[1].set_ylabel("Odstupanje (%)")

#odstupanje troska
poredjenje(ax[2], liu_shen, "odstupanje_troska")
ax[2].set_title("Odstupanje ukupnog troska")
ax[2].set_ylabel("Odstupanje (%)")
fig.suptitle("Odstupanja od referentnih benchmark rjesenja")

plt.tight_layout()
plt.savefig("rezultati/benchmark_odstupanja.png", dpi=300)
plt.close()


#PETI GRAFIK-prosjecno vrijeme izvrsavanja
fig, ax = plt.subplots(figsize=(10, 5))
poredjenje(ax, sve_instance, "prosjecno_vrijeme")
ax.set_title("Prosjecno vrijeme izvrsavanja - benchmark instance")
ax.set_ylabel("Vrijeme (s)")

plt.tight_layout()
plt.savefig("rezultati/benchmark_vrijeme.png", dpi=300)
plt.close()


print("Svi benchmark grafikoni uspjesno kreirani.")