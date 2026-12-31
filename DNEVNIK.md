# Dnevnik odluka

## 20.12.2026 – Prikupljanje podataka
- Odlučila sam koristiti stvarne lokacije Konzum marketa u BiH, sa Konzum websita
- Prvobitno sam pokušala prikupiti lokacije pomoću OpenStreetMap-a
- Pokušala sam automatski preuzeti podatke sa stranice Konzuma, ali sam imala problema s pristupom podacima, pa sam ih ručno sačuvala u JSON fajl
- Uklonila sam neispravne zapise, duplikate i zapise bez koordinata

## Definisanje modela
- Odlučila sam koristiti tri tipa vozila: kombi, manji kamion i veliki kamion
- Za svaki tip vozila definisala sam kapacitet, fiksni trošak i trošak po kilometru
- Količine robe, vremenske prozore i ograničenja pristupa odredila sam na osnovu pretpostavki jer stvarni poslovni podaci nisu javno dostupni

##  Formiranje male instance
- Za malu instancu odabrala sam 25 marketa
- Podatke o marketima i floti odredila sam unaprijed
- Početno rješenje formirano je ručno jer nema puno marketa
- Provjerena je dopustivost početnog rješenja

## Generisanje matrica
- Odlučila sam koristiti OSRM za računanje cestovnih udaljenosti i vremena vožnje
- Matrice sam sačuvala u JSON fajlove

## 22.12.2026 Generisanje susjednih rješenja
- Implementirala sam pet operatora: zamjenu marketa, premještanje marketa, obrtanje dijela rute, promjenu tipa vozila i kreiranje nove rute
- Ograničila sam broj pokušaja generisanja susjeda kako bih izbjegla beskonačne petlje

## 23.12.2026 Eksperimenti na maloj instanci
- Svaki algoritam sam pokrenula deset puta s različitim seedovima
- Za oba algoritma postavila sam isti budžet od 2001 evaluacije da bi poređenje bilo pravedno
- Rezultate sam sačuvala u CSV fajl i generisala grafikone pomoću biblioteke Matplotlib

## 25.12.2026 Formiranje velike instance
- Za veliku instancu korišteno je 175 marketa
- Zbog velikog broja marketa odlučila sam automatski generisati podatke i početno rješenje
- Markete sam podijelila na manje, srednje i veće
- Vremenske prozore generisala sam na osnovu vremena dolaska vozila u početnim rutama

## 27.12.2026 Eksperimenti na velikoj instanci
- Zadržala sam isti broj pokretanja i isti budžet evaluacija kao kod male instance
- Funkciju za učitavanje podataka prilagodila sam tako da isti kod može raditi s obje instance

##  Odabir benchmark instanci
- Odabrala sam četiri Solomonove instance: C101, C201, R101 i RC202
- Odabrala sam i dvije Liu–Shen instance: R101A i C201A
- Ove instance imaju različite rasporede lokacija, vremenske prozore i tipove flote
- Postojeći model prilagodila sam pravilima benchmark instanci

## Benchmark eksperimenti
- Prvo sam pojedinačno testirala benchmark instance
- Na instanci C101 pokušala sam povećati budžet na 10001 evaluaciju, ali nisam dobila bolje rješenje u probnom pokretanju
- Odlučila sam zadržati budžet od 2001 evaluacije
- Automatizovala sam pokretanje svih šest instanci, obradu rezultata i računanje odstupanja od referentnih rješenja
- Generisala sam dodatne grafikone za poređenje rezultata

## 29.12.2026. Izrada aplikacije
- Odlučila sam koristiti Streamlit jer omogućava izradu aplikacije direktno u Pythonu
- Za prikaz geografskih ruta koristila sam Folium, a za benchmark rute Matplotlib
- Omogućila sam izbor instance, algoritma i njegovih parametara
- Dodala sam prikaz rezultata, rasporeda dostave i provjere ograničenja
- Omogućila sam ručni odabir lokacija na mapi i nasumični odabir marketa
- Dodala sam mogućnost uređivanja podataka o marketima i floti
- Omogućila sam automatsko generisanje početnog rješenja za novu instancu
