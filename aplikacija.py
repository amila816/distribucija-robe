import streamlit as st
from instance import ucitaj_instancu
from benchmark_instance import ucitaj_benchmark
from model import ukupni_trosak, dopustivo_rjesenje, raspored_dostave
import random, csv, time, requests
from tabu import tabu_search
from simulirano_taljenje import simulirano_taljenje
from model import duzina_rute
from mapa import prikazi_mapu, prikazi_benchmark_rute, mapa_za_odabir
from streamlit_folium import st_folium
import matplotlib.pyplot as plt
from nova_instanca import generisi_novu_instancu
import pandas as pd
from nova_instanca import izmijeni_instancu



#pretvaranje minuta u format sati i minute
def formatiraj_vrijeme(vrijeme):
    minute = round(vrijeme)
    sati = minute // 60
    ostatak = minute % 60

    return f"{sati:02d}:{ostatak:02d}"


#osnovne postavke aplikacije
st.set_page_config(page_title="Distribucija robe po BiH", layout="wide", initial_sidebar_state="expanded")
#naslov
st.title("Optimizacija distribucije robe po BiH")
#odabir instance
with st.sidebar:
    st.header("Postavke")

    #odabir instance
    vrsta_instance = st.selectbox("Odaberite instancu:", ["Mala instanca", "Velika instanca", "Benchmark instanca", "Nova instanca"])

    #odabit algoritma
    algoritam = st.selectbox("Odaberite algoritam:", ["Tabu search", "Simulirano taljenje", "Oba algoritma"])

    #odabir konkretne benchmark instance
    if(vrsta_instance == "Benchmark instanca"):
        naziv_benchmarka = st.selectbox("Odaberite benchmark instancu:", ["C101", "C201", "R101", "RC202", "R101A", "C201A"])


    #parametri algoritama
    st.divider()
    st.subheader("Parametri optimizacije")

    #zajednicki parametri
    budzet_evaluacija = st.number_input("Budzet evaluacija:", min_value=2, max_value=50000, value=2001, step=1)
    seed = st.number_input("Seed:", min_value=0, value=42, step=1)

    #parametri tabu search algoritma
    if(algoritam == "Tabu search" or algoritam == "Oba algoritma"):
        with st.expander("Parametri - Tabu Search"):
            max_iteracija_ts = st.number_input("Maksimalan broj iteracija TS:", min_value=1, value=200, step=1)
            broj_susjeda = st.number_input("Broj susjeda:", min_value=1, value=30, step=1)
            tabu_trajanje = st.number_input("Tabu trajanje:", min_value=1, value=10, step=1)

    #parametri simuliranog taljenja
    if(algoritam == "Simulirano taljenje" or algoritam == "Oba algoritma"):
        with st.expander("Parametri - Simulirano taljenje"):
            max_iteracija_sa = st.number_input("Maksimalan broj iteracija SA:", min_value=1, value=2000, step=1)
            pocetna_temperatura = st.number_input("Pocetna temperatura:", min_value=0.1, value=100.0)
            faktor_hladjenja = st.number_input("Faktor hladjenja:", min_value=0.001, max_value=0.9999, value=0.997, step=0.0001, format="%.4f")
            min_temperatura = st.number_input("Minimalna temperatura:", min_value=0.001, value=0.1, format="%.3f")

#cuvanje trenutno odabranih parametara
parametri = [algoritam, seed, budzet_evaluacija]
if(algoritam == "Tabu search" or algoritam == "Oba algoritma"):
    parametri.extend([max_iteracija_ts, broj_susjeda, tabu_trajanje])
if(algoritam == "Simulirano taljenje" or algoritam == "Oba algoritma"):
    parametri.extend([max_iteracija_sa, pocetna_temperatura, faktor_hladjenja, min_temperatura])

#kreiranje nove instance
if(vrsta_instance == "Nova instanca"):
    st.header("Kreiranje nove instance")
    nacin_odabira = st.radio("Nacin odabira lokacija:", ["Rucni odabir na mapi", "Nasumicni odabir"])
    #lista odabranih lokacija
    if("nove_lokacije" not in st.session_state):
        st.session_state["nove_lokacije"] = []
    #brisanje odabranih lokacija
    if st.button("Obrisi sve lokacije"):
        st.session_state["nove_lokacije"] = []

    #RUCNI ODABIR
    if(nacin_odabira == "Rucni odabir na mapi"):
        st.info("Prva lokacija predstavlja distributivni centar. Ostale lokacije predstavljaju markete.")
        mapa = mapa_za_odabir(st.session_state["nove_lokacije"])
        rezultat_mape = st_folium(mapa, height=500, use_container_width=True, returned_objects=["last_clicked"], key="odabir_lokacija")
        #provjera da li je korisnik kliknuo na mapu
        if(rezultat_mape.get("last_clicked") is not None):
            lat = round(rezultat_mape["last_clicked"]["lat"], 6)
            lng = round(rezultat_mape["last_clicked"]["lng"], 6)
            st.write("Odabrane koordinate:", lat, lng)
            if st.button("Dodaj lokaciju"):
                lokacije = st.session_state["nove_lokacije"]
                if(len(lokacije) >= 31):
                    st.warning("Maksimalno je dozvoljeno 30 marketa.")
                elif not (42.5 <= lat <= 45.3 and 15.7 <= lng <= 19.7):
                    st.error("Lokacija je izvan predvidjenog podrucja.")
                else:
                    postoji = False
                    for lokacija in lokacije:
                        if(lokacija["lat"] == lat and lokacija["lng"] == lng):
                            postoji = True
                            break

                    if(postoji):
                        st.warning("Lokacija je vec odabrana.")
                    else:
                        nova_lokacija = {
                            "ID": len(lokacije),
                            "GRAD": "Rucni odabir",
                            "ADRESA": "Lokacija odabrana na mapi",
                            "lat": lat,
                            "lng": lng
                        }
                        lokacije.append(nova_lokacija)
                        st.rerun()


    #NASUMICNI ODABIR
    elif(nacin_odabira == "Nasumicni odabir"):
        dostupne_lokacije = []
        with open("podaci/lokacije_velika.csv", "r", encoding="utf-8-sig") as fajl:
            citac = csv.DictReader(fajl)
            for lokacija in citac:
                lokacija["ID"] = int(lokacija["ID"])
                lokacija["lat"] = float(lokacija["lat"])
                lokacija["lng"] = float(lokacija["lng"])
                dostupne_lokacije.append(lokacija)

        #izdvajanje gradova
        gradovi = []
        for lokacija in dostupne_lokacije[1:]:
            if(lokacija["GRAD"] not in gradovi):
                gradovi.append(lokacija["GRAD"])
        gradovi.sort()
        podrucje = st.selectbox("Odaberite podrucje:", ["Cijela BiH"] + gradovi)
        kandidati = []
        for lokacija in dostupne_lokacije[1:]:
            if(podrucje == "Cijela BiH" or lokacija["GRAD"] == podrucje):
                kandidati.append(lokacija)

        maksimalan_broj = min(30, len(kandidati))
        broj_marketa = st.number_input("Broj marketa:", min_value=1, max_value=maksimalan_broj, value=min(10, maksimalan_broj), step=1)
        if st.button("Generisi lokacije"):
            generator = random.Random(seed)
            odabrani_marketi = generator.sample(kandidati, broj_marketa)
            nove_lokacije = [dostupne_lokacije[0].copy()]
            for market in odabrani_marketi:
                nova_lokacija = market.copy()
                nova_lokacija["ID"] = len(nove_lokacije)
                nove_lokacije.append(nova_lokacija)
            st.session_state["nove_lokacije"] = nove_lokacije

        if(len(st.session_state["nove_lokacije"]) > 0):
            mapa = mapa_za_odabir(st.session_state["nove_lokacije"])
            st_folium(mapa, height=500, use_container_width=True, returned_objects=[], key="nasumicna_mapa")

    #prikaz odabranih lokacija
    if(len(st.session_state["nove_lokacije"]) > 0):
        st.write("Broj odabranih marketa:", len(st.session_state["nove_lokacije"]) - 1)
        st.dataframe(st.session_state["nove_lokacije"])





#naziv trenutno odabrane instance
naziv_instance = vrsta_instance
if(vrsta_instance == "Benchmark instanca"):
    naziv_instance = naziv_benchmarka


#dugmad za ucitavanje i generisanje instance
ucitaj = st.button("Ucitaj instancu")
ucitaj_i_pokreni = False

if(vrsta_instance == "Nova instanca"):
    ucitaj_i_pokreni = st.button("Generisi instancu i pokreni optimizaciju", type="primary")

if(ucitaj or ucitaj_i_pokreni):
    if(vrsta_instance == "Mala instanca"):
        podaci = ucitaj_instancu("mala")
    elif(vrsta_instance == "Velika instanca"):
        podaci = ucitaj_instancu("velika")
    elif(vrsta_instance == "Benchmark instanca"):
        podaci = ucitaj_benchmark(naziv_benchmarka)
    elif(vrsta_instance == "Nova instanca"):
        if(len(st.session_state["nove_lokacije"]) < 2):
            st.error("Odaberite distributivni centar i najmanje jedan market.")
            st.stop()
        try:
            with st.spinner("Generisanje nove instance i matrica..."):
                podaci = generisi_novu_instancu(st.session_state["nove_lokacije"], seed)
        except (ValueError, requests.RequestException) as greska:
            st.error(f"Nije uspjesno kreirana nova instanca: {greska}")
            st.stop()

    #cuvanje podataka
    st.session_state["podaci"] = podaci
    st.session_state["ucitana_instanca"] = naziv_instance
    st.session_state["rezultati"] = []


#provjera da li je odabrana instanca ucitana
if(st.session_state.get("ucitana_instanca") == naziv_instance and (vrsta_instance != "Nova instanca" or st.session_state["podaci"][0] == st.session_state["nove_lokacije"])):
    podaci = st.session_state["podaci"]

    #izdvajanje podataka instance
    lokacije, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje, pocetno_rjesenje = podaci
    st.success("Instanca uspjesno ucitana!")
    st.subheader("Podaci o instanci")

    kolona1, kolona2, kolona3, kolona4 = st.columns(4)

    kolona1.metric("Broj marketa", len(marketi))
    kolona2.metric("Broj tipova vozila", len(flota))
    kolona3.metric("Raspoloziva vozila", sum(vozilo["broj"] for vozilo in flota))
    kolona4.metric("Pocetni broj vozila", len(pocetno_rjesenje))

    #dataframe- fja koja prikazuje podatke u tabeli
    with st.expander("Raspoloziva flota"):
        st.dataframe(flota)

    with st.expander("Podaci o marketima"):
        st.dataframe(marketi)


        #uredjivanje podataka nove instance
    if(vrsta_instance == "Nova instanca"):
        with st.expander("Uredi podatke instance"):
            st.write("Izmijenite zeljene podatke i sacuvajte promjene prije pokretanja optimizacije.")
            #priprema podataka za uredjivanje
            tabela_marketa = pd.DataFrame(marketi)
            tabela_flote = pd.DataFrame(flota)
            #pretvaranje liste dozvoljenih vozila u tekst
            tabela_marketa["dozvoljena_vozila"] = tabela_marketa["dozvoljena_vozila"].apply(lambda lista: ", ".join(str(tip) for tip in lista))

            with st.form("uredjivanje_instance"):
                st.subheader("Radno vrijeme distributivnog centra")
                novo_otvaranje = st.number_input("Vrijeme otvaranja DC-a (minute):", min_value=0, max_value=1439, value=dc_otvaranje)
                novo_zatvaranje = st.number_input("Vrijeme zatvaranja DC-a (minute):", min_value=1, max_value=1440, value=dc_zatvaranje)
                st.subheader("Podaci o marketima")
                izmijenjeni_marketi = st.data_editor(tabela_marketa, disabled=["id"], num_rows="fixed")
                st.caption("Dozvoljena vozila unesite kao 1, 2, 3 ili odgovarajucu kombinaciju.")
                st.subheader("Podaci o floti")

                izmijenjena_flota = st.data_editor(tabela_flote, disabled=["tip", "naziv"], num_rows="fixed")
                sacuvaj = st.form_submit_button("Sacuvaj izmjene")

            if(sacuvaj):
                try:
                    #pretvaranje tabela nazad u liste rjecnika
                    novi_marketi = izmijenjeni_marketi.to_dict("records")
                    nova_flota = izmijenjena_flota.to_dict("records")
                    #pretvaranje teksta nazad u listu dozvoljenih vozila
                    for market in novi_marketi:
                        tekst = market["dozvoljena_vozila"]
                        market["dozvoljena_vozila"] = [int(tip.strip()) for tip in tekst.split(",") if tip.strip()]
                    #provjera i generisanje novog pocetnog rjesenja
                    novi_podaci = izmijeni_instancu(lokacije, novi_marketi, nova_flota, matrica_udaljenosti, matrica_vremena, novo_otvaranje, novo_zatvaranje)
                    st.session_state["podaci"] = novi_podaci
                    #uklanjanje starih rezultata optimizacije
                    st.session_state["rezultati"] = []
                    st.rerun()
                except (ValueError, TypeError, AttributeError, OverflowError) as greska:
                    st.error(f"Izmjene nisu prihvacene: {greska}")
                    st.stop()




    #uklanjanje rezultata ako su parametri promijenjeni
    if(len(st.session_state["rezultati"]) > 0 and st.session_state.get("parametri_rezultata") != parametri):
        st.session_state["rezultati"] = []
        st.info("Parametri su promijenjeni. Ponovo pokrenite optimizaciju.")




    #pokretanje optimizacije
    if st.button("Pokreni optimizaciju", type="primary") or ucitaj_i_pokreni:
        #provjera temperature
        if(algoritam == "Simulirano taljenje" or algoritam == "Oba algoritma"):
            if(pocetna_temperatura <= min_temperatura):
                st.error("Pocetna temperatura mora biti veca od minimalne temperature.")
                st.stop()

        rezultati = []
        #TABU SEARCH
        if(algoritam == "Tabu search" or algoritam == "Oba algoritma"):
            random.seed(seed)
            pocetak = time.perf_counter()
            najbolje, najbolji_trosak, historija_trenutnog, historija_najboljeg, broj_evaluacija = tabu_search(pocetno_rjesenje, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje, max_iteracija=max_iteracija_ts, broj_susjeda=broj_susjeda, tabu_trajanje=tabu_trajanje, max_evaluacija=budzet_evaluacija)
            vrijeme = time.perf_counter() - pocetak

            rezultati.append({
                "algoritam": "Tabu search",
                "rjesenje": najbolje,
                "trosak": najbolji_trosak,
                "vrijeme": vrijeme,
                "broj_evaluacija": broj_evaluacija,
                "historija_trenutnog": historija_trenutnog,
                "historija_najboljeg": historija_najboljeg
            })

        #SIMULIRANO TALJENJE
        if(algoritam == "Simulirano taljenje" or algoritam == "Oba algoritma"):
            random.seed(seed)
            pocetak = time.perf_counter()
            najbolje, najbolji_trosak, historija_trenutnog, historija_najboljeg, historija_temperature, broj_evaluacija = simulirano_taljenje(pocetno_rjesenje, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje, max_iteracija=max_iteracija_sa, pocetna_temperatura=pocetna_temperatura, faktor_hladjenja=faktor_hladjenja, min_temperatura=min_temperatura, max_evaluacija=budzet_evaluacija)
            vrijeme = time.perf_counter() - pocetak

            rezultati.append({
                "algoritam": "Simulirano taljenje",
                "rjesenje": najbolje,
                "trosak": najbolji_trosak,
                "vrijeme": vrijeme,
                "broj_evaluacija": broj_evaluacija,
                "historija_trenutnog": historija_trenutnog,
                "historija_najboljeg": historija_najboljeg
            })

        st.session_state["rezultati"] = rezultati
        st.session_state["parametri_rezultata"] = parametri.copy()






    #odredjivanje vrste funkcije cilja
    solomon = naziv_instance in ["C101", "C201", "R101", "RC202"]
    #odredjivanje mjernih jedinica
    if(vrsta_instance == "Benchmark instanca"):
        jedinica_troska = "jedinica troska"
        jedinica_udaljenosti = "jedinica udaljenosti"
    else:
        jedinica_troska = "KM"
        jedinica_udaljenosti = "km"
    pocetni_trosak = ukupni_trosak(pocetno_rjesenje, flota, matrica_udaljenosti)

    #poredjenje rezultata algoritama
    if(len(st.session_state["rezultati"]) == 2):
        st.header("Poredjenje algoritama")
        kolone = st.columns(2)
        for i in range(2):
            rezultat = st.session_state["rezultati"][i]
            with kolone[i]:
                st.subheader(rezultat["algoritam"])
                udaljenost = 0
                for vozilo in rezultat["rjesenje"]:
                    udaljenost += duzina_rute(vozilo["ruta"], matrica_udaljenosti)

                if not solomon:
                    usteda = pocetni_trosak - rezultat["trosak"]
                    poboljsanje = usteda / pocetni_trosak * 100 if pocetni_trosak > 0 else 0

                    st.metric("Ukupni trosak", f"{rezultat['trosak']:.2f} {jedinica_troska}")
                    st.metric("Usteda", f"{usteda:.2f} {jedinica_troska}")
                    st.metric("Poboljsanje", f"{poboljsanje:.2f}%")

                st.metric("Broj vozila", len(rezultat["rjesenje"]))
                st.metric("Ukupna udaljenost", f"{udaljenost:.2f} {jedinica_udaljenosti}")
                st.metric("Vrijeme izvrsavanja", f"{rezultat['vrijeme']:.4f} s")
                st.metric("Broj evaluacija", rezultat["broj_evaluacija"])


        #odredjivanje boljeg algoritma prema funkciji cilja
        prvi = st.session_state["rezultati"][0]
        drugi = st.session_state["rezultati"][1]
        if(abs(prvi["trosak"] - drugi["trosak"]) < 0.000001):
            st.info("Oba algoritma pronasla su jednako kvalitetno rjesenje.")
        elif(prvi["trosak"] < drugi["trosak"]):
            st.success(f"Bolje rjesenje pronasao je {prvi['algoritam']}.")
        else:
            st.success(f"Bolje rjesenje pronasao je {drugi['algoritam']}.")










    #prikaz rezultata optimizacije
    if(len(st.session_state["rezultati"]) > 0):
        st.header("Detaljni rezultati")

        nazivi_kartica = []

        for rezultat in st.session_state["rezultati"]:
            nazivi_kartica.append(rezultat["algoritam"])

        kartice = st.tabs(nazivi_kartica)

    for i in range(len(st.session_state["rezultati"])):
        rezultat = st.session_state["rezultati"][i]

        with kartice[i]:
            rjesenje = rezultat["rjesenje"]

            #racunanje ukupne udaljenosti
            ukupna_udaljenost = 0

            for vozilo in rjesenje:
                ukupna_udaljenost += duzina_rute(vozilo["ruta"], matrica_udaljenosti)


            #prikaz troskova i poboljsanja
            if not solomon:
                usteda = pocetni_trosak - rezultat["trosak"]
                poboljsanje = usteda / pocetni_trosak * 100 if pocetni_trosak > 0 else 0

                kolona1, kolona2, kolona3, kolona4 = st.columns(4)

                kolona1.metric("Pocetni trosak", f"{pocetni_trosak:.2f} {jedinica_troska}")
                kolona2.metric("Najbolji trosak", f"{rezultat['trosak']:.2f} {jedinica_troska}")
                kolona3.metric("Usteda", f"{usteda:.2f} {jedinica_troska}")
                kolona4.metric("Poboljsanje", f"{poboljsanje:.2f}%")

            else:
                st.caption("Funkcija cilja: prvenstveno minimizacija broja vozila, zatim ukupne udaljenosti.")


            #prikaz ostalih rezultata
            kolona1, kolona2, kolona3, kolona4 = st.columns(4)

            kolona1.metric("Broj vozila", len(rjesenje))
            kolona2.metric("Ukupna udaljenost", f"{ukupna_udaljenost:.2f} {jedinica_udaljenosti}")
            kolona3.metric("Vrijeme izvrsavanja", f"{rezultat['vrijeme']:.4f} s")
            kolona4.metric("Broj evaluacija", rezultat["broj_evaluacija"])


            #provjera dopustivosti
            if(dopustivo_rjesenje(rjesenje, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje)):
                st.success("Rjesenje je dopustivo.")
            else:
                st.error("Rjesenje nije dopustivo.")


            #broj koristenih vozila po tipu
            broj_po_tipu = []

            for tip_vozila in flota:
                broj = 0

                for vozilo in rjesenje:
                    if(vozilo["tip"] == tip_vozila["tip"]):
                        broj += 1

                broj_po_tipu.append({
                    "Tip vozila": tip_vozila["naziv"],
                    "Koristeno": broj,
                    "Raspolozivo": tip_vozila["broj"]
                })


            with st.expander("Koristena vozila"):
                st.dataframe(broj_po_tipu, hide_index=True)

            with st.expander("Rute vozila"):
                st.dataframe(rjesenje, hide_index=True)

            #prikaz rasporeda dostave
            raspored, pregled_vozila, prekrsaji = raspored_dostave(rjesenje, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje)
            #formatiranje vremena za geografske instance
            if(vrsta_instance != "Benchmark instanca"):
                for dostava in raspored:
                    dostava["Prozor od"] = formatiraj_vrijeme(dostava["Prozor od"])
                    dostava["Prozor do"] = formatiraj_vrijeme(dostava["Prozor do"])
                    dostava["Dolazak"] = formatiraj_vrijeme(dostava["Dolazak"])
                    dostava["Pocetak istovara"] = formatiraj_vrijeme(dostava["Pocetak istovara"])
                    dostava["Kraj istovara"] = formatiraj_vrijeme(dostava["Kraj istovara"])

                for vozilo in pregled_vozila:
                    vozilo["Polazak"] = formatiraj_vrijeme(vozilo["Polazak"])
                    vozilo["Povratak"] = formatiraj_vrijeme(vozilo["Povratak"])
            with st.expander("Raspored dostave"):
                st.dataframe(raspored)
            with st.expander("Pregled vozila"):
                st.dataframe(pregled_vozila)
            with st.expander("Provjera ogranicenja"):
                if(len(prekrsaji) == 0):
                    st.success("Sva ogranicenja su zadovoljena.")
                else:
                    for prekrsaj in prekrsaji:
                        st.error(prekrsaj)










            #grafik konvergencije algoritma
            st.subheader("Tok optimizacije")
            historija = {
                "Trenutno rjesenje": rezultat["historija_trenutnog"],
                "Najbolje pronadjeno rjesenje": rezultat["historija_najboljeg"]
            }
            st.line_chart(pd.DataFrame(historija), y=["Trenutno rjesenje", "Najbolje pronadjeno rjesenje"], color=["#B46A72", "#2D3A47"])
            st.caption("Horizontalna osa predstavlja iteracije, a vertikalna vrijednost funkcije cilja.")


            #MAPA!!!
            st.subheader("Vizualizacija ruta")
            if(vrsta_instance == "Benchmark instanca"):
                fig = prikazi_benchmark_rute(lokacije, rjesenje)
                st.pyplot(fig, width="content")
                plt.close(fig)
            else:
                opcije = ["Sve rute"]
                for vozilo in rjesenje:
                    opcije.append(vozilo["id"])

                odabrano_vozilo = st.selectbox("Odaberite vozilo:", opcije, key=f"vozilo_{naziv_instance}_{rezultat['algoritam']}")
                if(odabrano_vozilo == "Sve rute"):
                    st.caption("Shematski prikaz ruta - linije povezuju lokacije i ne predstavljaju cestovne putanje.")
                mapa = prikazi_mapu(lokacije, rjesenje, odabrano_vozilo)
                st_folium(mapa, height=550, use_container_width=True, returned_objects=[], key=f"mapa_{naziv_instance}_{rezultat['algoritam']}")
