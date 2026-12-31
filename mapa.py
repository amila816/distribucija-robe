import folium, colorsys
import requests
import streamlit as st
import matplotlib.pyplot as plt


#generisanje razlicitih boja za vozila
def generisi_boje(broj_vozila):
    boje = []
    for i in range(broj_vozila):
        nijansa = (i * 0.61803398875) % 1
        r, g, b = colorsys.hsv_to_rgb(nijansa, 0.85, 0.80)
        boja = "#{:02x}{:02x}{:02x}".format(int(r * 255), int(g * 255), int(b * 255))
        boje.append(boja)

    return boje


#dobijanje cestovne putanje pomocu OSRMa
@st.cache_data(ttl=3600)
def cestovna_putanja(koordinate):
    url = f"https://router.project-osrm.org/route/v1/driving/{koordinate}?overview=full&geometries=geojson"
    response = requests.get(url, timeout=30)
    response.raise_for_status()

    podaci = response.json()
    if(podaci["code"] != "Ok"):
        raise ValueError("Cestovna ruta nije dostupna.")

    tacke = podaci["routes"][0]["geometry"]["coordinates"]
    putanja = []
    for tacka in tacke:
        putanja.append([tacka[1], tacka[0]])

    return putanja

#prikaz geografskih ruta
def prikazi_mapu(lokacije, rjesenje, odabrano_vozilo="Sve rute"):
    #koordinate distributivnog centra
    dc = lokacije[0]
    #kreiranje mape
    mapa = folium.Map(location=[dc["lat"], dc["lng"]], zoom_start=7)
    #boje za prikaz ruta
    boje = generisi_boje(len(rjesenje))
    #oznaka distributivnog centra
    folium.Marker(location=[dc["lat"], dc["lng"]], popup="Distributivni centar", icon=folium.Icon(color="black", icon="home")).add_to(mapa)
    granice = [[dc["lat"], dc["lng"]]]

    #prolazak kroz sva vozila
    for i in range(len(rjesenje)):
        vozilo = rjesenje[i]
        #ako korisnik zeli vidjeti samo jedno vozilo
        if(odabrano_vozilo != "Sve rute" and vozilo["id"] != odabrano_vozilo):
            continue

        boja = boje[i]
        tacke_rute = []
        koordinate = ""
        #prolazak kroz lokacije jedne rute
        for id_lokacije in vozilo["ruta"]:
            lokacija = lokacije[id_lokacije]
            tacke_rute.append([lokacija["lat"], lokacija["lng"]])
            granice.append([lokacija["lat"], lokacija["lng"]])
            koordinate += str(lokacija["lng"]) + "," + str(lokacija["lat"]) + ";"

            #oznacavanje marketa
            if(id_lokacije != 0):
                opis = f"Market {id_lokacije} - {lokacija['GRAD']} - {vozilo['id']}"
                folium.CircleMarker(location=[lokacija["lat"], lokacija["lng"]], radius=5, color=boja, fill=True, fill_opacity=0.8, popup=opis).add_to(mapa)

        #uklanjanje posljednjeg znaka ;
        koordinate = koordinate[:-1]
        #detaljna cestovna ruta pojedinacnog vozila
        if(odabrano_vozilo != "Sve rute"):
            try:
                tacke_rute = cestovna_putanja(koordinate)
            except (requests.RequestException, ValueError, KeyError, IndexError):
                st.warning("Cestovna putanja nije dostupna. Prikazana je shematska ruta.")

        #crtanje linije rute
        folium.PolyLine(tacke_rute, color=boja, weight=4, opacity=0.8, tooltip=f"Vozilo {vozilo['id']}").add_to(mapa)
    #prilagodjavanje velicine prikaza
    mapa.fit_bounds(granice)

    return mapa

#vizualizacija benchmark ruta u ravni
def prikazi_benchmark_rute(lokacije, rjesenje):
    fig, ax = plt.subplots(figsize=(6, 4))
    boje = generisi_boje(len(rjesenje))

    #crtanje ruta vozila
    for i in range(len(rjesenje)):
        vozilo = rjesenje[i]
        x = []
        y = []
        for id_lokacije in vozilo["ruta"]:
            x.append(lokacije[id_lokacije]["x"])
            y.append(lokacije[id_lokacije]["y"])
        ax.plot(x, y, marker="o", markersize=3, color=boje[i], label=vozilo["id"])

    #oznacavanje distributivnog centra
    ax.scatter(lokacije[0]["x"], lokacije[0]["y"], color="black", marker="s", s=100, label="DC")
    ax.set_title("Prikaz benchmark ruta")
    ax.set_xlabel("X koordinata")
    ax.set_ylabel("Y koordinata")
    ax.set_aspect("equal")
    ax.grid(alpha=0.3)
    ax.legend(fontsize=7)

    return fig




#mapa za odabir lokacija nove instance
def mapa_za_odabir(lokacije):
    mapa = folium.Map(location=[44.0, 17.9], zoom_start=7)
    for lokacija in lokacije:
        if(lokacija["ID"] == 0):
            folium.Marker(location=[lokacija["lat"], lokacija["lng"]], popup="Distributivni centar", icon=folium.Icon(color="black", icon="home")).add_to(mapa)
        else:
            folium.Marker(location=[lokacija["lat"], lokacija["lng"]], popup=f"Market {lokacija['ID']}", icon=folium.Icon(color="blue")).add_to(mapa)

    return mapa