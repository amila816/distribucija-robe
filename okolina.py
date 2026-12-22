import copy
import random
from model import dopustivo_rjesenje


# Zamjena dva marketa
#rjesenje-lista rjecnika, svaki rjecnij je jedno koristeno vozilo i njegova ruta
def swap(rjesenje, indeks_rute1, indeks_marketa1, indeks_rute2, indeks_marketa2):
    # Provjera ispravnosti indeksa ruta
    if (indeks_rute1 < 0 or indeks_rute1 >= len(rjesenje) or indeks_rute2 < 0 or indeks_rute2 >= len(rjesenje)):
        return None


    # Kreiranje nezavisne kopije rjesenja koju cemo mijenjati da dobijemo susjedno rjesenje
    novo_rjesenje = copy.deepcopy(rjesenje)

#ruta1 i 2 su reference na liste ruta unutar kopiranog rjesenja. to nam i treba
#jer bas njih i zelimo mijenjati -------------------------------------------------------------------------------
    ruta1 = novo_rjesenje[indeks_rute1]["ruta"]
    ruta2 = novo_rjesenje[indeks_rute2]["ruta"]

    # Provjera ispravnosti indeksa marketa
    if(indeks_marketa1 < 1 or indeks_marketa1 >= len(ruta1) - 1 or indeks_marketa2 < 1 or indeks_marketa2 >= len(ruta2) - 1):
        return None

    # Provjera da nismo odabrali istu poziciju dvaput
    if(indeks_rute1 == indeks_rute2 and indeks_marketa1 == indeks_marketa2):
        return None 


    # Zamjena marketa
    temp = ruta1[indeks_marketa1]
    ruta1[indeks_marketa1] = ruta2[indeks_marketa2]
    ruta2[indeks_marketa2] = temp


    return novo_rjesenje

# Premjestanje marketa unutar iste ili izmedju razlicitih ruta
#pop() izbacuje elemente a insert()ih ubacuje
def relocate(rjesenje, izvorna, indeks_marketa, odredisna, pozicija):

    # Provjera indeksa ruta
    if (izvorna < 0 or izvorna >= len(rjesenje) or odredisna < 0 or odredisna >= len(rjesenje)):
        return None

    # Kreiranje nezavisne kopije
    novo_rjesenje = copy.deepcopy(rjesenje)

    ruta1 = novo_rjesenje[izvorna]["ruta"]
    ruta2 = novo_rjesenje[odredisna]["ruta"]

    # Provjera indeksa marketa
    if (indeks_marketa < 1 or indeks_marketa >= len(ruta1) - 1):
        return None

    # Provjera pozicije ubacivanja
    if (pozicija < 1 or pozicija >= len(ruta2)):
        return None

    # Premjestanje unutar iste rute
    if (izvorna == odredisna):
        # Provjera da ruta ne ostane nepromijenjena
        if (pozicija == indeks_marketa or pozicija == indeks_marketa + 1):
            return None
        # Korekcija pozicije nakon uklanjanja marketa
        if (pozicija > indeks_marketa):
            pozicija -= 1

    # Premjestanje marketa
    market = ruta1.pop(indeks_marketa)
    ruta2.insert(pozicija, market)

    # Uklanjanje prazne rute
    if (len(ruta1) == 2):
        novo_rjesenje.pop(izvorna)

    return novo_rjesenje


#obrni redoslijed jednog dijela rute
def obrni_redoslijed(rjesenje, indeks_rute, pocetak, kraj):
    #prvo provjera indeksa
    if (indeks_rute < 0 or indeks_rute >= len(rjesenje)):
        return None
    #pravimo nezavisnu kopiju
    novo_rjesenje = copy.deepcopy(rjesenje)

    ruta = novo_rjesenje[indeks_rute]["ruta"]

    #provjera indeksa, ne obrcemo zadnji element - dc
    if(pocetak < 1 or kraj >= len(ruta) - 1):
        return None

    #dio rute koji obrcemo mora imati bar 2 marketa
    if(pocetak >= kraj):
        return None
    #obrtanje
    ruta[pocetak:kraj+1] = ruta[pocetak:kraj+1][::-1]

    return novo_rjesenje


#promijeni tip vozila kojem je dodijeljena neka ruta
def promjena_vozila(rjesenje, indeks_rute, novi_tip, flota):
    #provjera indeksa rute ofc
    if(indeks_rute < 0 or indeks_rute >= len(rjesenje)):
        return None
    #provjera da tip vozila nije isti
    if(rjesenje[indeks_rute]["tip"] == novi_tip):
        return None

    #trazimo novi tip vozila u floti
    podaci_vozila = None
    for vozilo in flota:
        if vozilo["tip"] == novi_tip:
            podaci_vozila = vozilo
            break

    if podaci_vozila is None:
        return None

    #brojanje koristenih vozila novog tipa
    broj_koristenih = 0
    for vozilo in rjesenje:
        if(vozilo["tip"] == novi_tip):
            broj_koristenih += 1

    #provjera postojil slobodno vozilo tog tipa
    if(broj_koristenih >= podaci_vozila["broj"]):
        return None

    #pravimo nezavisnu kopiju
    novo_rjesenje = copy.deepcopy(rjesenje)

    #trazimo jednistven id za novo vozilo
    #lista idjeva svih vozila koja se trenutno koriste
    koristeni_id = []
    for vozilo in novo_rjesenje:
        koristeni_id.append(vozilo["id"])


    #novi id
    oznake ={1: "K", 2:"M", 3:"V"}
    broj = 1
    novi_id = oznake[novi_tip] + str(broj)

    while(novi_id in koristeni_id):
        broj += 1
        novi_id = oznake[novi_tip] + str(broj)

    #promjena vozila
    novo_rjesenje[indeks_rute]["tip"] = novi_tip
    novo_rjesenje[indeks_rute]["id"] = novi_id

    return novo_rjesenje


#izdvajanje marketa iz postojece rute i otvaranje nove rute
def nova_ruta(rjesenje, indeks_rute, indeks_marketa, novi_tip, flota, dc_otvaranje):
    #provjera indeksa rute
    if(indeks_rute < 0 or indeks_rute >= len(rjesenje)):
        return None 

    #pristup izvornoj ruti
    trenutna_ruta = rjesenje[indeks_rute]["ruta"]

    #provjera indeksa marketa
    if (indeks_marketa < 1 or indeks_marketa >= len(trenutna_ruta) - 1):
        return None

    #provjera da izvorna ruta ima najmanje 2 marketa
    if(len(trenutna_ruta) <= 3):
        return None

    #pronalazak zeljenog tipa vozila
    podaci_vozila = None
    for vozilo in flota:
        if(vozilo["tip"] == novi_tip):
            podaci_vozila = vozilo
            break
    if(podaci_vozila is None):
        return None

    #brojanje koristenih vozila zeljenog tipa
    broj_koristenih = 0
    for vozilo in rjesenje:
        if(vozilo["tip"] == novi_tip):
            broj_koristenih += 1

    #postoji li slobodno vozzilo
    if(broj_koristenih >= podaci_vozila["broj"]):
        return None

    #nezavisna kopija rjesenja
    novo_rjesenje = copy.deepcopy(rjesenje)

    #koristeni id-jevi
    koristeni_id = []
    for vozilo in novo_rjesenje:
        koristeni_id.append(vozilo["id"])

    #kreiranje jedinstvenog idja
    oznake = {1:"K", 2:"M", 3:"V"}
    broj = 1
    novi_id = oznake[novi_tip] + str(broj)

    while(novi_id in koristeni_id):
        broj += 1
        novi_id = oznake[novi_tip] + str(broj)

    #uklanjanje marketa iz izvorne rute
    market = novo_rjesenje[indeks_rute]["ruta"].pop(indeks_marketa)

    #kreiranje novog vozila i njegove rute
    novo_vozilo = {
        "id" : novi_id,
        "tip": novi_tip,
        "polazak": dc_otvaranje,
        "ruta": [0, market, 0]
    }

    #dodavanje novog vozila u rjesenje
    novo_rjesenje.append(novo_vozilo)

    return novo_rjesenje



#generisi susjedno rjesenje
#nasumicno odaberemo jedan od 5 operatora koje smo pisali
#nasumicno odaberemo indekse ruta, marketa, tip vozila
#pozovemo odgovarajucu fju
#provjerimo jesmo li uspjesno generisali novo rjesenje
#provjerimo dopustivost rjesenja pomocu dopustivo_rjesenje()
#ako nije dopustivo, probamo generisati drugo
#ogranicit cemo broj pokusaja da ne bi zavrsili u beskonacnoj petlji

#randomly bira operator i njegove parametre, pokusava napraviti novo rj
def slucajni_potez(rjesenje, flota, dc_otvaranje):
    if (len(rjesenje) == 0):
        return None
    
    operatori = ["swap", "relocate", "obrni_redoslijed", "promjena_vozila", "nova_ruta"]
    operator = random.choice(operatori)

    if(operator == "swap"):
        indeks_rute1 = random.randint(0, len(rjesenje) - 1)
        indeks_rute2 = random.randint(0, len(rjesenje) - 1)

        ruta1 = rjesenje[indeks_rute1]["ruta"]
        ruta2 = rjesenje[indeks_rute2]["ruta"]

        indeks_marketa1 = random.randint(1, len(ruta1) - 2)
        indeks_marketa2 = random.randint(1, len(ruta2) - 2)

        return swap(rjesenje, indeks_rute1, indeks_marketa1, indeks_rute2, indeks_marketa2)

    elif(operator == "relocate"):
        izvorna = random.randint(0, len(rjesenje) - 1)
        odredisna = random.randint(0, len(rjesenje) - 1)

        ruta1 = rjesenje[izvorna]["ruta"]
        ruta2 = rjesenje[odredisna]["ruta"]

        indeks_marketa = random.randint(1, len(ruta1) - 2)
        pozicija = random.randint(1, len(ruta2) - 1)

        return relocate(rjesenje, izvorna, indeks_marketa, odredisna, pozicija)

    elif(operator == "obrni_redoslijed"):
        indeks_rute = random.randint(0, len(rjesenje) - 1)
        ruta = rjesenje[indeks_rute]["ruta"]

        if (len(ruta) <= 3):
            return None

        pocetak = random.randint(1, len(ruta) - 3)
        kraj = random.randint(pocetak + 1, len(ruta) - 2)

        return obrni_redoslijed(rjesenje, indeks_rute, pocetak, kraj)

    elif(operator == "promjena_vozila"):
        indeks_rute = random.randint(0, len(rjesenje) - 1)
        novi_tip = random.choice(flota)["tip"]

        return promjena_vozila(rjesenje, indeks_rute, novi_tip, flota)

    elif(operator == "nova_ruta"):
        indeks_rute = random.randint(0, len(rjesenje) - 1)
        ruta = rjesenje[indeks_rute]["ruta"]

        if (len(ruta) <= 3):
            return None

        indeks_marketa = random.randint(1, len(ruta) - 2)
        novi_tip = random.choice(flota)["tip"]

        return nova_ruta(rjesenje, indeks_rute, indeks_marketa, novi_tip, flota, dc_otvaranje)



def generisi_susjeda(rjesenje, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje, max_pokusaja=100):
    for i in range(max_pokusaja):
        slucajni_susjed = slucajni_potez(rjesenje, flota, dc_otvaranje)
        if(slucajni_susjed is None):
            continue
        if(dopustivo_rjesenje(slucajni_susjed, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje)):
            return slucajni_susjed

    return None


#generisanje skupa dopustivih susjednih rjesenja
#svaki susjed nasyaje izmjenom istog trenutnog rjesenja
#  
def generisi_okolinu(rjesenje, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje, broj_susjeda=30, max_pokusaja=1000):
    okolina = []

    for i in range(max_pokusaja):
        if (len(okolina) >= broj_susjeda):
            break

        susjed = generisi_susjeda(rjesenje, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje, max_pokusaja=1)
        if (susjed is None):
            continue

        #izbjegavanje duplikata
        if (susjed not in okolina and susjed != rjesenje):
            okolina.append(susjed)

    return okolina

