#rjesenje predstavljamo kao listu rjecnika, svaki rjecnik predstavlja jedno koristreno vozilo i njegovu rutu


#funckija za racunanje duzine rute
def duzina_rute(ruta, matrica_udaljenosti):
    ukupna_udaljenost = 0

    for i in range(len(ruta) - 1):
        ukupna_udaljenost += matrica_udaljenosti[ruta[i]][ruta[i+1]]

    return ukupna_udaljenost


#funkija za racunanje troska pojedinacne rute
#racunamo formulom C = F + c *  L
#F - fiksni trosak vozila
#c - trosak vozila po kilometru
#L - ukupna cestovna udaljenost koju vozilo predje na svojoj ruti
def trosak_rute(ruta, tip_vozila, flota, matrica_udaljenosti):
    L = duzina_rute(ruta, matrica_udaljenosti)

    for vozilo in flota:
        if (vozilo["tip"] == tip_vozila):
            return (vozilo["fiksni_trosak"] + (vozilo["trosak_po_km"] * L))

    raise ValueError("nepostojeci tip vozila.")


#funkcija ukupnog troska rjesenja - prolazimo kroz svaki rjecnk u listi, racunamo trosak njegovog vozila i dodamo ukupnom trosku
def ukupni_trosak(rjesenje, flota, matrica_udaljenosti):
    trosak = 0

    for vozilo in rjesenje:
        trosak += trosak_rute(vozilo["ruta"], vozilo["tip"], flota, matrica_udaljenosti)

    return trosak


#jel ruta dopustiva
def dopustiva_ruta(vozilo, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje):
    ruta = vozilo["ruta"]
    polazak = vozilo["polazak"]
    tip_vozila = vozilo["tip"]

    #provjera minimalne duzine rute
    if(len(ruta) < 3):
        return False
    #provjera pocetka/kraja rute
    if(ruta[0] != 0 or ruta[-1] != 0):
        return False
    #provjera da se dc ne pojavljuje izmedju marketa
    if(0 in ruta[1:-1]):
        return False
    #provjera vremena polaska
    if (polazak < dc_otvaranje or polazak > dc_zatvaranje):
        return False
    
    #pronalazak odgovarajuceg tipa vozila
    #kad pronadjemo, cuvamo citav rjecnik
    podaci_vozila = None
    for v in flota:
        if(v["tip"] == tip_vozila):
            #----------------------------------------------------------BITNO LOL - ovdje se stvara referenca na postojeci rjecnik, ali nam to nije problem jer cemo samo citait podatke, necemo nista mijenjati
            podaci_vozila = v
            break
    if(podaci_vozila is None):
        return False

    #provjera marketa, pristupa i kapaciteta
    ukupan_teret = 0
    for id_marketa in ruta[1:-1]:
        podaci_marketa = None
        for market in marketi:
            if(market["id"] == id_marketa):
                podaci_marketa = market
                break
        #provjera postojanja marketa
        if (podaci_marketa is None):
            return False
        #provjera pristupa vozila
        if (tip_vozila not in podaci_marketa["dozvoljena_vozila"]):
            return False 
        #dodavanje kolicine robe-racunanje ukupnog tereta
        ukupan_teret += podaci_marketa["kolicina"]

    #provjera ukupnog kapaciteta vozila
    if (ukupan_teret > podaci_vozila["kapacitet"]):
        return False

#simuliracemo kretanje vozila kroz rutu
    trenutno_vrijeme = polazak

    for i in range(len(ruta) - 1):
        prethodna_lokacija = ruta[i]
        sljedeca_lokacija = ruta[i+1]
        trenutno_vrijeme += matrica_vremena[prethodna_lokacija][sljedeca_lokacija]

        #provjera povratka u dc
        if (sljedeca_lokacija == 0):
            if(trenutno_vrijeme > dc_zatvaranje):
                return False
        else:
            #pronalazak podataka o marketu
            podaci_marketa = None
            for market in marketi:
                if (market["id"] == sljedeca_lokacija):
                    podaci_marketa = market
                    break
            if (podaci_marketa is None):
                return False

            #cekanje ako je vozilo stilo prerano
            if (trenutno_vrijeme < podaci_marketa["prozor_od"]):
                trenutno_vrijeme = podaci_marketa["prozor_od"]
            #provjera vremenskog prozora
            if (trenutno_vrijeme > podaci_marketa["prozor_do"]):
                return False
            #dodavanje vremena istovara
            trenutno_vrijeme += podaci_marketa["istovar"]

    
    return True



# Provjera dopustivosti kompletnog rjesenja
def dopustivo_rjesenje(rjesenje, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje):
    posjeceni_marketi = []
    koristena_vozila = []

    # Provjera pojedinacnih ruta i evidentiranje marketa i vozila
    for vozilo in rjesenje:
        if not dopustiva_ruta(vozilo, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje):
            return False
        #----------------------------------------------------------------------------------BITNO AGAIN-koristimo extend. razlika izmedju append i extend je da ako append proslijedimo listu, dodaje se lista u listu, npr [1,2,[3,4]], a extend doda sve brojeve pojedinacno, tako da nema liste u listi
        posjeceni_marketi.extend(vozilo["ruta"][1:-1])
        koristena_vozila.append(vozilo["id"])
    # Provjera da nijedan market nije posjecen vise puta
    if len(posjeceni_marketi) != len(set(posjeceni_marketi)):
        return False
    
    # Provjera da su svi marketi posjeceni
    svi_marketi = []
    for market in marketi:
        svi_marketi.append(market["id"])

    if set(posjeceni_marketi) != set(svi_marketi):
        return False

    # Provjera jedinstvenosti ID-jeva koristenih vozila
    if len(koristena_vozila) != len(set(koristena_vozila)):
        return False

    # Provjera raspolozivog broja vozila svakog tipa
    for tip in flota:
        broj_koristenih = 0
        for vozilo in rjesenje:
            if vozilo["tip"] == tip["tip"]:
                broj_koristenih += 1

        if broj_koristenih > tip["broj"]:
            return False


    # Sva ogranicenja su zadovoljena
    return True



#vracamo 3 liste koje sadrze detalje informacije o svakoj pojedinacnoj dostavi
#te ukupan teret, kapacitet, povratak, polazak vozila i sl
#generisanje rasporeda dostave i detaljna provjera ogranicenja
#treba za aplikaciju da se prikaze ruta fino
def raspored_dostave(rjesenje, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje):
    raspored = []
    pregled_vozila = []
    prekrsaji = []
    posjeceni = []
    koristeni_id = []
    broj_koristenih = {}

    for tip_vozila in flota:
        broj_koristenih[tip_vozila["tip"]] = 0

    for vozilo in rjesenje:
        ruta = vozilo["ruta"]
        tip = vozilo["tip"]
        id_vozila = vozilo["id"]
        trenutno_vrijeme = vozilo["polazak"]
        ukupan_teret = 0

        #provjera jedinstvenosti vozila
        if(id_vozila in koristeni_id):
            prekrsaji.append(f"Vozilo {id_vozila} koristi se vise puta.")
        koristeni_id.append(id_vozila)
        #provjera tipa vozila
        podaci_vozila = None
        for v in flota:
            if(v["tip"] == tip):
                podaci_vozila = v
                break

        if(podaci_vozila is None):
            prekrsaji.append(f"Vozilo {id_vozila} ima nepostojeci tip.")
            continue

        broj_koristenih[tip] += 1
        #provjera strukture rute
        if(len(ruta) < 3 or ruta[0] != 0 or ruta[-1] != 0 or 0 in ruta[1:-1]):
            prekrsaji.append(f"Vozilo {id_vozila} ima neispravnu rutu.")
            continue

        #provjera vremena polaska
        if not (dc_otvaranje <= trenutno_vrijeme <= dc_zatvaranje):
            prekrsaji.append(f"Vozilo {id_vozila} polazi izvan radnog vremena DC-a.")
        #simulacija kretanja vozila
        prethodna_lokacija = 0
        ispravna_ruta = True
        for id_marketa in ruta[1:-1]:
            podaci_marketa = None
            for market in marketi:
                if(market["id"] == id_marketa):
                    podaci_marketa = market
                    break
            if(podaci_marketa is None):
                prekrsaji.append(f"Market {id_marketa} ne postoji.")
                ispravna_ruta = False
                break

            posjeceni.append(id_marketa)
            #provjera pristupa vozila
            if(tip not in podaci_marketa["dozvoljena_vozila"]):
                prekrsaji.append(f"Vozilo {id_vozila} nema pristup marketu {id_marketa}.")

            #racunanje ukupnog tereta
            ukupan_teret += podaci_marketa["kolicina"]
            #racunanje vremena
            dolazak = trenutno_vrijeme + matrica_vremena[prethodna_lokacija][id_marketa]
            cekanje = max(0, podaci_marketa["prozor_od"] - dolazak)
            pocetak_istovara = dolazak + cekanje
            kraj_istovara = pocetak_istovara + podaci_marketa["istovar"]
            #provjera vremenskog prozora
            if(pocetak_istovara > podaci_marketa["prozor_do"]):
                prekrsaji.append(f"Vozilo {id_vozila} kasni u market {id_marketa}.")
            #cuvanje podataka o jednoj dostavi
            raspored.append({
                "Vozilo": id_vozila,
                "Market": id_marketa,
                "Kolicina": podaci_marketa["kolicina"],
                "Prozor od": podaci_marketa["prozor_od"],
                "Prozor do": podaci_marketa["prozor_do"],
                "Dolazak": round(dolazak, 2),
                "Cekanje": round(cekanje, 2),
                "Pocetak istovara": round(pocetak_istovara, 2),
                "Kraj istovara": round(kraj_istovara, 2)
            })
            trenutno_vrijeme = kraj_istovara
            prethodna_lokacija = id_marketa

        if not ispravna_ruta:
            continue
        #provjera kapaciteta
        if(ukupan_teret > podaci_vozila["kapacitet"]):
            prekrsaji.append(f"Vozilo {id_vozila} prekoracuje kapacitet.")
        #povratak u distributivni centar
        povratak = trenutno_vrijeme + matrica_vremena[prethodna_lokacija][0]
        if(povratak > dc_zatvaranje):
            prekrsaji.append(f"Vozilo {id_vozila} se prekasno vraca u DC.")

        #cuvanje podataka o vozilu
        pregled_vozila.append({
            "Vozilo": id_vozila,
            "Tip": tip,
            "Broj marketa": len(ruta) - 2,
            "Ukupan teret": ukupan_teret,
            "Kapacitet": podaci_vozila["kapacitet"],
            "Polazak": vozilo["polazak"],
            "Povratak": round(povratak, 2)
        })

    #provjera broja posjeta svakom marketu
    for market in marketi:
        broj_posjeta = posjeceni.count(market["id"])
        if(broj_posjeta != 1):
            prekrsaji.append(f"Market {market['id']} posjecen je {broj_posjeta} puta.")

    #provjera raspolozivosti vozila
    for vozilo in flota:
        if(broj_koristenih[vozilo["tip"]] > vozilo["broj"]):
            prekrsaji.append(f"Koristi se previse vozila tipa {vozilo['tip']}.")

    return raspored, pregled_vozila, prekrsaji