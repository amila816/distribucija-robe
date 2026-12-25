import copy
import random
import math
from model import ukupni_trosak
from okolina import generisi_susjeda

def simulirano_taljenje(pocetno_rjesenje, marketi, flota, matrica_udaljenosti, matrica_vremena, dc_otvaranje, dc_zatvaranje, max_iteracija=2000, pocetna_temperatura=100, faktor_hladjenja=0.997, min_temperatura=0.1, max_evaluacija=2001):
    #provjera budzeta evaluacija
    if(max_evaluacija < 1):
        raise ValueError("budzet mora dozvoliti bar jednu evaluaciju")


    #trenutno rjesenje i njegov trosak
    trenutno = copy.deepcopy(pocetno_rjesenje)
    trenutni_trosak = ukupni_trosak(trenutno, flota, matrica_udaljenosti)
    #brojac evaluacija fje cilja
    broj_evaluacija = 1

    #najbolje do sada pronadjeno rjesenje
    najbolje = copy.deepcopy(trenutno)
    najbolji_trosak = trenutni_trosak

    #inicijalizacija temperature
    temperatura = pocetna_temperatura

    #historija troskova i temperature(kasnije za grafove)
    historija_trenutnog = [trenutni_trosak]
    historija_najboljeg = [najbolji_trosak]
    historija_temperature = [temperatura]

    for i in range(max_iteracija):
        if(temperatura <= min_temperatura):
            break

        #provjera budzeta evaluacija
        if(broj_evaluacija >= max_evaluacija):
            break

        #generisanje jednog dopustivog susjeda
        susjed = generisi_susjeda(trenutno, marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje)
        if(susjed is None):
            break

        #racunanje razlike u troskovima
        trosak_susjeda = ukupni_trosak(susjed, flota, matrica_udaljenosti)
        delta = trosak_susjeda - trenutni_trosak

        broj_evaluacija += 1

        #odluka prihvatanja susjeda
        if(delta <= 0):
            trenutno = copy.deepcopy(susjed)
            trenutni_trosak = trosak_susjeda
        else:
            vjerovatnoca = math.exp(-delta / temperatura)
            if(random.random() < vjerovatnoca):
                trenutno = copy.deepcopy(susjed)
                trenutni_trosak = trosak_susjeda

        #jel pronadjeno novo najbolje rjesenje
        if(trenutni_trosak < najbolji_trosak):
            najbolje = copy.deepcopy(trenutno)
            najbolji_trosak = trenutni_trosak

        temperatura *= faktor_hladjenja

        #historija!
        historija_trenutnog.append(trenutni_trosak)
        historija_najboljeg.append(najbolji_trosak)
        historija_temperature.append(temperatura)

    return najbolje, najbolji_trosak, historija_trenutnog, historija_najboljeg, historija_temperature, broj_evaluacija
