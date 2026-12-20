#obrada, ciscenje podataka, uklanjanje duplikata...
#lokacije su sa official konzum stranice ali nisu 100%tacne
#mozda mogu kasnije rucno ih provjerit i ajustat koordinate da budu tacnije, mada mogu se ogradit i time da je stranica official lol

import json

with open("podaci/podaci_raw.json", "r", encoding="utf-8") as fajl:
    podaci = json.load(fajl)

#print(type(podaci))
#print(len(podaci))
#print(podaci[0])


fali_koord_brojac = 0
obje_dobre_brojac = 0
filtrirani_podaci =[]
izvan_granica_brojac = 0

for market in podaci:
    if(market["lat"] == 0 or market["lng"] == 0 or market["lat"] == None or market["lng"] == None): 
        fali_koord_brojac+=1
    else:
        obje_dobre_brojac+=1
        filtrirani_podaci.append(market.copy())

#provjera jel ima nesto izvan bosne - jesul sve lat i lng validne
for market in filtrirani_podaci:
    if(market["lat"] < 42.5 or market["lat"] > 45.3 or market["lng"] < 15.7 or market["lng"] > 19.7):
        print(market["name"], market["city"], market["lat"], market["lng"])
        izvan_granica_brojac +=1

#provjera duplikata - imajul poslovnice sa idencticnim koordinatama
brojac_identicnih = 0
for i in range(len(filtrirani_podaci)):
    for j in range(i+1, len(filtrirani_podaci)):
        if(filtrirani_podaci[i]["lat"] == filtrirani_podaci[j]["lat"] and filtrirani_podaci[i]["lng"] == filtrirani_podaci[j]["lng"]):
            brojac_identicnih +=1
            print(filtrirani_podaci[i]["name"], filtrirani_podaci[i]["address"], filtrirani_podaci[i]["city"])
            print(filtrirani_podaci[j]["name"], filtrirani_podaci[j]["address"], filtrirani_podaci[j]["city"])
            print("----------------")


print("Nedostaju koordinate:", fali_koord_brojac)
print("Prisutne obje koordinate:", obje_dobre_brojac)
print("Ukupno:", fali_koord_brojac + obje_dobre_brojac)
print(len(filtrirani_podaci))
print("Broj lokacija izvan granica:", izvan_granica_brojac)
print("broj parova sa identicnim koordinatama: ", brojac_identicnih)

za_uklanjanje = ["0202", "0055", "0251", "0209", "0098", "0295", "0071", "0018", "0041", "0006", "Testna"]


ocisceni_podaci = []

for market in filtrirani_podaci:
    if(market["name"] not in za_uklanjanje):
#koristi se copy da dobijemo nezavisnu kopiju i tako izbjegnemo referencu
        ocisceni_podaci.append(market.copy())


print("ocisceni: ",len(ocisceni_podaci))


#jos jedna provjera duplikata justin case
identicne_koordinate = 0
identicne_sifre = 0
for i in range(len(ocisceni_podaci)):
    for j in range(i+1, len(ocisceni_podaci)):
        if(ocisceni_podaci[i]["lat"] == ocisceni_podaci[j]["lat"] and ocisceni_podaci[i]["lng"] == ocisceni_podaci[j]["lng"]):
            identicne_koordinate +=1
        if(ocisceni_podaci[i]["name"] == ocisceni_podaci[j]["name"]):
            identicne_sifre += 1

print("Identične koordinate:", identicne_koordinate)
print("Identične šifre:", identicne_sifre)


#rucna provjera par poslovnica
for i in range(10):
    market = ocisceni_podaci[i]
    print(market["name"], market["city"], market["address"], market["lat"], market["lng"])




#DISTRIBUTIVNI CENTAR !!!!
distributivni_centar = {
    "name": "Distributivni centar",
    "address": "KAMENOLOM BR. 10",
    "city": "SARAJEVO",
    "lat": 43.83500800576693,
    "lng": 18.265940237321935
}


#novi rjecnik sa podacima koji imaju samo one atribute koji nam trebaju, ostale smo izbacili
konacni_podaci = []

for market in ocisceni_podaci:
    novi_market = {
        "sifra": market["name"],
        "address": market["address"],
        "city": market["city"],
        "hours": market["hours"],
        "lat": market["lat"],
        "lng": market["lng"]
    }
    konacni_podaci.append(novi_market)

print(len(konacni_podaci))
print(konacni_podaci[0])


# Zapisivanje očišćenih podataka
with open("podaci/podaci_ocisceni.json", "w", encoding="utf-8") as fajl:
    json.dump(konacni_podaci, fajl, ensure_ascii=False, indent=4)

# Zapisivanje distributivnog centra
with open("podaci/distributivni_centar.json", "w", encoding="utf-8") as fajl:
    json.dump(distributivni_centar, fajl, ensure_ascii=False, indent=4)

