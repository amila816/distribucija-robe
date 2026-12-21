import json
import copy

from instance import marketi, flota, matrica_vremena, dc_otvaranje, dc_zatvaranje
from model import dopustivo_rjesenje

with open("podaci/pocetno_rjesenje_mala.json", "r", encoding="utf-8") as fajl:
    pocetno_rjesenje = json.load(fajl)




test1 = copy.deepcopy(pocetno_rjesenje)

test1[0]["ruta"].remove(7)

print("Izostavljen market:", dopustivo_rjesenje(
    test1, marketi, flota, matrica_vremena,
    dc_otvaranje, dc_zatvaranje
))




test2 = copy.deepcopy(pocetno_rjesenje)

test2[1]["ruta"].insert(1, 7)

print("Duplikat marketa:", dopustivo_rjesenje(
    test2, marketi, flota, matrica_vremena,
    dc_otvaranje, dc_zatvaranje
))





test3 = copy.deepcopy(pocetno_rjesenje)

test3[3]["tip"] = 1

print("Prekoracen kapacitet:", dopustivo_rjesenje(
    test3, marketi, flota, matrica_vremena,
    dc_otvaranje, dc_zatvaranje
))






test4 = copy.deepcopy(pocetno_rjesenje)

test4[0]["tip"] = 3

print("Nedozvoljen pristup:", dopustivo_rjesenje(
    test4, marketi, flota, matrica_vremena,
    dc_otvaranje, dc_zatvaranje
))





test5 = copy.deepcopy(pocetno_rjesenje)

test5[0]["polazak"] = 900

print("Prekoracen vremenski prozor:", dopustivo_rjesenje(
    test5, marketi, flota, matrica_vremena,
    dc_otvaranje, dc_zatvaranje
))