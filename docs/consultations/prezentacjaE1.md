# Informacje ogólne

Projekt: `brainwide-activity-analytics`
Przedmiot: Systemy Business Intelligence – projekt
Data: 2026-11-10

---

# 1. Domena i zestaw danych

## 1.1. Domena i proces pomiarowy

### Opis domeny i kontekst danych

Dane pochodzą z projektu **Brain-Wide Map**, prowadzonego przez International Brain Laboratory (IBL) – międzynarodowe konsorcjum 12 laboratoriów neuronaukowych pracujących według jednego, ustandaryzowanego protokołu. Celem inicjatywy było zarejestrowanie aktywności pojedynczych neuronów w możliwie całym mózgu myszy podczas podejmowania decyzji wzrokowej, tak aby móc badać, gdzie w mózgu kodowane są informacje o bodźcu, wyborze, ruchu, nagrodzie oraz oczekiwaniu wynikającym z wcześniejszych prób.

Eksperyment przebiega w czterech etapach:

1. **Trening** – mysz uczy się zadania etapami, aż osiągnie ustalone kryteria skuteczności.

2. **Rejestracja (sesja)** – podczas ok. 40–95-minutowego nagrania (kilkaset prób) sondy Neuropixels rejestrują aktywność elektryczną neuronów wzdłuż całej długości elektrody, równolegle z zapisem ruchów kółka i zdarzeń zadania. Po części zadaniowej następuje część pasywna (poza zakresem projektu).

3. **Histologia** – odtworzenie śladu sondy i dopasowanie jej kanałów do hierarchicznego atlasu mózgu myszy (Allen CCF).

4. **Przetwarzanie (spike sorting)** – rozdzielenie surowego sygnału na pojedyncze jednostki (estymaty aktywności neuronów), wyznaczenie metryk jakości i publikacja wyników.

<br>

**Zadanie i przebieg próby.** Mysz siedząca przed ekranem widzi po lewej lub prawej stronie bodziec wzrokowy (siatkę Gabora) o jednym z pięciu poziomów kontrastu (100%, 25%, 12,5%, 6,25%, 0%). Obracając kółkiem, wskazuje stronę bodźca; za poprawny wybór otrzymuje kroplę wody, a za błąd lub brak odpowiedzi – sygnał dźwiękowy bez nagrody. Po pierwszych 90 próbach o równym rozkładzie stron bodźce pojawiają się naprzemiennie w blokach z przewagą jednej ze stron (80% / 20%), co pozwala analizować wpływ wcześniejszych doświadczeń przy niskim kontraście.

### Analizowany proces pomiarowy i uzasadnienie wyboru

Projekt obejmuje **jeden proces pomiarowy**: aktywność pojedynczych jednostek neuronowych w trakcie prób zadania wzrokowej dyskryminacji, wyrównaną do momentu pojawienia się bodźca.

**Uzasadnienie wyboru:**
- Jest to główny proces badawczy projektu IBL, łączący dane elektrofizjologiczne (spike'i), kontekst behawioralny (próby) i anatomię (regiony mózgu oraz atlas komórkowy).
- Ograniczenie zakresu do części zadaniowej (z wyłączeniem części pasywnej) zapewnia spójną strukturę prób i bezpośrednie powiązanie aktywności neuronów z decyzją zwierzęcia.
- Skupienie na jednym procesie pomiarowym pozwala zbudować czysty, wydajny model gwiazdy i uniknąć mieszania różnych ziaren analitycznych.

### Decyzje i obszary analizy wspierane przez system

- **Selekcja obszarów mózgu** do pogłębionych analiz statystycznych na podstawie różnic aktywności między regionami i warunkami zadania.
- **Ocena przydatności danych** przed analizą – weryfikacja, czy dany region, sesja lub laboratorium ma wystarczającą liczbę jednostek dobrej jakości i prób, by metryki były stabilne.
- **Wykrywanie problematycznych sesji i sond** o niskiej jakości lub dużym odsetku braków, które należy wykluczyć albo traktować ostrożnie.

## 1.2. Źródła i charakterystyka danych

### Źródło główne: IBL Brain-Wide Map (wydanie 2025)

Nagrania aktywności neuronów sondami Neuropixels u myszy wykonujących standardowe zadanie wzrokowej dyskryminacji. Dane przetwarzane są z poziomu pojedynczych spike'ów i prób, bez korzystania z gotowych agregatów IBL.

| Cecha | Wartość |
| --- | --- |
| Zakres (publikacja *Nature* 2025) | 621 733 jednostki, 699 sond, 139 myszy, 12 laboratoriów, 279 obszarów mózgu |
| Zakres (indeks wydania) | 480 sesji, 699 sond, 143 myszy, 12 laboratoriów (różnica 4 myszy wynika z sesji spoza filtrów publikacji) |
| Dostęp | API ONE (publiczny serwer IBL) |
| Typ danych | Czasy spike'ów, metadane i metryki jakości jednostek, tabela prób behawioralnych |
| Formaty plików źródłowych | Standard ALF (IBL): tablice NumPy **`.npy`** (spike'i: `spikes.times.npy`, `spikes.clusters.npy`, `spikes.depths.npy`; cechy jednostek: `clusters.depths.npy`, `clusters.amps.npy`; mapowanie kanałów na atlas: `*.brainLocationIds_ccf_2017.npy`), tabele Parquet **`.pqt`** (`_ibl_trials.table.pqt`, `clusters.metrics.pqt`), identyfikatory **`.csv`** (`clusters.uuids.csv`) oraz metadane sesji przez REST API / **JSON** |
| Rewizja spike sortingu | `pykilosort`, ustalona rewizja `2024-05-06` (najnowsza dostępna dla wszystkich 699 sond) |
| Szybkość zmian | Dane statyczne (wydanie zamrożone) |
| Licencja | CC-BY 4.0 (dane), MIT (oprogramowanie IBL) |

*Cytowanie:* International Brain Laboratory et al. (2025). A brain-wide map of neural activity during complex behaviour. *Nature*, 645(8079), 177–191. https://doi.org/10.1038/s41586-025-09235-0

### Źródło drugie: Blue Brain Cell Atlas

Dane kontekstowe zawierające gęstości i liczebności typów komórek w podziale na regiony anatomiczne (tabela per region: komórki ogółem, neurony, neurony pobudzające, neurony hamujące, PV+, SST+, VIP+, glej, oligodendrocyty, astrocyty, mikroglej).

| Cecha | Wartość |
| --- | --- |
| Zakres | 737 regionów atlasu Allena |
| Dostęp | Pobranie pliku ze strony projektu (EPFL) |
| Format plików źródłowych | Tabela **`.csv`** (gęstości i liczebności typów komórek w podziale na regiony Allen CCF) |
| Typ danych | Atrybuty kontekstowe dla wymiaru regionu (nie tworzą osobnych faktów) |
| Szybkość zmian | Dane statyczne |
| Licencja | Otwarty dostęp naukowy / Creative Commons (CC BY 4.0, EPFL) |

*Cytowanie:* Erö, C., Gewaltig, M.-O., Keller, D., & Markram, H. (2018). A Cell Atlas for the Mouse Brain. *Frontiers in Neuroinformatics*, 12, 84. https://doi.org/10.3389/fninf.2018.00084

### Wolumen i zakres czasowy

- **Zakres czasowy nagrań:** 2019-11-26 – 2023-10-20.
- **Całe wydanie:** 480 sesji, 699 sond, ok. 42,7 TB plików (w większości surowy sygnał elektrofizjologiczny, który nie jest pobierany). 459 sesji posiada zarówno tabelę prób, jak i co najmniej jedną posortowaną sondę.
- **Skala pojedynczej sesji / sondy** (na podstawie próby 13 sesji): średnio 634 próby na sesję (zakres 449–884) oraz 990 jednostek na sondę (zakres 582–1557). Jedna sonda generuje ok. 80 mln spike'ów w trakcie dwugodzinnego nagrania.

### Relacje między źródłami i klucz integracyjny

Wspólnym kluczem łączącym oba źródła jest **region mózgu w atlasie Allen CCF**. Region pełni rolę wymiaru zgodnego: aktywność neuronów z IBL i charakterystyka komórkowa z Blue Brain Cell Atlas łączą się na poziomie regionu anatomicznego, a nie pojedynczej jednostki.

### Wystarczalność danych względem wymagań

Oba źródła w pełni pokrywają zdefiniowane wymagania informacyjne: IBL dostarcza surowe znaczniki czasu spike'ów, parametry prób behawioralnych, metadane sesji/laboratoriów oraz kompletne etykiety jakości (`label`), natomiast Blue Brain Cell Atlas uzupełnia wymiar regionu o skład komórkowy (m.in. gęstość neuronów hamujących).

## 1.3. Analiza jakości danych

Profilowanie przeprowadzono na dwóch poziomach:
- **Katalog wydania** – wszystkie 480 sesji i 699 sond na podstawie lokalnego indeksu (bez pobierania danych).
- **Próba robocza** – 13 sesji (po jednej z każdego z 12 laboratoriów oraz sesja z notatnika eksploracyjnego): łącznie 8241 prób, 19 sond, 18 802 jednostki oraz 80,9 mln spike'ów (dla jednej sondy).

**Zakres oceny jakości:** kompletność (braki w polach prób i metrykach jednostek), unikalność (`uuid` jednostek, numery prób), spójność (kolejność zdarzeń w próbie, zgodność nagrody z wynikiem), poprawność formatów i dziedzin (`choice`, `feedbackType`, kontrasty, głębokości), aktualność (wybór spójnej rewizji `2024-05-06`) oraz integralność referencyjna (powiązanie spike'ów z jednostkami i jednostek z regionami).

**Narzędzia kontroli jakości:** na etapie eksploracji – skrypty profilujące w Pythonie (`scripts/profile_data.py` generujące raporty CSV/Markdown); w docelowym potoku – automatyczne testy **dbt** uruchamiane w ramach Dagstera.

### Wyniki profilowania

**Katalog wydania (480 sesji, 699 sond)**

| Sprawdzenie | Liczba | Odsetek |
| --- | --- | --- |
| Sesje bez tabeli prób | 21 z 480 | 4,4% (w tym 11 z `churchlandlab_ucla`) |
| Sesje bez posortowanej sondy | 21 z 480 | 4,4% |
| Sesje z plikami o statusie QC `CRITICAL` (dane z kółka) | 62 z 480 | 12,9% |
| Sondy z więcej niż jedną rewizją spike sortingu | 109 z 699 | 15,6% |
| Sondy bez metryk jakości, spike'ów lub mapowania na regiony | 0 z 699 | 0% |

**Próby behawioralne (13 sesji, 8241 prób)**

Braki danych:

| Pole | Braki | Odsetek | Uwagi |
| --- | --- | --- | --- |
| `firstMovement_times` (czas ruchu) | 89 | 1,08% | w 12 z 13 sesji; najwięcej w `danlab` (5,6%) i `churchlandlab_ucla` (4,0%) |
| `goCue_times` | 22 | 0,27% | – |
| `feedback_times` | 2 | 0,02% | – |
| `contrastLeft` / `contrastRight` | 4149 / 4092 | 50,4% / 49,6% | poprawne kodowanie strony bodźca (zawsze dokładnie jedno z pól jest puste) |

Anomalie spójności:
- **1 próba (0,01%, `danlab`):** odpowiedź (`response_times`) zapisana po informacji zwrotnej (`feedback_times`).
- **0 anomalii** w pozostałych kontrolach: kolejność bodziec → odpowiedź, zdarzenia przed wyzwalaczem, zdarzenia poza granicami próby, nakładanie się prób, duplikaty numerów prób, wartości spoza dziedziny, niezgodność nagrody z wynikiem.
- Ruch wykryty przed pojawieniem się bodźca (`firstMovement_times < stimOn_times`) jest poprawnym zachowaniem zwierzęcia (ruch przedwczesny) i nie stanowi błędu w danych.

**Jednostki (19 sond, 18 802 jednostki)**

| Etykieta jakości IBL (`label`) | Jednostki | Odsetek |
| --- | --- | --- |
| `0` (żadne kryterium nie spełnione) | 3865 | 20,6% |
| `1/3` | 6978 | 37,1% |
| `2/3` | 5438 | 28,9% |
| `1` (wszystkie kryteria spełnione) | 2521 | 13,4% |

Odsetek jednostek dobrej jakości (`label = 1`) waha się między sondami od 2,3% do 35,2%.

| Sprawdzenie | Liczba | Odsetek | Uwagi |
| --- | --- | --- | --- |
| Brak w którejkolwiek z głównych metryk jakości | 665 | 3,5% | `min_contamination` pusty w 33,3%, `missed_spikes_est` w 10,2%, `drift` w 2,8% |
| Jednostka bez konkretnego regionu (`root` / `void`) | 712 | 3,8% | w 7 z 13 sesji; jedna sonda (`wittenlab`, `probe01`) ma 44,3% jednostek w `void` |
| Głębokość poza długością sondy, zdublowane `uuid` | 0 | 0% | – |

Pokrycie regionów w próbie: 68 obszarów parcelacji Beryl, z czego 25 ma co najmniej 20 jednostek dobrej jakości.

**Spike'i (1 sonda, 80,9 mln spike'ów)**
- 737 spike'ów bez głębokości (`NaN`, 0,0009%),
- czasy monotonicznie rosnące, bez braków i wartości ujemnych,
- pełna integralność referencyjna (każdy spike wskazuje istniejącą jednostkę i każda jednostka ma przypisane spike'i).

### Zidentyfikowane problemy i przyjęty sposób postępowania

| Problem | Przyjęte postępowanie | Uzasadnienie |
| --- | --- | --- |
| Sesje bez tabeli prób lub bez posortowanej sondy | Odrzucenie na etapie wyboru sesji | Brak danych niezbędnych do wyznaczenia faktów |
| Brak `firstMovement_times` | Zachowanie próby, pozostawienie `NULL` | Brak ruchu jest informacją analityczną; wchodzi do metryk kompletności |
| Odpowiedź po informacji zwrotnej (1 próba) | Kwarantanna próby (flaga jakości) i wpis w raporcie | Pojedynczy błąd bez możliwości jednoznacznej korekty znacznika |
| Sesje z danymi z kółka o statusie QC `CRITICAL` | Kwarantanna sesji (flaga w wymiarze sesji) | Dane kółka odpowiadają za wyznaczanie zdarzeń ruchowych |
| Jednostki niespełniające kryteriów jakości (`label < 1`) | Wszystkie trafiają do wymiaru `Jednostka`, do tabeli faktów wyłącznie `label = 1` | Redukcja wolumenu faktów ok. 7,5× (przy 13,4% jednostek `label = 1`) przy zachowaniu pełnego obrazu w raportach jakości |
| Jednostki w `root` / `void` | Zachowanie w wymiarze, wyłączenie z analiz regionalnych; oznaczenie sond z wysokim udziałem `void` | Brak wiarygodnego przypisania do regionu mózgu |
| Braki w metrykach jakości jednostek | Pozostawienie `NULL` (bez imputacji) | Brak możliwości wyznaczenia metryki; główna etykieta `label` jest kompletna |
| Wiele rewizji spike sortingu | Sztywne przypięcie rewizji `2024-05-06` w konfiguracji i zapis wersji w metadanych sondy | Powtarzalność i spójność wyników |

---

# 2. Użytkownik końcowy i wymagania informacyjne (OLAP)

## 2.1. Profil użytkownika

System obsługuje dwie role o odmiennych potrzebach i sposobie pracy.

**Neurobiolog (odbiorca główny)**
- **Rola i kompetencje:** Naukowiec badający mechanizmy układu nerwowego na poziomie populacji neuronów. Nie pisze zapytań SQL do surowych danych; korzysta z gotowych, interaktywnych zestawień.
- **Cele:** Porównywanie aktywności struktur mózgowych w różnych warunkach behawioralnych oraz zestawianie jej z cechami anatomicznymi regionów (np. proporcją neuronów hamujących z Cell Atlas).
- **Kontekst pracy:** Przegląda zagregowane dashboardy, wykonuje operacje *slice & dice* (wybór regionu → podział według kontrastu, wyniku próby czy fazy czasowej) i wskazuje obszary warte dalszej analizy statystycznej.

**Badacz obliczeniowy (odbiorca drugorzędny)**
- **Rola i kompetencje:** Analityk z zapleczem technicznym i statystycznym, oceniający jakość i spójność zbioru przed modelowaniem.
- **Cele:** Weryfikacja kompletności danych, wykrywanie wartości odstających i efektów systematycznych między laboratoriami oraz ocena reprezentatywności próby w poszczególnych regionach.
- **Kontekst pracy:** Korzysta z paneli jakości i drążenia (*drill-down / roll-up*) od poziomu całego zbioru do pojedynczych laboratoriów, sesji i sond; przegląda wyniki testów jakości dbt.

## 2.2. Lista wymagań informacyjnych

**Częstotliwość odświeżania** dla wszystkich wymagań: **na żądanie** (źródła są statyczne; odświeżenie następuje przy doładowaniu kolejnej partii sesji).

### Wymagania neurobiologa (analiza aktywności)

| Pytanie analityczne | Miary | Wymiary | Poziom szczegółowości |
| --- | --- | --- | --- |
| Jak zmienia się średnia częstotliwość wyładowań w regionach mózgu w zależności od trudności zadania? | Średnia częstotliwość wyładowań (Hz) | Region mózgu, Próba (kontrast bodźca), Przedział czasowy | Region × kontrast (agregacja z ziarna faktu) |
| Które struktury mózgowe wykazują najwyższą aktywność podczas prób zakończonych sukcesem vs błędnych? | Średnia częstotliwość wyładowań (Hz) | Region mózgu, Próba (wynik: sukces/błąd), Przedział czasowy | Region × wynik próby |
| Jak aktywność bazowa regionów koreluje z ich składem komórkowym (np. udziałem neuronów hamujących)? | Średnia częstotliwość wyładowań przed bodźcem (Hz) | Region mózgu (atrybuty Blue Brain Cell Atlas), Przedział czasowy (faza przed bodźcem) | Region mózgu |

### Wymagania badacza obliczeniowego (jakość i reprezentatywność)

| Pytanie analityczne | Miary | Wymiary | Poziom szczegółowości |
| --- | --- | --- | --- |
| Które obszary mózgu mają wystarczającą reprezentację danych do stabilnych analiz statystycznych? | Liczba unikalnych jednostek (`label = 1`) i liczba prób | Region mózgu | Region (`COUNT(DISTINCT)` na fakcie lub wymiarach) |
| Czy występują systematyczne różnice w liczbie rejestrowanych jednostek między laboratoriami? | Średnia liczba jednostek (`label = 1` oraz ogółem) na sesję | Sesja (atrybut laboratorium), Region mózgu | Laboratorium × region |
| W których sesjach odnotowano największy odsetek braków w logach behawioralnych? | Odsetek prób z brakującym czasem ruchu lub flagą kwarantanny | Sesja (laboratorium, mysz, sesja) | Sesja (metryki jakości w `Sesja` / raport testów dbt) |

### Planowany zestaw pulpitów nawigacyjnych

- **Pulpit aktywności neuronów (dla neurobiologa):** interaktywna eksploracja średniej częstotliwości wyładowań w czasie względem bodźca, filtrowanie po regionie mózgu, kontraście i wyniku próby oraz porównanie aktywności bazowej ze składem komórkowym z Blue Brain Cell Atlas.
- **Pulpit jakości i reprezentatywności (dla badacza obliczeniowego):** przegląd liczebności jednostek i prób w regionach, porównanie laboratoriów oraz tabela statusów jakości sesji, braków danych i wyników testów dbt.

---

# 3. Architektura rozwiązania

## 3.1. Model wielowymiarowy

Magazyn analityczny wykorzystuje **schemat gwiazdy** z jedną tabelą faktów dla aktywności neuronów oraz pięcioma tabelami wymiarów.

### Ziarno tabeli faktów

Jeden wiersz tabeli faktów (`fact_unit_activity`) opisuje **jedną jednostkę dobrej jakości (`label = 1`) w jednym przedziale czasowym jednej próby**.

Z każdej próby wycinane jest stałe okno czasowe od **−0,5 s przed bodźcem do +1,5 s po bodźcu** (łącznie 2 s), wyrównane do zmierzonego momentu pojawienia się bodźca (`stimOn_times`) i podzielone na równe przedziały czasowe. Wspólna oś czasu pozwala uśredniać aktywność między próbami i sesjami.

### Miary

- **Liczba spike'ów (`spike_count`)** – miara addytywna, podstawa wszystkich agregacji.
- **Długość przedziału (`bin_duration_s`)** – umożliwia poprawne wyliczenie średniej częstotliwości wyładowań (`SUM(spike_count) / SUM(bin_duration_s)`) na dowolnym poziomie agregacji.

Przedziały bez wyładowań są zapisywane jawnie jako wiersze z wartością `0`, aby średnie po agregacji nie były zawyżane.

### Wymiary

Atrybuty podzielono na przekrojowe (filtrowanie, grupowanie, drążenie) i opisowe (identyfikacja i etykiety).

| Wymiar | Atrybuty do przekrojów (filtrowanie, grupowanie, drążenie) | Atrybuty opisowe (identyfikacja, etykiety, wartości ciągłe) |
| --- | --- | --- |
| **Region mózgu** *(wymiar zgodny)* | akronim Allen CCF, region nadrzędny, poziom w hierarchii, główny podział (przodo-/śród-/tyłomózgowie), parcelacje Beryl i Cosmos | pełna nazwa Allen CCF, gęstości i udziały typów komórek z Cell Atlas |
| **Jednostka** | etykieta jakości (`label`), flaga dobrej jednostki (`is_good_unit`), flaga nieprzypisanego regionu (`root`/`void`) | identyfikator jednostki (`uuid`), głębokość (µm), amplituda, szczegółowe metryki jakości (`drift`, `contamination`, `presence_ratio`) |
| **Próba** | kontrast bodźca, strona bodźca, blok prawdopodobieństwa, wybór myszy, wynik (sukces/błąd), flaga kwarantanny, flaga braku ruchu | numer próby, objętość nagrody (µl) |
| **Przedział czasowy** | numer przedziału względem bodźca, faza (przed bodźcem / odpowiedź) | czas początku i końca przedziału |
| **Sesja** | laboratorium, instytucja, data (rok/miesiąc), protokół, flaga QC kółka, płeć myszy, szczep myszy | identyfikator sesji, identyfikator myszy, liczba prób, skuteczność sesji, wiek i masa myszy |

**Kluczowe decyzje modelowe:**
- **Spłaszczenie wymiaru `Sesja`:** zawiera atrybuty nagrania, zwierzęcia i laboratorium (niezmienne w ramach sesji). Rozdzielenie ich na trzy osobne wymiary utworzyłoby zbyt ubogie tabele po 2–3 atrybuty.
- **Brak osobnego wymiaru `Sonda`:** położenie w atlasie i głębokość są atrybutami wymiaru `Jednostka`.
- **Obsługa pytań jakościowych badacza obliczeniowego:** do wymiaru `Jednostka` trafiają wszystkie jednostki (niezależnie od `label`), a do wymiaru `Próba` – wszystkie próby z flagami kompletności i kwarantanny. Dzięki temu pytania o reprezentatywność, różnice między laboratoriami i braki danych są liczone bezpośrednio na wymiarach oraz wynikach testów dbt, bez konieczności wprowadzania drugiej tabeli faktów.

## 3.2. Całościowy obraz przepływu

```
IBL Brain-Wide Map (ONE API) ──┐
                               ├──> ekstrakcja ──> staging ──> transformacje ──> magazyn analityczny ──> warstwa prezentacji
Blue Brain Cell Atlas (plik) ──┘      (Python)     (Parquet)       (dbt)         (DuckDB, model gwiazdy)  (Streamlit / Python)

                                        orkiestracja: Dagster
                                        kontrola jakości: testy dbt
```

## 3.3. Dobór technologii dla każdej warstwy wraz z uzasadnieniem

| Warstwa | Technologia | Uzasadnienie |
| --- | --- | --- |
| Ekstrakcja | Python + ONE API | Jedyny oficjalny sposób dostępu do danych IBL; plik Cell Atlas pobierany i parsowany w tym samym skrypcie Pythona. |
| Staging | Parquet na dysku lokalnym | Format kolumnowy czytany bezpośrednio przez DuckDB bez osobnego importu; prostszy i lżejszy niż pośrednia baza relacyjna. |
| Orkiestracja potoków | Dagster | Lżejszy lokalnie niż Airflow; model oparty na zasobach danych (assets) naturalnie odzwierciedla etapy potoku i integruje się z dbt oraz DuckDB. |
| Transformacje | dbt + `dbt-duckdb` | Transformacje w SQL z automatyczną dokumentacją, grafem zależności (lineage) i wersjonowaniem modeli. |
| Kontrola jakości | Testy dbt | Dedykowany mechanizm walidacji schematu, unikalności, integralności referencyjnej i reguł domenowych bez dodatkowego narzędzia. |
| Magazyn analityczny | DuckDB | Wydajna, bezserwerowa baza kolumnowa dostępna lokalnie, zoptymalizowana pod agregacje OLAP na dużych wolumenach. |
| Warstwa prezentacji | Streamlit (Python) | Jednolity stos Pythona z natywnym, szybkim odczytem bezpośrednio z DuckDB; pozwala budować interaktywne dashboardy (*slice & dice*, *drill-down*) i osadzić moduły AI bez zewnętrznych serwerów BI. |

## 3.4. Podejście oparte o aktualizacje

Ponieważ wydanie IBL Brain-Wide Map 2025 jest zamrożone, **jednostką przyrostu jest sesja nagraniowa**, a nie czas bieżący.

- **Ładowanie wstępne:** pierwsza partia sesji pokrywająca wybrane laboratoria i regiony mózgu.
- **Ładowanie przyrostowe:** przy kolejnych uruchomieniach potok porównuje katalog z listą sesji obecnych w magazynie i przetwarza wyłącznie brakujące sesje.
- **Harmonogram:** uruchamianie na żądanie.
- **Dane spóźnione:** odpowiednikiem są sesje wcześniej niedostępne na serwerze (np. chwilowy błąd pobierania), doładowywane przy kolejnym uruchomieniu.

<br>

# 4. Zakres AI

W warstwie prezentacji (aplikacja Streamlit połączona z DuckDB) zaplanowano wykorzystanie AI w podziale na zakres podstawowy projektu oraz rozwinięcie opcjonalne:

### Zakres podstawowy (wchodzi w zakres projektu)

- **Asystent zapytań analitycznych (NL-to-SQL) dla neurobiologa:** użytkownik wpisuje pytanie w języku naturalnym (np. *„Pokaż 5 regionów z najwyższą częstotliwością wyładowań dla kontrastu 100% w próbach zakończonych sukcesem”*). Model językowy otrzymuje wyłącznie metadane schematu gwiazdy (nazwy tabel, kolumn i opisy z dbt), generuje zapytanie SQL (wyłącznie `SELECT`) wykonywane na DuckDB i wyświetla wynik z podglądem kodu SQL.
- **Uzasadnienie:** obniża barierę wejścia dla neurobiologa, który nie pisze zapytań SQL, i umożliwia ad-hoc eksplorację wykraczającą poza stałe filtry pulpitu.

### Rozwinięcie opcjonalne (poza zakresem minimalnym)

- **Automatyczna detekcja anomalii jakościowych dla badacza obliczeniowego:** moduł w Pythonie (np. Isolation Forest na zagregowanych metrykach sesji i sond) automatycznie flagujący sesje odbiegające od normy (niski udział `label = 1`, wysoki udział `void`, ponadprzeciętne braki w logach behawioralnych) z krótkim opisem przyczyn na pulpicie jakości.

**Zasady bezpieczeństwa i ograniczenia:** komponenty AI działają wyłącznie w trybie *read-only* na gotowym magazynie DuckDB, nie ingerują w potok ETL ani surowe dane, a każde wygenerowane zapytanie SQL jest jawnie prezentowane użytkownikowi przed lub wraz z wynikiem.

---

# 5. Podsumowanie

## 5.1. Plan realizacji i kamienie milowe

Projekt realizowany jest jednoosobowo w czterech kamieniach milowych:

| Etap | Kamień milowy | Zakres prac |
| --- | --- | --- |
| **Etap 1** *(zrealizowany)* | Rozpoznanie danych i architektura | Ekstrakcja próby 13 sesji (ONE API), profilowanie jakości danych, specyfikacja modelu gwiazdy i stosu technologicznego. |
| **Etap 2** | Potok danych i warstwa staging | Automatyzacja pobierania partii sesji IBL oraz Blue Brain Cell Atlas do plików Parquet, orkiestracja w Dagsterze z ładowaniem przyrostowym. |
| **Etap 3** | Magazyn analityczny i kontrola jakości | Implementacja modelu gwiazdy (`fact_unit_activity` + 5 wymiarów) w dbt i DuckDB oraz wdrożenie automatycznych testów jakości dbt. |
| **Etap 4** | Warstwa prezentacji i moduł AI | Budowa aplikacji Streamlit z dwoma pulpitami (aktywność + jakość) oraz integracja asystenta NL-to-SQL (i opcjonalnie detekcji anomalii). |

## 5.2. Główne ryzyka projektu i sposoby ich ograniczania

| Ryzyko | Sposób ograniczenia |
| --- | --- |
| Niedostępność części sesji na serwerze publicznym (błędy 404 względem indeksu) | Pobieranie odporne na błędy jednostkowe z zapisem do dziennika pobierania (`download_log.csv`). W próbie 13 sesji wszystkie 33 pobrania zakończyły się sukcesem. |
| Zapowiadane wycofanie wspólnego konta publicznego IBL | Jednorazowe zapisanie pobranych danych w lokalnej warstwie staging (Parquet); dalsze etapy potoku działają całkowicie offline. |
| Wysoki wolumen tabeli faktów (setki mln – mld wierszy dla całego wydania) | Ograniczenie faktów do jednostek `label = 1` i wybranego podzbioru sesji; odrzucenie surowych spike'ów na rzecz zliczeń w przedziałach czasowych. |
| Różnice w poziomie parcelacji regionów między IBL a Blue Brain Cell Atlas | Zapisywanie przy każdej jednostce przypisania na trzech poziomach hierarchii (Allen, Beryl, Cosmos), co pozwala elastycznie dobrać poziom łączenia w dbt. |

## 5.3. Kryteria sukcesu

- **Kompletność funkcjonalna:** oba pulpity w Streamlit pozwalają odpowiedzieć na wszystkie 6 wymagań informacyjnych (3 neurobiologa + 3 badacza obliczeniowego) z interaktywnym filtrowaniem (*slice & dice*, *drill-down*).
- **Integralność i jakość danych:** 100% testów dbt (unikalność kluczy, integralność referencyjna, reguły domenowe i flagowanie kwarantanny) przechodzi poprawnie po każdym zasileniu.
- **Powtarzalność i przyrostowość potoku:** uruchomienie potoku w Dagsterze dla nowej partii sesji doładowuje wyłącznie brakujące sesje bez duplikowania wcześniej załadowanych rekordów.
- **Działanie modułu AI:** asystent NL-to-SQL poprawnie generuje i wykonuje zapytania `SELECT` na DuckDB dla zestawu pytań testowych neurobiologa bez błędów składniowych i bez dostępu do zapisu.
