# SAOS i Portal Orzeczeń: jakość źródła i straty SAOS

Stan na 29.11.2026. Dump SAOS z 3.11.2026 (474 894 rekordy sądów powszechnych), lista orzeczeń ze źródła pobrana 29.11.2026 (459 502).

## Wniosek

SAOS nie jest złym źródłem, tylko wierną kopią złego źródła. Orzeczenia sądów powszechnych SAOS pobiera z API Portalu Orzeczeń Ministerstwa Sprawiedliwości (`apiorzeczenia.wroclaw.sa.gov.pl/ncourt-api`) i odwzorowuje je w 97%. To, co uznawaliśmy za wady SAOS (mało wyroków I instancji, spadek po 2016 r., nierówne pokrycie sądów), powstaje wcześniej: portal publikuje kilka procent orzeczeń, coraz mniej z roku na rok, a o tym, co trafia do publikacji, decydują pojedyncze sądy i pojedynczy sędziowie.

Braki układają się w trzy warstwy:

| Warstwa | Skala | Da się naprawić? |
|---|---|---|
| 1. Sądy nie publikują orzeczeń na portalu | 96% spraw apelacyjnych w 2023 r.; ponad 99% spraw I instancji w sądach rejonowych | nie |
| 2. SAOS nie pobrał orzeczenia, które jest w źródle | 12 643 (2,8% źródła) | tak, z API źródła |
| 3. SAOS ma rekord, ale bez treści | 27 872 (6,3% rekordów) | tak, z API źródła |

Dodatkowo SAOS trzyma 29 388 rekordów (6,2%), których w źródle już nie ma.

Najważniejsze liczby o źródle:

- **Apelacje:** w 2015 r. opublikowano 11,7% spraw apelacyjnych zakończonych merytorycznie, w 2023 r. 4,1%.
- **I instancja:** w sądach rejonowych nigdy nie przekroczono 1,1% spraw zakończonych merytorycznie; w 2023 r. było to 0,4%.
- **Nierówność:** w 2022 r. apelacja łódzka opublikowała 8,3% swoich spraw apelacyjnych, rzeszowska 0,3%.
- **Sędziowie:** 10% sędziów odpowiada za 69% opublikowanych orzeczeń I instancji.

## Dane i metoda

- **Licznik:** pełna lista 459 502 orzeczeń z API portalu. Sprawę liczę raz: sąd, sygnatura i rok wydania. Repertorium biorę z sygnatury (np. `ACa`, `Ca`, `C`).
- **Mianownik:** roczne opracowania Ministerstwa Sprawiedliwości z serwisu isws.ms.gov.pl: „Ewidencja spraw według działów prawa i instancyjności” (sprawy załatwione według repertorium) oraz „Stabilność załatwiania spraw” (apelacje załatwione).
- **Luki w mianowniku:** MS nie udostępnia w tym serwisie opracowań rocznych za 2020 i 2021 r., a „Ewidencja” za 2019 r. jest tylko półroczna. Dlatego na wykresach z odsetkami brakuje niektórych lat.
- **Dwa mianowniki.** „Załatwione” to wszystkie zakończone sprawy, także zwrócone, przekazane i umorzone. „Załatwione merytorycznie” to sprawy zakończone orzeczeniem co do istoty; MS podaje je w tabeli IIA „Ewidencji” dla lat 2015–2018 i 2022–2025. Tam, gdzie są dostępne, odsetki liczę wobec załatwień merytorycznych.
- **Lata 2024–2026 są zaniżone:** 10% orzeczeń trafia na portal później niż po półtora roku.
- **Porównanie SAOS ze źródłem** (sekcja 3) jest robione po identyfikatorze źródłowym orzeczenia. Jednostką jest tam rekord, nie sprawa: wyrok i osobno opublikowane uzasadnienie to dwa rekordy.

## 1. Ile orzeczeń trafia na portal

### Sprawy apelacyjne

Odsetek opublikowanych spraw apelacyjnych wobec załatwionych merytorycznie:

![Sądy apelacyjne: odsetek opublikowanych spraw apelacyjnych według repertorium, 2015–2025](img/apelacje-sady-apelacyjne.png)

![Sądy okręgowe jako II instancja: odsetek opublikowanych spraw apelacyjnych według repertorium, 2015–2025](img/apelacje-sady-okregowe.png)

<details>
<summary>Dokładne wartości</summary>

| Rok | ACa | AKa | AUa | APa | Ca | Ka | Ua | Pa | Ga | Razem |
|---|---|---|---|---|---|---|---|---|---|---|
| 2015 | 25,7% | 32,0% | 14,9% | 26,3% | 10,6% | 6,9% | 9,6% | 9,3% | 7,7% | 11,7% |
| 2016 | 25,0% | 30,5% | 14,2% | 27,3% | 9,4% | 6,1% | 12,0% | 11,8% | 11,1% | 11,2% |
| 2017 | 23,2% | 27,4% | 11,2% | 18,9% | 8,6% | 6,1% | 10,6% | 11,4% | 6,6% | 10,0% |
| 2018 | 20,2% | 27,7% | 12,6% | 19,6% | 7,1% | 5,2% | 9,7% | 11,4% | b.d. | 9,0% |
| 2022 | 12,1% | 22,8% | 4,5% | 8,7% | 3,1% | 2,8% | 5,0% | 4,8% | 1,2% | 4,5% |
| 2023 | 9,4% | 16,9% | 3,2% | 7,9% | 3,5% | 2,6% | 5,8% | 5,0% | 0,7% | 4,1% |
| 2024 | 6,4% | 18,6% | 2,8% | 7,0% | 2,1% | 2,5% | 4,1% | 3,4% | 0,5% | 3,2% |
| 2025 | 4,1% | 9,4% | 3,4% | 3,6% | 0,9% | 2,1% | 4,0% | 2,1% | 0,5% | 2,1% |

</details>

Wszystkie repertoria apelacyjne razem. Mianownik „wszystkie załatwione” jest dostępny dla dłuższego okresu niż „załatwione merytorycznie”:

![Sprawy apelacyjne załatwione i opublikowane oraz odsetek publikacji, 2013–2025](img/apelacje-razem.png)

Liczba spraw rośnie, liczba publikacji spada. Sądy apelacyjne w 2013 r. opublikowały 37% załatwionych apelacji cywilnych i gospodarczych, w 2023 r. 7%.

### Pierwsza instancja

![Sądy okręgowe, I instancja: odsetek opublikowanych spraw, 2015–2025](img/pierwsza-instancja-so.png)

![Sądy rejonowe: odsetek opublikowanych spraw, 2015–2025](img/pierwsza-instancja-sr.png)

<details>
<summary>Liczby spraw</summary>

| Rok | SO: merytoryczne | SO: opublikowane | SO: odsetek | SR: merytoryczne | SR: opublikowane | SR: odsetek |
|---|---|---|---|---|---|---|
| 2015 | 189 tys. | 8 125 | 4,3% | 1 935 tys. | 12 068 | 0,62% |
| 2016 | 184 tys. | 9 522 | 5,2% | 1 867 tys. | 18 162 | 0,97% |
| 2017 | 172 tys. | 8 095 | 4,7% | 1 563 tys. | 16 878 | 1,08% |
| 2018 | 165 tys. | 6 647 | 4,0% | 1 546 tys. | 13 544 | 0,88% |
| 2022 | 175 tys. | 5 341 | 3,1% | 1 262 tys. | 6 081 | 0,48% |
| 2023 | 185 tys. | 4 420 | 2,4% | 1 223 tys. | 5 158 | 0,42% |
| 2024 | 202 tys. | 4 730 | 2,3% | 1 202 tys. | 4 608 | 0,38% |
| 2025 | 215 tys. | 4 164 | 1,9% | 1 197 tys. | 4 152 | 0,35% |

</details>

### Liczba orzeczeń rok po roku

Wykres jest liczony na rekordach SAOS, które odwzorowują źródło w 97% (sekcja 3).

![Rekordy SAOS według roku wydania i szczebla sądu oraz liczba aktywnych sądów](img/orzeczenia-rok.png)

- Rok 2024 to 31% szczytu z 2016 r.
- Lata 2025–2026 są niepełne i te słupki jeszcze urosną.
- Liczba sądów, które publikują co najmniej 10 orzeczeń rocznie, spadła o połowę: z 244 do 123.
- Mediana opóźnienia między wydaniem a publikacją to 61–87 dni dla lat 2013–2018 i 97–168 dni dla lat 2019–2024.

## 2. Dlaczego źródło jest słabe

### Publikacja zależy od sądu

Brak ustawowego obowiązku publikacji; zasady ustala prezes sądu. Sprawy apelacyjne z 2022 r. według obszaru apelacji:

![Odsetek opublikowanych spraw apelacyjnych z 2022 r. według obszaru apelacji](img/apelacje-2022.png)

Różnica między skrajnymi apelacjami jest 24-krotna. Na poziomie pojedynczych sądów jest jeszcze większa (rekordy SAOS za cały okres):

| Szczebel | Sądy z rekordami | Minimum | Mediana | Maksimum | Udział 5 największych |
|---|---|---|---|---|---|
| Apelacyjne | 11 z 11 | 2 427 | 7 930 | 13 385 | 61% |
| Okręgowe | 45 z 45 | 216 | 2 817 | 56 280 | 51% |
| Rejonowe | 296 z 318 | 1 | 114 | 7 276 | 22% |

- **SO Łódź ma 56 280 rekordów, SO Opole 216.** Różnica 260-krotna przy sądach tego samego szczebla.
- **22 sądy rejonowe nie opublikowały nigdy nic** (m.in. Stalowa Wola, Kołobrzeg, Września, Lubartów, Wałcz).
- **137 z 296 sądów rejonowych ma mniej niż 100 rekordów** za cały okres.
- **115 sądów nie ma żadnego rekordu z lat 2023–2025.**

### Część sądów przestała publikować

Orzeczenia według roku wydania, z listy źródła (SO Łódź, największy „wydawca”, dla porównania):

![Orzeczenia na portalu według roku wydania w dwunastu wybranych sądach, 2013–2025](img/sady-zamilkly.png)

### Publikacja zależy od sędziego

Orzeczenia I instancji z lat 2013–2025, przypisane do pierwszego sędziego w składzie (220 556 rekordów, 8 694 pary sąd–sędzia):

- **10% sędziów daje 69% publikacji, a 1% daje 23%.**
![Krzywa koncentracji publikacji I instancji według sędziów](img/sedziowie-koncentracja.png)

- 56% par sąd–sędzia (4 879) ma w bazie najwyżej 5 orzeczeń z trzynastu lat. To w dużej części osoby pojawiające się epizodycznie (asesorzy, delegacje, krótki staż, możliwe literówki w nazwisku), więc nie należy tego czytać jako „połowa sędziów prawie nie publikuje”.
- W typowym sądzie rejonowym (mediana ze 106 sądów mających co najmniej 200 rekordów) jeden sędzia odpowiada za 24% publikacji, trzech za 53%.
- W typowym sądzie okręgowym (37 sądów) jeden sędzia to 18%, trzech 41%.

Przykłady skrajne:

| Sąd | Rekordy | Sędziowie w bazie | Udział jednego sędziego |
|---|---|---|---|
| SR Tychy | 455 | 3 | 97,6% |
| SR Rawa Mazowiecka | 210 | 8 | 88,1% |
| SR Jasło | 233 | 4 | 65,7% |
| SO Zielona Góra | 408 | 24 | 56,1% |
| SO Gorzów Wielkopolski | 444 | 30 | 52,9% |
| SR Ciechanów | 1 087 | 34 | 50,4% |

Nawet w SO Łódź, największym „wydawcy”, połowę z 20 485 orzeczeń I instancji dało 7 sędziów z 282, a 147 sędziów ma po jednym lub dwa orzeczenia.

### Publikacja odbywa się akcjami

- **Jedna trzecia orzeczeń (32,5%)** została opublikowana w dniach, w których dany sąd wrzucił co najmniej 20 orzeczeń naraz; 13,4% w dniach z co najmniej 50.
- Największe partie: SA Wrocław 1 174 orzeczenia 28.11.2012, SO Łódź 829 orzeczeń 23.05.2019, SO Warszawa-Praga 453 tego samego dnia.
- **Opóźnienie:** mediana 79 dni od wydania do publikacji, ale 14,6% orzeczeń ukazuje się po ponad roku, 6,6% po ponad dwóch latach, 1,5% po ponad pięciu.

Skład próby z danego roku zmienia się więc jeszcze przez kilka lat.

### Część spraw i uzasadnień w ogóle nie trafia do publikacji

- **Wyłączone kategorie spraw:** rozwody, separacje, ubezwłasnowolnienia, sprawy przy drzwiach zamkniętych. Stąd tylko 8 636 rekordów rodzinnych w całej bazie.
- **Reforma cywilna (7.11.2019):** uzasadnienie tylko na wniosek, od 21.08.2019 płatny 100 zł.
- **Reforma karna (5.12.2019):** uzasadnienia na formularzach UK 1 i UK 2 zamiast prozy.
- **Uzasadnienia ustne (od 2014 r.)** trafiają na portal jako transkrypcje.

### Zawartość portalu nie jest stabilna

- **29 388 orzeczeń**, które SAOS kiedyś pobrał, nie ma już w źródle; 11 935 z nich to SO Gliwice (szczegóły w sekcji 3).
- **Połowa rekordów (49,9%)** ma datę ostatniej aktualizacji późniejszą o ponad 30 dni od daty publikacji, czyli była zmieniana po opublikowaniu.
- Ręczna anonimizacja w sekretariatach jest kosztowna i zawodna, co zniechęca do publikacji i prowadzi do wycofań.

## 3. Co SAOS traci względem źródła

### SAOS a źródło rok po roku

Liczba orzeczeń sądów powszechnych według roku wydania:

| Rok | SAOS | API MS |
|---|---|---|
| 2014 | 50 338 | 47 310 |
| 2016 | 58 341 | 55 852 |
| 2018 | 43 802 | 41 947 |
| 2020 | 23 516 | 23 082 |
| 2022 | 24 164 | 24 265 |
| 2024 | 18 190 | 18 973 |
| 2025 | 14 746 | 15 357 |
| Razem | 476 205 | 459 502 |

### Orzeczenia ze źródła, których SAOS nie pobrał

Tylko orzeczenia opublikowane do dnia dumpu: **brakuje 12 643 z 458 127 (2,8%)**.

| Przyczyna | Liczba |
|---|---|
| Sąd i wydział znane SAOS, a rekordu brak | 8 350 |
| Wydział spoza słownika SAOS | 3 890 |
| Sąd spoza słownika SAOS | 403 |

Według roku publikacji:

![Orzeczenia brakujące w SAOS i odsetek rekordów bez treści według roku publikacji](img/straty-saos.png)

<details>
<summary>Dokładne wartości</summary>

| Rok publikacji | W źródle | Brak w SAOS | Udział | W tym: nieznany sąd lub wydział |
|---|---|---|---|---|
| 2012–2015 | 119 670 | 301 | 0,3% | 1 |
| 2016 | 54 627 | 2 355 | 4,3% | 0 |
| 2017 | 49 499 | 1 | 0,0% | 0 |
| 2018 | 41 672 | 1 688 | 4,1% | 45 |
| 2019 | 32 779 | 1 180 | 3,6% | 107 |
| 2020 | 28 818 | 1 366 | 4,7% | 130 |
| 2021 | 25 926 | 1 157 | 4,5% | 268 |
| 2022 | 27 505 | 716 | 2,6% | 355 |
| 2023 | 18 884 | 755 | 4,0% | 464 |
| 2024 | 20 182 | 1 271 | 6,3% | 1 271 |
| 2025 | 22 371 | 1 392 | 6,2% | 1 192 |
| 2026 | 16 194 | 461 | 2,8% | 460 |

</details>

**Zamrożony słownik sądów (4 293 orzeczenia).** Słownik sądów i wydziałów to statyczny plik `commonCourts.xml` w repozytorium SAOS, ostatnio zmieniony 21.12.2017. Wersja produkcyjna ma te same 374 sądy i 7 wydziałów więcej. Orzeczenie z nieznanego sądu lub wydziału importer pomija (`SourceCcJudgmentExtractor.extractCommonCourtDivision`). Strata rośnie z każdym rokiem, bo sądy się reorganizują.

| Sąd | Kod wydziału | Przykładowa sygnatura | Brak | Od |
|---|---|---|---|---|
| SO Warszawa | 8403 | XXVIII C 1802/21 (wydział „frankowy”) | 2 222 | 2021-05 |
| sąd o kodzie 15152500 | różne | I C 10/20 | 401 | 2020-12 |
| SO Wrocław | 6003 | XII C 1063/18 | 232 | 2018-05 |
| SA Wrocław | 2503 | V ACa 1567/25 | 200 | 2025-12 |
| SO Gdańsk | 8527 | XVII GW 21/20 (własność intelektualna) | 176 | 2022-12 |
| SR Bydgoszcz | 7003 | XIV C 361/18 | 174 | 2020-09 |
| SA Warszawa | 4006 | VIII AKa 184/23 | 163 | 2024-02 |
| SR Gdańsk-Północ | 3063 | VI Gzd 109/16 | 131 | 2018-02 |
| SR Wągrowiec | 1512 | III RC 77/18 | 125 | 2018-12 |
| SR Wrocław-Fabryczna | 4063 | VIII GUp 76/13 | 102 | 2023-06 |
| SO Rzeszów | 1506 | III Ka 723/23 | 99 | 2024-03 |
| SO Katowice | 9627 | XXIV GW 195/20 (własność intelektualna) | 65 | 2023-10 |

Sąd o kodzie 15152500 leży w apelacji katowickiej i publikuje od grudnia 2020 r. Nazwy nie potwierdziłem; kandydaci to SO Rybnik (działa od 1.07.2020) i SO Sosnowiec (od 1.04.2022), przy czym data pierwszej publikacji wskazuje raczej na Rybnik.

**Zgubione partie importu (8 350 orzeczeń).** Sąd i wydział są w słowniku, a rekordu nie ma. Braki skupiają się w kilku miesiącach publikacji: listopad–grudzień 2016 (1 709), lipiec–grudzień 2018, listopad–grudzień 2019, sierpień–październik 2020, grudzień 2021, grudzień 2025 (157). Wygląda to na przerwane lub nieudane przebiegi importu, do których SAOS nie wraca, bo pobiera tylko orzeczenia nowsze niż ostatnia zapisana data publikacji. Logów SAOS nie widziałem, więc to wniosek z rozkładu, nie potwierdzona przyczyna. W 2024 r. i 2026 r. tej kategorii praktycznie nie ma. Najwięcej tak zgubionych: SO Łódź 1 250, SO Warszawa 546, SO Warszawa-Praga 313.

### Rekordy bez treści

**27 872 z 445 506 rekordów obecnych w źródle ma w SAOS pusty tekst.**

Rozkład według roku publikacji pokazuje prawy panel wykresu powyżej.

<details>
<summary>Dokładne wartości</summary>

| Rok publikacji | Rekordy | Puste | Udział |
|---|---|---|---|
| 2012–2017 | 221 265 | 30 | 0,0% |
| 2018 | 39 984 | 2 895 | 7,2% |
| 2019 | 31 588 | 3 872 | 12,3% |
| 2020 | 27 384 | 6 089 | 22,2% |
| 2021 | 24 754 | 3 166 | 12,8% |
| 2022 | 26 765 | 5 338 | 19,9% |
| 2023 | 18 123 | 2 867 | 15,8% |
| 2024 | 18 911 | 341 | 1,8% |
| 2025 | 20 981 | 1 675 | 8,0% |
| 2026 | 15 751 | 1 599 | 10,2% |

</details>

- **Treść istnieje w źródle.** Dla losowej próby 60 takich rekordów API zwróciło treść w 60 przypadkach (mediana 24 tys. znaków).
- **Mechanizm:** gdy źródło w chwili importu odpowiada 404 na treść, importer zapisuje pusty tekst (`SourceCcjExternalRepository.findJudgmentContent`) i już do rekordu nie wraca. Zgłoszone jako issue #940, otwarte od lat.

### Rekordy SAOS, których nie ma już w źródle

**29 388 rekordów (6,2%)**, najwięcej z lat 2014–2019 (6–9% rocznie).

- **SO Gliwice: 11 935**, czyli ponad połowa z 21 032 rekordów tego sądu w SAOS.
- Dalej SO Bydgoszcz 2 443, SO Warszawa 2 299, SO Sieradz 1 375.
- Jeśli wycofane orzeczenia wracały pod nowym identyfikatorem, SAOS ma je podwójnie. Tego nie sprawdzaliśmy.
- SAOS ma zadanie usuwające takie rekordy (`CcjDeleteRemovedJob`), ale najwyraźniej nie jest uruchamiane.

## 4. Co z tego wynika

- Portal, a więc i SAOS, nie nadaje się do wnioskowania o „apelacjach w Polsce”. Nadaje się do wnioskowania o orzeczeniach, które wybrane sądy i wybrani sędziowie zdecydowali się opublikować.
- Podział czasowy danych miesza dwa efekty: zmianę orzecznictwa i zmianę tego, kto publikuje. Przy ewaluacji trzeba kontrolować sąd.
- Cechy sędziego w modelu będą w dużej części cechą „czy ten sędzia publikuje”, a nie „jak orzeka”.
