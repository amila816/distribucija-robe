import copy
from model import ukupni_trosak
from okolina import generisi_okolinu

#u tabu listi cuvamo sazeti prikaz rjesenja - ne citavo rjesenje nego
#samo tip vozila, vrijeme polaska i rutu.

#sazeti prikaz rjesenja za tabu listu
def sazeto_rjesenje(rjesenje):
    sazeto = []
    for vozilo in rjesenje:
        podaci = (vozilo["tip"], vozilo["polazak"], tuple(vozilo["ruta"]))
        sazeto.append(podaci)

    sazeto.sort()
    return tuple(sazeto)


def tabu_search(pocetno_rjesenje, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje, max_iteracija=200, broj_susjeda=30, tabu_trajanje=10, max_evaluacija=2001):
    if(max_evaluacija < 1):
        raise ValueError("budzet mora dozvoliti najmanje jednu evaluaciju")


    #trenutno rjesenje i njegov trosak
    trenutno = copy.deepcopy(pocetno_rjesenje)
    trenutni_trosak = ukupni_trosak(trenutno, flota, matrica_udaljenosti)
    #brojac evaluacija fje cilja
    broj_evaluacija = 1
    

    #najbolje do sad pronadjeno rjesenje
    najbolje = copy.deepcopy(trenutno)
    najbolji_trosak = trenutni_trosak

    #tabu listaaa
    tabu_lista = []

    #historija troskova(za grafik)
    historija_trenutnog = [trenutni_trosak]
    historija_najboljeg = [najbolji_trosak]



    for i in range(max_iteracija):
        #provjera budzeta evaluacija
        if(broj_evaluacija >= max_evaluacija):
            break

        #odredjivanje broja susjeda prema preostalom budzetu
        preostalo = max_evaluacija - broj_evaluacija
        velicina_okoline = min(broj_susjeda, preostalo)

        #generisanje okoline trenutnog rjesenja
        okolina = generisi_okolinu(trenutno, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje, velicina_okoline)
        if(len(okolina) == 0):
            break

        najbolji_susjed = None
#float("inf") -pozitivna beskonacnost.zelimo minimizirati trosak pa nam je ovo pocetna vrijednost
        trosak_najboljeg_susjeda = float("inf")

        #trazimo najboljeg dozvoljenog susjeda
        for susjed in okolina:
            #ako je trenutno isto kao i susjed preskacemo
            if(sazeto_rjesenje(susjed) == sazeto_rjesenje(trenutno)):
                continue

            #racunamo trosak susjeda
            trosak_susjeda = ukupni_trosak(susjed, flota, matrica_udaljenosti)

            #povecanje broja evaluacija
            broj_evaluacija += 1

            #provjera tabu
            if(sazeto_rjesenje(susjed) in tabu_lista):
                if(trosak_susjeda >= najbolji_trosak):
                    continue
            
            #biramo najboljeg dozvoljenog susjeda
            if(trosak_susjeda < trosak_najboljeg_susjeda):
                najbolji_susjed = susjed
                trosak_najboljeg_susjeda = trosak_susjeda
        if(najbolji_susjed is None):
            break

        #dodavanje proslog rj u tabu listu
        tabu_lista.append(sazeto_rjesenje(trenutno))

        #uklanjanje najstarijeg elementa iz tabu liste
        if(len(tabu_lista) > tabu_trajanje):
            tabu_lista.pop(0)

        #prekazak na najboljeg dozvoljenog susjeda
        trenutno = copy.deepcopy(najbolji_susjed)
        trenutni_trosak = trosak_najboljeg_susjeda

        #provjera jel pronadjeeno novo najbolje rjesenje
        if(trenutni_trosak < najbolji_trosak):
            najbolje = copy.deepcopy(trenutno)
            najbolji_trosak = trenutni_trosak

        #update historiju troskova
        historija_trenutnog.append(trenutni_trosak)
        historija_najboljeg.append(najbolji_trosak)

    return najbolje, najbolji_trosak, historija_trenutnog, historija_najboljeg, broj_evaluacija
